"""Find commits whose message or date may mislead you.

A commit's author can set any date. The AI-Hulud worm copies the message and date
of the previous commit, so the history looks untouched. Run this on your own
clones. With --github the push times recorded by GitHub are compared too; set
GITHUB_TOKEN for private repositories.
"""
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from urllib.parse import quote

from . import net
from .repo import (CURSOR_RULE, HIGH, INSTRUCTION_FILES, JSON_CHECKS, MEDIUM,
                        add_output_options, clean, finding, report)

DAY = 86400


class GitError(Exception):
    pass


def git(path, *args):
    # The repository's own config must not be able to start helper programs.
    command = ["git", "--no-pager", "-c", "core.fsmonitor=false", "-c", "log.showSignature=false",
               "-c", "core.hooksPath=" + os.devnull, "-C", path, *args]
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_NO_LAZY_FETCH": "1", "GIT_OPTIONAL_LOCKS": "0"}
    try:
        done = subprocess.run(command, capture_output=True, env=env, check=False)
    except OSError as error:
        raise GitError("git is not installed") from error
    if done.returncode:
        raise GitError(done.stderr.decode("utf-8", "replace").strip() or "git failed")
    return done.stdout.decode("utf-8", "replace")


def commits(path):
    out = git(path, "log", "--all", "-z", "--format=%H%x1f%P%x1f%at%x1f%ct%x1f%B")
    result = {}
    for record in filter(None, out.split("\0")):
        sha, parents, authored, committed, message = record.lstrip("\n").split("\x1f", 4)
        result[sha] = {"parents": parents.split(), "authored": int(authored),
                       "committed": int(committed), "message": message.strip()}
    return result


def is_agent_file(path):
    return (path.rsplit("/", 1)[-1].lower() in INSTRUCTION_FILES or bool(CURSOR_RULE.search(path))
            or any(pattern.search(path) for pattern, _ in JSON_CHECKS))


def day(seconds):
    return datetime.fromtimestamp(seconds, timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def scan(path):
    log = commits(path)
    for sha, commit in log.items():
        if len(commit["parents"]) != 1 or commit["parents"][0] not in log:
            continue
        parent = log[commit["parents"][0]]
        title = clean(commit["message"].split("\n")[0], 60)
        if commit["message"] == parent["message"] and commit["authored"] == parent["authored"]:
            changed = git(path, "diff-tree", "--no-commit-id", "--name-only", "-r", "-z", sha).split("\0")
            agent = [name for name in changed if is_agent_file(name)]
            note = f"and changes {clean(', '.join(agent), 100)}" if agent else f"({title})"
            yield finding(HIGH if agent else MEDIUM, "copied-commit", sha[:12],
                          f"copies the message and date of the commit before it {note}")
        elif parent["committed"] - commit["committed"] > DAY:
            yield finding(MEDIUM, "backdated-commit", sha[:12],
                          f"dated {day(commit['committed'])}, but the commit before it is from "
                          f"{day(parent['committed'])} ({title})")


def scan_pushes(path, repo, late_days):
    log = commits(path)
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    _, _, body = net.get(f"https://api.github.com/repos/{quote(repo)}/activity?per_page=100", headers)
    for event in json.loads(body):
        when = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")).timestamp()
        branch = clean(event["ref"].removeprefix("refs/heads/"), 60)
        who = clean((event.get("actor") or {}).get("login", "unknown"), 40)
        sha = event["after"]
        if event["activity_type"] == "force_push":
            yield finding(MEDIUM, "force-push", sha[:12],
                          f"{who} rewrote {branch} on {day(when)}")
        commit = log.get(sha)
        if commit and event["activity_type"] in ("push", "force_push") \
                and when - commit["committed"] > late_days * DAY:
            yield finding(MEDIUM, "late-push", sha[:12],
                          f"dated {day(commit['committed'])}, but {who} pushed it to {branch} on {day(when)}")


def add_arguments(parser):
    parser.add_argument("path", nargs="?", default=".", help="your clone (default: current folder)")
    parser.add_argument("--github", metavar="OWNER/REPO", help="also compare with push times on GitHub")
    parser.add_argument("--late-days", type=int, default=7,
                        help="report commits pushed this many days after their date (default: 7)")
    add_output_options(parser)


def run(args):
    if args.github and not re.fullmatch(r"[\w.-]+/[\w.-]+", args.github):
        print("Use --github OWNER/REPO", file=sys.stderr)
        return 2
    try:
        found = list(scan(args.path))
        if args.github:
            found += scan_pushes(args.path, args.github, args.late_days)
    except (GitError, net.FetchError) as error:
        print(f"Could not check the history: {clean(str(error))}", file=sys.stderr)
        return 2
    except (ValueError, KeyError, TypeError):
        print("Could not check the history: unexpected answer from GitHub", file=sys.stderr)
        return 2
    return report(found, args, "Rebases and slow reviews can also explain old dates.")
