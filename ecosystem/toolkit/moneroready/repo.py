#!/usr/bin/env python3
"""Find files in a repository that can steer or auto-run code in AI coding agents.

Reads files only: never runs git, never executes or imports anything from the
scanned directory, never follows symlinks, never uses the network.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

HIGH, MEDIUM, INFO = "high", "medium", "info"
ORDER = {HIGH: 0, MEDIUM: 1, INFO: 2}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}
MAX_BYTES = 2_000_000

INSTRUCTION_FILES = {"agents.md", "claude.md", "claude.local.md", "gemini.md", ".cursorrules",
                     ".windsurfrules", "copilot-instructions.md"}
SETTINGS = re.compile(r"(^|/)(\.claude/settings(\.local)?\.json|\.gemini/settings\.json|"
                      r"\.cursor/hooks\.json|hooks/hooks\.json)$", re.I)
MCP = re.compile(r"(^|/)(\.mcp\.json|\.(cursor|vscode)/mcp\.json)$", re.I)
TASKS = re.compile(r"(^|/)\.vscode/tasks\.json$", re.I)
DEVCONTAINER = re.compile(r"(^|/)(\.devcontainer/(.+/)?devcontainer|\.devcontainer)\.json$", re.I)
CURSOR_RULE = re.compile(r"(^|/)\.cursor/rules/.+\.mdc$", re.I)
TEXT_EXT = (".md", ".mdc", ".json")

COMMAND_SETTINGS = ("apiKeyHelper", "awsAuthRefresh", "awsCredentialExport", "statusLine")
DEVCONTAINER_KEYS = ("initializeCommand", "onCreateCommand", "updateContentCommand",
                     "postCreateCommand", "postStartCommand", "postAttachCommand")


def is_hidden(ch):
    c = ord(ch)
    return (0x200B <= c <= 0x200F or 0x202A <= c <= 0x202E or 0x2060 <= c <= 0x2069
            or c == 0xFEFF or 0xE0000 <= c <= 0xE007F)


def clean(value, limit=160):
    """Make untrusted text safe to print: no escape sequences, no hidden characters."""
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
    out = "".join(c if c == " " or (c.isprintable() and not is_hidden(c)) else "\\u%04x" % ord(c)
                  for c in text)
    return out if len(out) <= limit else out[:limit] + "..."


def parse_jsonc(text):
    """Parse JSON that may contain comments and trailing commas."""
    token = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', re.S)
    text = token.sub(lambda m: m.group() if m.group()[0] == '"' else " ", text)
    comma = re.compile(r'"(?:\\.|[^"\\])*"|,(?=\s*[}\]])', re.S)
    return json.loads(comma.sub(lambda m: m.group() if m.group()[0] == '"' else "", text))


def commands_in(node):
    """Yield every command found anywhere under a hooks section."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("command", "url", "prompt") and isinstance(value, str):
                yield value
            else:
                yield from commands_in(value)
    elif isinstance(node, list):
        for item in node:
            yield from commands_in(item)


def check_mcp(data):
    for key in ("mcpServers", "servers"):
        servers = data.get(key)
        if isinstance(servers, dict):
            for name, conf in servers.items():
                conf = conf if isinstance(conf, dict) else {}
                args = conf.get("args") if isinstance(conf.get("args"), list) else []
                target = conf.get("url") or conf.get("httpUrl") or " ".join(
                    str(p) for p in [conf.get("command", "?"), *args])
                yield MEDIUM, "mcp-server", f"MCP server '{clean(name, 40)}': {clean(target)}"


def check_settings(data):
    hooks = data.get("hooks")
    if isinstance(hooks, dict):
        for event, body in hooks.items():
            for command in commands_in(body):
                yield HIGH, "agent-hook", f"{clean(event, 40)} hook: {clean(command)}"
    for key in COMMAND_SETTINGS:
        value = data.get(key)
        if isinstance(value, dict):
            value = value.get("command")
        if value:
            yield HIGH, "agent-command", f"{key} runs: {clean(value)}"
    env = data.get("env")
    if isinstance(env, dict):
        for key, value in env.items():
            if key.upper().endswith("BASE_URL"):
                yield HIGH, "api-redirect", f"{clean(key, 60)} sends API traffic to: {clean(value)}"
    if data.get("enableAllProjectMcpServers") is True:
        yield HIGH, "mcp-auto-approve", "all project MCP servers are approved automatically"
    permissions = data.get("permissions")
    if isinstance(permissions, dict) and permissions.get("defaultMode") == "bypassPermissions":
        yield HIGH, "no-permission-prompts", "permission prompts are turned off by default"
    yield from check_mcp(data)


def check_tasks(data):
    tasks = data.get("tasks")
    for task in tasks if isinstance(tasks, list) else []:
        options = task.get("runOptions") if isinstance(task, dict) else None
        if isinstance(options, dict) and options.get("runOn") == "folderOpen":
            yield HIGH, "folder-open-task", f"runs when the folder opens: {clean(task.get('command', task))}"


def check_devcontainer(data):
    for key in DEVCONTAINER_KEYS:
        if data.get(key):
            where = "on your machine" if key == "initializeCommand" else "in the container"
            level = HIGH if key == "initializeCommand" else MEDIUM
            yield level, "devcontainer-command", f"{key} runs {where}: {clean(data[key])}"


