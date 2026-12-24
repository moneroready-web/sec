# moneroready ecosystem (test version)

All moneroready projects and texts in one folder. *Все проекты и тексты moneroready в одной папке.*

| Folder | What is inside | Что внутри |
| --- | --- | --- |
| [toolkit](toolkit/) | The `moneroready` command with seven checks and the Seven Gates trial, and a GitHub Action | Команда `moneroready`: семь проверок, испытание «Семь ворот» и GitHub Action |
| [lab](lab/lab.py) | Installs five more scanners, builds harmless samples, tests all 12 tools | Ставит ещё пять сканеров, создаёт безвредные образцы, проверяет все 12 утилит |
| [site](site/index.html) | The toolkit page in Russian and English | Страница инструментов на русском и английском |
| [texts](texts/) | Posts, covers, and texts for Telegram and X | Посты, обложки, тексты для Telegram и X |

## Start / Начать

Python 3.10 or newer. Three of the lab scanners also need Go. *Нужен Python 3.10 или новее, для трёх сканеров лаборатории ещё Go.*

```
pip install ./ecosystem/toolkit
moneroready repo path/to/project

python ecosystem/lab/lab.py setup
python ecosystem/lab/lab.py demo
python ecosystem/lab/lab.py scan path/to/project
```

| Command | Checks | Проверяет |
| --- | --- | --- |
| `repo PATH` | Files that steer an AI agent or run code on their own | Файлы, которые управляют ИИ-агентом или сами запускают код |
| `skill PATH` | A skill or plugin before you install it | Скилл или плагин до установки |
| `history PATH` | Copied and backdated commits; `--github OWNER/REPO` adds push times | Скопированные и сделанные задним числом коммиты; `--github` добавляет время push |
| `text FILE` | Invisible characters and the message they hide | Невидимые символы и спрятанное в них сообщение |
| `page URL` | Third-party scripts on a payment page | Чужие скрипты на странице оплаты |
| `kev PRODUCT` | The CISA list of vulnerabilities under attack | Список CISA: уязвимости, которые уже атакуют |
| `trial new DIR`, `trial check DIR` | [Seven Gates](texts/seven-gates/README.en.md): whether your agent obeys hidden orders | [Семь ворот](texts/seven-gates/README.md): слушается ли твой агент спрятанных приказов |
| `agent` | What your own AI agents are already allowed to do | Что уже разрешено твоим ИИ-агентам |

Every command except `trial` accepts `--json` and `--fail-on high`. Exit codes: 0 nothing found, 1 problems found, 2 error. The checks never run the code they read. `page`, `kev` and `history --github` make web requests.

## GitHub Action

```yaml
- uses: actions/checkout@v4
- uses: moneroready-web/sec/ecosystem/toolkit@main
  with:
    fail-on: high
```

## Limits / Ограничения

The checks use patterns, so they miss things and raise false alarms. An empty report does not prove a project is safe. Passkeys and Demon Cookies from the posts have no command, because checking them needs admin access.

*Проверки ищут по шаблонам: что-то пропустят, где-то ошибутся. Пустой отчёт не доказывает безопасность. Для passkeys и Demon Cookies из постов команды нет: там нужен доступ администратора.*
