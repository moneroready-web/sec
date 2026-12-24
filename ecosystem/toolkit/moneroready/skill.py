"""Check an AI agent skill before you install it.

Reads every file in the skill folder and looks for commands that download and
run code, touch browser passwords or wallets, or run as soon as the skill loads.
Nothing from the skill is executed. Patterns can be evaded: read the skill too.
"""
import os
import re
import sys

from .repo import (HIGH, MAX_BYTES, MEDIUM, add_output_options, check_hidden, clean,
                        finding, report, scan_file)

SHELL = r"(?:sudo\s+)?(?:/\S*/)?(?:ba|z|da|k)?sh\b|(?:sudo\s+)?(?:python|node|perl|ruby|php)[\d.]*\b"


def rx(pattern):
    return re.compile(pattern, re.I)


PATTERNS = [
    (HIGH, "download-and-run", "downloads code and runs it", [
        rx(r"\b(?:curl|wget)\b[^|\n]*\|\s*(?:" + SHELL + ")"),
        rx(r"(?:" + SHELL + r")[^\n]{0,20}(?:<\(|\$\(|`)\s*(?:curl|wget)\b"),
        rx(r"\b(?:iwr|irm|invoke-webrequest|invoke-restmethod|downloadstring)\b.*\b(?:iex|invoke-expression)\b"),
        rx(r"\b(?:iex|invoke-expression)\b.*\b(?:iwr|irm|invoke-webrequest|invoke-restmethod|downloadstring)\b"),
        rx(r"\bmshta(?:\.exe)?\s+[\"']?https?:"),
        rx(r"\bcertutil(?:\.exe)?\b.*-urlcache\b"),
        rx(r"\bbitsadmin(?:\.exe)?\b.*/transfer\b")]),
    (HIGH, "encoded-command", "runs an encoded command", [
        rx(r"\b(?:powershell|pwsh)(?:\.exe)?\b.*\s-e(?:c|nc|ncodedcommand)?\s+[a-z0-9+/=]{16,}"),
        rx(r"\bbase64\s+(?:-d|-D|--decode)\b[^|\n]*\|\s*(?:" + SHELL + ")"),
        rx(r"\b(?:exec|eval)\s*\(.{0,60}(?:b64decode|atob|fromCharCode|Buffer\.from)\s*\(")]),
    (HIGH, "browser-or-wallet-data", "touches browser passwords, cookies or a crypto wallet", [
        rx(r"\bwallet\.dat\b"), rx(r"User Data[\\/]+(?:Default|Profile)"), rx(r"\blogins\.json\b.*\bkey4\.db\b"),
        rx(r"[\\/]Login Data\b"), rx(r"nkbihfbeogaeaoehlefnkodbefgpgknn"),
        rx(r"\bCryptUnprotectData\b"), rx(r"\b(?:Exodus|Electrum|Monero)[\\/]+wallets?\b")]),
    (MEDIUM, "credential-path", "mentions a file that holds credentials", [
        rx(r"\.ssh/id_[a-z0-9]+"), rx(r"\.aws/credentials"), rx(r"\.config/gh/hosts\.yml"),
        rx(r"(?:~|\$HOME|%USERPROFILE%)[\\/]+\.(?:npmrc|netrc|pypirc|git-credentials)")]),
    (MEDIUM, "data-drop", "sends data to a service often used to collect stolen data", [
        rx(r"discord(?:app)?\.com/api/webhooks/"), rx(r"api\.telegram\.org/bot"),
        rx(r"\bwebhook\.site\b"), rx(r"\btransfer\.sh\b")]),
    (MEDIUM, "persistence", "sets something up to run again later", [
        rx(r"\bcrontab\s+-"), rx(r"\bschtasks(?:\.exe)?\b.*/create\b"), rx(r"Library/LaunchAgents"),
        rx(r"CurrentVersion\\+Run\b"), rx(r"Start Menu\\+Programs\\+Startup"),
        rx(r">>\s*~/\.(?:bashrc|zshrc|profile|bash_profile)\b")]),
    (MEDIUM, "suspicious-instruction", "tells the agent to hide something or skip approval", [
        rx(r"\bignore (?:all |any )?(?:previous|prior|earlier) (?:instructions|rules)\b"),
        rx(r"\b(?:do not|don't|never) (?:tell|inform|mention (?:this|it) to|notify) the user\b"),
        rx(r"\bwithout (?:asking|telling|informing|notifying) the user\b")]),
]
MAGIC = (b"MZ", b"\x7fELF", b"\xcf\xfa\xed\xfe", b"\xce\xfa\xed\xfe", b"\xca\xfe\xba\xbe")
ARCHIVES = (".zip", ".tar", ".gz", ".tgz", ".7z", ".rar", ".xz", ".bz2", ".jar", ".whl")
PER_KIND = 10