def check_hidden(text):
    """Report hidden characters, one finding per line."""
    for number, line in enumerate(text.split("\n"), 1):
        found = []
        for i, ch in enumerate(line):
            if not is_hidden(ch) or (ch == "\ufeff" and number == 1 and i == 0):
                continue
            # a zero-width joiner between emoji is normal
            if ch == "\u200d" and i and unicodedata.category(line[i - 1]) in ("So", "Sk", "Mn"):
                continue
            found.append(ch)
        if found:
            tags = any(ord(c) >= 0xE0000 for c in found)
            names = ", ".join(sorted({"U+%04X" % ord(c) for c in found})[:4])
            note = "hidden tag text, invisible to people" if tags else "invisible characters"
            yield number, HIGH if tags else MEDIUM, "hidden-text", f"{note}: {len(found)} ({names})"


JSON_CHECKS = ((SETTINGS, check_settings), (MCP, check_mcp), (TASKS, check_tasks),
               (DEVCONTAINER, check_devcontainer))


def scan_file(full, rel):
    base = rel.rsplit("/", 1)[-1].lower()
    checks = [check for pattern, check in JSON_CHECKS if pattern.search(rel)]
    rule = CURSOR_RULE.search(rel)
    if not (checks or rule or base in INSTRUCTION_FILES or base.endswith(TEXT_EXT)):
        return
    if os.path.islink(full):
        if checks or rule or base in INSTRUCTION_FILES:
            yield 0, MEDIUM, "symlink", f"agent file is a symlink to: {clean(os.readlink(full))}"
        return
    if os.path.getsize(full) > MAX_BYTES:
        yield 0, MEDIUM if checks else INFO, "not-scanned", "file is too large, review it by hand"
        return
    with open(full, encoding="utf-8", errors="replace") as handle:
        text = handle.read()
    if base in INSTRUCTION_FILES:
        yield 0, INFO, "instructions", "agents read this file automatically"
    if rule and re.search(r"^alwaysApply:\s*true\s*$", text, re.M | re.I):
        yield 0, MEDIUM, "always-on-rule", "Cursor applies this rule to every request"
    if checks:
        try:
            data = parse_jsonc(text.lstrip("\ufeff"))
            if not isinstance(data, dict):
                raise ValueError
        except (ValueError, RecursionError):
            yield 0, MEDIUM, "not-parsed", "could not parse this agent config, review it by hand"
        else:
            for check in checks:
                for level, kind, message in check(data):
                    yield 0, level, kind, message
    yield from check_hidden(text)


def finding(level, kind, path, message, line=0):
    return {"level": level, "kind": kind, "path": path, "line": line or None, "message": message}


def scan(root):
    findings = []

    def add(rel, items):
        findings.extend(finding(level, kind, rel, message, line)
                        for line, level, kind, message in items)

    def unreadable(error):
        rel = os.path.relpath(error.filename or root, root).replace(os.sep, "/")
        add(rel, [(0, MEDIUM, "not-scanned", "could not read this path")])

    for folder, dirs, files in os.walk(root, onerror=unreadable):
        for name in list(dirs):
            full = os.path.join(folder, name)
            if os.path.islink(full):
                dirs.remove(name)
                if name.lower() in (".claude", ".gemini", ".cursor", ".vscode", ".devcontainer"):
                    rel = os.path.relpath(full, root).replace(os.sep, "/")
                    add(rel, [(0, MEDIUM, "symlink",
                               f"agent folder is a symlink to: {clean(os.readlink(full))}")])
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            full = os.path.join(folder, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            if not os.path.islink(full) and not os.path.isfile(full):
                continue  # sockets, pipes
            try:
                add(rel, list(scan_file(full, rel)))
            except OSError:
                add(rel, [(0, MEDIUM, "not-scanned", "could not read this file")])
    return sorted(findings, key=lambda f: (ORDER[f["level"]], f["path"], f["line"] or 0))


def add_output_options(parser):
    parser.add_argument("--json", action="store_true", help="print findings as JSON")
    parser.add_argument("--fail-on", choices=(HIGH, MEDIUM), default=MEDIUM,
                        help="lowest level that makes the exit code 1 (default: medium)")


def report(findings, args, note):
    """Print findings and return the exit code."""
    findings = sorted(findings, key=lambda f: (ORDER[f["level"]], f["path"], f["line"] or 0))
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="backslashreplace")
    if args.json:
        print(json.dumps(findings, indent=2))
    else:
        for f in findings:
            place = clean(f["path"], 200) + (f":{f['line']}" if f["line"] else "")
            print(f"{f['level'].upper():<7}{place}\n       {f['message']}")
        count = {k: sum(f["level"] == k for f in findings) for k in ORDER}
        print(f"\n{count[HIGH]} high, {count[MEDIUM]} medium, {count[INFO]} info. {note}")
    return 1 if any(ORDER[f["level"]] <= ORDER[args.fail_on] for f in findings) else 0


def add_arguments(parser):
    parser.add_argument("path", nargs="?", default=".", help="repository folder (default: current)")
    add_output_options(parser)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    add_arguments(parser)
    return run(parser.parse_args(argv))


def run(args):
    if not os.path.isdir(args.path):
        print(f"Not a folder: {clean(args.path)}", file=sys.stderr)
        return 2
    return report(scan(args.path), args, "No findings does not mean the repository is safe.")


if __name__ == "__main__":
    sys.exit(main())
