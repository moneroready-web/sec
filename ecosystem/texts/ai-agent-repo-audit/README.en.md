# How to check a repository for AI agent backdoors

![Rows of identical knights, one with glowing orange eyes](cover-en.png)

[Русская версия](README.md)

AI agents and editors read project files on their own, and some settings run commands. The [AI-Hulud](../2026-12-24/README.en.md#3-ai-hulud-a-worm-in-ai-agent-configs) worm is one example of abuse. Here is a short check to run **before** opening someone else's project in an agent or editor.

## The quick way: one command

[`repo_audit.py`](../../../repo_audit.py) runs checks 1–3 at once. It only needs Python 3.10 or newer. The scanner just reads files: it runs nothing from the project and never uses the network.

```bash
python3 repo_audit.py /path/to/repository
```

It also finds devcontainer commands, redirected API addresses and automatic approval of MCP servers. The manual version follows.

## 1. Find files that influence the agent

```bash
git ls-files | grep -E '(^|/)(\.claude/|\.gemini/|\.cursor/|\.vscode/tasks\.json$|\.mcp\.json$|(AGENTS|CLAUDE|GEMINI)\.md$|\.cursorrules$)' -i
```

Such a file is not malicious in itself. It just deserves a look.

## 2. Find autorun settings

```bash
git grep -nIE '"hooks"|SessionStart|"runOn"[[:space:]]*:[[:space:]]*"folderOpen"|alwaysApply:[[:space:]]*true|"mcpServers"' -- .claude .gemini .cursor .vscode .mcp.json
```

| Match | Why it matters |
|---|---|
| `hooks`, `SessionStart` | A command may run when the agent session starts |
| `runOn: folderOpen` | A VS Code task may run when the folder opens |
| `alwaysApply: true` | The Cursor rule always applies |
| `mcpServers` | Connects external tools |

Read every command and every script it calls.

## 3. Find invisible characters

```bash
LC_ALL=C.UTF-8 git grep -nIP '[\x{200B}-\x{200F}\x{202A}-\x{202E}\x{2060}-\x{2064}]' -- '*.md' '*.mdc' '*.json'
```

They can hide text from a human reader. False positives happen, for example in emoji and right-to-left languages. The command needs a UTF-8 locale; if your system lacks `C.UTF-8`, use `en_US.UTF-8`.

## 4. Don't trust commit dates

A commit's author can set any date. AI-Hulud copies the message and date of the previous commit. For your own GitHub repository, check the **push** time:

```bash
gh api repos/OWNER/REPO/activity --jq '.[] | [.timestamp, .activity_type, .ref, .actor.login] | @tsv'
```

## If you find a backdoor

1. Don't open the project in an agent or editor.
2. From a clean device, revoke GitHub, npm and cloud tokens.
3. Check the account's other repositories.
4. Remove the backdoor and check every branch.
5. Warn anyone who may have cloned the project.

## Limitations

The check only sees git-tracked files on the current branch. It does not look for malicious code in dependencies or ordinary scripts. An empty result does not prove a project is safe.

Social versions: [Telegram](telegram.en.txt), [X / Twitter](twitter.en.txt)