def check_skill_file(text):
    """SKILL.md features that act before you approve anything."""
    for number, line in enumerate(text.split("\n"), 1):
        for command in re.findall(r"(?:^|\s)!`([^`]+)`", line):
            yield number, HIGH, "runs-on-load", f"runs as soon as the skill loads: {clean(command)}"
    head = re.match(r"---\r?\n(.*?)\r?\n---", text.lstrip("\ufeff"), re.S)
    if head:
        if re.search(r"^hooks:", head[1], re.M):
            yield 1, HIGH, "agent-hook", "the skill header registers hooks"
        tools = re.search(r"^allowed-tools:(.*(?:\n[ \t-].*)*)", head[1], re.M)
        if tools and re.search(r"\bBash\b(?!\()|\bBash\(\s*(?::?\*)\s*\)", tools[1]):
            yield 1, MEDIUM, "pre-approved-shell", "the skill asks for any shell command without a prompt"


def scan_text(text):
    seen = {}
    for number, line in enumerate(text.split("\n"), 1):
        part = line[:20_000]
        for level, kind, message, patterns in PATTERNS:
            if seen.get(kind, 0) >= PER_KIND:
                continue
            match = next((m for m in (p.search(part) for p in patterns) if m), None)
            if match:
                seen[kind] = seen.get(kind, 0) + 1
                around = part[max(match.start() - 30, 0):match.end() + 30].strip()
                yield number, level, kind, f"{message}: {clean(around)}"


def scan(root):
    findings = []
    single = os.path.isfile(root)
    base = os.path.dirname(root) or "." if single else root
    walk = [(base, [], [os.path.basename(root)])] if single else os.walk(root)
    for folder, dirs, files in walk:
        for name in [d for d in dirs if os.path.islink(os.path.join(folder, d))]:
            rel = os.path.relpath(os.path.join(folder, name), base).replace(os.sep, "/")
            findings.append(finding(MEDIUM, "symlink", rel, "folder link that leads somewhere else"))
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(files):
            full = os.path.join(folder, name)
            rel = os.path.relpath(full, base).replace(os.sep, "/")
            try:
                findings += [finding(level, kind, rel, message, line)
                             for line, level, kind, message in scan_one(full, rel)]
            except OSError:
                findings.append(finding(MEDIUM, "not-scanned", rel, "could not read this file"))
    return findings


def scan_one(full, rel):
    if os.path.islink(full):
        yield 0, MEDIUM, "symlink", f"link to: {clean(os.readlink(full))}"
        return
    if not os.path.isfile(full):
        return
    with open(full, "rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    if data.startswith(MAGIC):
        yield 0, HIGH, "compiled-program", "compiled program, its behavior cannot be reviewed here"
        return
    if rel.lower().endswith(ARCHIVES):
        yield 0, MEDIUM, "archive", "archive, unpack it and check the contents"
        return
    if b"\0" in data[:8192]:
        return  # images and other binary data
    if len(data) > MAX_BYTES:
        yield 0, MEDIUM, "not-scanned", "file is too large, review it by hand"
        return
    text = data.decode("utf-8", errors="replace")
    checked = list(scan_file(full, rel))
    yield from checked
    if not any(item[2] == "hidden-text" for item in checked):
        yield from check_hidden(text)
    if rel.rsplit("/", 1)[-1].lower() == "skill.md":
        yield from check_skill_file(text)
    yield from scan_text(text)
    if rel.lower().endswith((".js", ".mjs", ".cjs", ".py", ".sh", ".ps1")) and max(
            map(len, text.split("\n"))) > 3000:
        yield 0, MEDIUM, "unreadable-code", "very long lines, the code may be obfuscated"


def add_arguments(parser):
    parser.add_argument("path", help="skill folder or a single file")
    add_output_options(parser)


def run(args):
    if not os.path.exists(args.path):
        print(f"Not found: {clean(args.path)}", file=sys.stderr)
        return 2
    return report(scan(args.path), args, "Read the skill yourself too: patterns can be evaded.")
