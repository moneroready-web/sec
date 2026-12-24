"""Review what your own AI agents are allowed to do.

Reads the settings of Claude Code, Gemini CLI, Cursor and Codex in your home
folder. Secret values are never printed.
"""
import os
import re
import stat
import sys

from .repo import (HIGH, INFO, MEDIUM, add_output_options, clean, commands_in, finding,
                        parse_jsonc, report)

SECRET = re.compile(r"key|token|secret|password|passwd|authorization|credential", re.I)
ANY_SHELL = re.compile(r"^Bash(\(\s*:?\*?\s*\))?$")
RISKY_SHELL = re.compile(r"^Bash\((sudo|rm|curl|wget|ssh|scp|nc|python3?|node|bash|sh|eval|docker)\b(?=[ :*)])")
REFERENCE = re.compile(r"^\s*(?:Bearer\s+)?\$(?:\{[^}]+\}|\w+|env:\w+)\s*$", re.I)


def unpinned_package(conf):
    """Return the package that npx or uvx would fetch without a fixed version."""
    program = os.path.basename(str(conf.get("command", ""))).lower().removesuffix(".cmd").removesuffix(".exe")
    if program not in ("npx", "uvx", "bunx", "pnpx"):
        return None
    args = conf.get("args") if isinstance(conf.get("args"), list) else []
    for arg in map(str, args):
        if arg.startswith("-"):
            continue
        name = arg[1:] if arg.startswith("@") else arg
        version = name.partition("@")[2] or name.partition("==")[2]
        local = arg.startswith((".", "/", "git+"))
        return None if local or (version and version != "latest") else arg
    return None


def check_servers(servers, where):
    for name, conf in servers.items() if isinstance(servers, dict) else ():
        if not isinstance(conf, dict):
            continue
        label = clean(name, 40)
        package = unpinned_package(conf)
        if package:
            yield finding(MEDIUM, "unpinned-server", where,
                          f"MCP server '{label}' always runs the newest {clean(package, 80)}")
        for section in ("env", "headers"):
            values = conf.get(section)
            for key, value in values.items() if isinstance(values, dict) else ():
                if SECRET.search(key) and isinstance(value, str) and value and not REFERENCE.match(value):
                    yield finding(MEDIUM, "plain-secret", where,
                                  f"MCP server '{label}' stores {clean(key, 60)} as plain text")


def check_claude(data, where):
    permissions = data.get("permissions") if isinstance(data.get("permissions"), dict) else {}
    mode = permissions.get("defaultMode")
    if mode == "bypassPermissions":
        yield finding(HIGH, "no-approval", where, "the agent never asks before acting")
    allowed = permissions.get("allow") if isinstance(permissions.get("allow"), list) else []
    for rule in map(str, allowed):
        if ANY_SHELL.match(rule):
            yield finding(HIGH, "any-command", where, f"any shell command runs without a prompt: {clean(rule)}")
        elif RISKY_SHELL.match(rule):
            yield finding(MEDIUM, "risky-command", where, f"runs without a prompt: {clean(rule)}")
        elif rule in ("WebFetch", "WebFetch(*)", "WebFetch(domain:*)"):
            yield finding(MEDIUM, "any-website", where, "the agent may open any website without a prompt")
    sandbox = data.get("sandbox")
    if not (isinstance(sandbox, dict) and sandbox.get("enabled") is True):
        yield finding(INFO, "no-sandbox", where, "the command sandbox is not turned on here")
    if data.get("enableAllProjectMcpServers") is True:
        yield finding(HIGH, "mcp-auto-approve", where,
                      "MCP servers from any project you open are approved automatically")


def check_hooks(data, where):
    hooks = data.get("hooks")
    for event, body in hooks.items() if isinstance(hooks, dict) else ():
        for command in commands_in(body):
            program = command.split()[0] if command.split() else command
            yield finding(INFO, "own-hook", where,
                          f"{clean(event, 40)} hook starts {clean(program, 80)}: check that you added it")


def check_codex(text, where):
    top = re.split(r"^\s*\[", text, maxsplit=1, flags=re.M)[0]
    if re.search(r"""^\s*approval_policy\s*=\s*["']never["']""", top, re.M):
        yield finding(HIGH, "no-approval", where, "the agent never asks before acting")
    if re.search(r"""^\s*sandbox_mode\s*=\s*["']danger-full-access["']""", top, re.M):
        yield finding(HIGH, "no-sandbox", where, "commands run without a sandbox")


def scan(home):
    found = []

    def load(rel, checks):
        full = os.path.join(home, *rel.split("/"))
        if not os.path.isfile(full):
            return
        where = "~/" + rel
        try:
            with open(full, encoding="utf-8", errors="replace") as handle:
                text = handle.read()
            data = text if rel.endswith(".toml") else parse_jsonc(text.lstrip("\ufeff"))
            if not isinstance(data, (dict, str)):
                raise ValueError
        except (OSError, ValueError, RecursionError):
            found.append(finding(MEDIUM, "not-parsed", where, "could not read this file, review it by hand"))
            return
        items = [item for check in checks for item in check(data, where)]
        if os.name == "posix" and any(i["kind"] == "plain-secret" for i in items) \
                and os.stat(full).st_mode & (stat.S_IRGRP | stat.S_IROTH):
            items.append(finding(MEDIUM, "readable-secrets", where, "other users of this computer can read it"))
        found.append(finding(INFO, "checked", where, "settings found and checked"))
        found.extend(items)

    def servers(data, where):
        yield from check_servers(data.get("mcpServers"), where)

    def all_servers(data, where):
        yield from servers(data, where)
        projects = data.get("projects")
        for project in projects.values() if isinstance(projects, dict) else ():
            if isinstance(project, dict):
                yield from servers(project, where)

    load(".claude/settings.json", [check_claude, check_hooks, servers])
    load(".claude.json", [all_servers])
    load(".gemini/settings.json", [check_hooks, servers])
    load(".cursor/mcp.json", [servers])
    load(".cursor/hooks.json", [check_hooks])
    load(".codex/config.toml", [check_codex])
    return found


def add_arguments(parser):
    parser.add_argument("--home", default=os.path.expanduser("~"), help="home folder to check")
    add_output_options(parser)


def run(args):
    if not os.path.isdir(args.home):
        print(f"Not a folder: {clean(args.home)}", file=sys.stderr)
        return 2
    found = scan(args.home)
    if not found and not args.json:
        print("No agent settings found in this folder.")
        return 0
    return report(found, args, "Assume the agent will be fooled one day: cut what it can do.")
