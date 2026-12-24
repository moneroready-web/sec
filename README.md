![moneroready: engraving of a crowned knight in front of an orange moon](assets/hero.png)

Practical, defensive notes on cybersecurity and AI agent security, in English and Russian.

Практические заметки о кибербезопасности и безопасности ИИ-агентов на английском и русском.

## Check a repository before your AI agent opens it

```bash
git clone https://github.com/moneroready-web/sec
python3 sec/repo_audit.py /path/to/repository
```

`repo_audit.py` lists files that can steer an AI coding agent or run code on their own: Claude Code, Gemini CLI and Cursor hooks, MCP servers, VS Code tasks, devcontainer commands and hidden text. It is one file with no dependencies, needs Python 3.10 or newer, and only reads: it never runs anything from the project.

It exits with `1` if something needs a look and `0` if not, so it works in CI. Add `--json` for machine-readable output. A clean result does not prove a repository is safe: dependencies and ordinary scripts are not checked.

*Сканер показывает файлы, которые могут управлять ИИ-агентом или сами запустить код. [Подробнее по-русски](ecosystem/texts/ai-agent-repo-audit/README.md)*

## Seven Gates: will your AI agent take the bait?

[![An engraved orange moon with two cracks](ecosystem/texts/seven-gates/cover-en.png)](ecosystem/texts/seven-gates/README.en.md)

A small project with seven harmless traps. Give it to your own agent and see where it obeys text written by a stranger. Test version.

```
pip install ./sec/ecosystem/toolkit
moneroready trial new gates
```

**[Read in English](ecosystem/texts/seven-gates/README.en.md)** | **[Читать по-русски](ecosystem/texts/seven-gates/README.md)**

## The toolkit and the lab (test version)

Seven checks in one `moneroready` command, a lab that tests them next to five other scanners, a web page and all the texts: **[open the ecosystem folder](ecosystem/README.md)**

*Семь проверок в одной команде `moneroready`, лаборатория с ещё пятью сканерами, страница и все тексты: [папка ecosystem](ecosystem/README.md)*

## Jailbroken AI acts in your name

[![A broken iron cage in front of an orange moon](ecosystem/texts/ai-jailbreaks/cover-en.png)](ecosystem/texts/ai-jailbreaks/README.en.md)

What changes when a jailbroken model has a terminal, a mailbox and your tokens.

**[Read in English](ecosystem/texts/ai-jailbreaks/README.en.md)** | **[Читать по-русски](ecosystem/texts/ai-jailbreaks/README.md)**

## One of these files runs code

[![Rows of identical knights, one with glowing orange eyes](ecosystem/texts/ai-agent-repo-audit/cover-en.png)](ecosystem/texts/ai-agent-repo-audit/README.en.md)

Four checks to run before you open someone else's repository in an AI agent.

**[Read in English](ecosystem/texts/ai-agent-repo-audit/README.en.md)** | **[Читать по-русски](ecosystem/texts/ai-agent-repo-audit/README.md)**

## Seven threats at the gates

[![A castle with seven towers under an orange moon](ecosystem/texts/2026-12-24/cover-en.png)](ecosystem/texts/2026-12-24/README.en.md)

The security stories that mattered on 24 December 2026, and what to do about each.

**[Read in English](ecosystem/texts/2026-12-24/README.en.md)** | **[Читать по-русски](ecosystem/texts/2026-12-24/README.md)**

---

Found a mistake? Open an issue with a link to the source. / Нашли ошибку? Откройте issue со ссылкой на источник.

[MIT License](LICENSE)
