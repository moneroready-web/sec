# Кибербезопасность: главное на 24 декабря 2026

![Семь колец, каждое подписано одной из новостей](cover-ru.png)

[English version](README.en.md)

Под Рождество атакуют ИИ-агентов, корзины интернет-магазинов и корпоративные платформы. Семь главных тем декабря и что с ними делать.

## 1. ServiceNow: zero-day в AI Platform

Уязвимость **CVE-2026-138442** позволяет без авторизации выйти из песочницы и выполнить произвольный код. ServiceNow подтвердила ограниченную эксплуатацию до выхода патча. 22 декабря CISA внесла её в каталог KEV и дала федеральным ведомствам США срок до **25 декабря**.

**Что делать:** облачные инстансы ServiceNow обновила сама. Если у вас self-hosted, ставьте обновление немедленно.

Источники: [BleepingComputer](https://www.bleepingcomputer.com/news/security/servicenow-warns-of-ai-platform-zero-day-exploited-in-attacks/), [SecurityWeek](https://www.securityweek.com/cisa-calls-for-urgent-patching-of-servicenow-flaw-exploited-as-zero-day/)

## 2. LeaderboardCoup: около 9100 вредоносных скиллов для ИИ-агентов

21 декабря JFrog рассказала о кампании в каталоге skills.sh. Подделки копировали названия популярных скиллов и накруткой попадали в топ. При установке агент запускал скрипт, который на Windows загружал стилер паролей, cookie и криптокошельков. Часть подделок прошла все три сканера, показанные на сайте.

**Что делать:** читайте скилл и его скрипты до установки и не верьте рейтингу. Если поставили подделку, меняйте пароли с чистого устройства, перевыпускайте токены и считайте кошельки скомпрометированными.

Источники: [The Hacker News](https://thehackernews.com/2026/12/nearly-5000-fake-ai-agent-skills-flood.html), [Computerworld](https://www.computerworld.com/article/4264708/your-ai-coding-agents-next-skill-could-be-a-malware-delivery-system-2.html)

## 3. AI-Hulud: червь в конфигах ИИ-агентов

Червь с помощью украденных токенов GitHub добавляет в репозитории жертвы стилер и файлы, которые агенты и редакторы подхватывают автоматически. Air Security насчитала около 385 репозиториев в 50 аккаунтах. Червь копирует сообщение и дату последнего коммита, поэтому история выглядит нетронутой.

**Что делать:** проверьте хуки Claude Code и Gemini CLI, правила Cursor и задачи VS Code в своих и клонированных репозиториях. Ограничьте права и срок жизни токенов GitHub.

> Источники расходятся в том, входят ли в список заражаемых файлов `Agents.md` и `Claude.md`. Проверяйте и их.

Источники: [TechCrunch](https://techcrunch.com/2026/12/15/a-new-kind-of-cyberattack-is-targeting-coding-agents/), [The Outpost](https://theoutpost.ai/news-story/a-worm-that-infects-ai-coding-agents-through-their-own-config-files-is-spreading-on-github-35214/)

## 4. DigiCert: скиммер в корзине

22 декабря Sansec нашла в корзине DigiCert код, который крал данные карт, включая CVV. Он попал туда через сторонний сервис перевода OneLink. Данные уходили по WebRTC. Признаков того, что затронуты сертификаты, Sansec не сообщает.

**Что делать:** если вводили карту в корзине DigiCert за последние 30 дней, проверьте выписку. Владельцам сайтов стоит убрать сторонние скрипты со страниц оплаты.

Источники: [Sansec](https://sansec.io/research/quickfetch-supply-chain-attacks), [BleepingComputer](https://www.bleepingcomputer.com/news/security/digicert-barnes-and-noble-sites-compromised-to-steal-credit-cards/)

## 5. Demon Cookies: фишинг Microsoft 365 в обход MFA

Приманка выглядит как запрос Adobe Sign. Фишинговый набор встаёт между жертвой и настоящим входом Microsoft и забирает сессионную cookie уже после подтверждения MFA. Число пострадавших не раскрыто.

**Что делать:** переходите на passkeys или ключи FIDO2 и следите за регистрацией новых устройств.

Источник: [The Hacker News](https://thehackernews.com/2026/12/new-demon-cookies-phishing-kit-enables.html)

## 6. CISA: 22 эксплуатируемые уязвимости за один день

16 декабря в каталог KEV попали сразу 22 записи. Среди них:

| Продукт | CVE |
|---|---|
| Cisco ASA/FTD | CVE-2026-131524 |
| Fortinet FortiWeb | CVE-2026-142383 |
| SAP NetWeaver AS ABAP | CVE-2026-120017 |
| F5 BIG-IP | CVE-2026-41225 |
| Veeam Service Provider Console | CVE-2026-58072, CVE-2026-58073 |

**Что делать:** начните с того, что доступно из интернета. Срок для Cisco и FortiWeb истёк 19 декабря. Одного патча мало, ищите и следы взлома.

Источники: [CISA](https://www.cisa.gov/news-events/alerts/2026/12/16/cisa-adds-22-known-exploited-vulnerabilities-catalog), [Security Affairs](https://securityaffairs.com/205774/security/u-s-cisa-adds-a-record-breaking-22-vulnerabilities-to-its-known-exploited-vulnerabilities-catalog.html)

## 7. Крупные инциденты: Changi и LG Energy Solution

- **Аэропорт Чанги (Сингапур)** подтвердил кражу данных о бронированиях, включая паспортные, примерно 1,7 млн пассажиров. Банковские данные, по его словам, не затронуты. [Источник](https://thenextweb.com/news/changi-airport-hack-passport-data-1-7-million-passengers)
- **LG Energy Solution** после атаки 6 декабря остановила все 15 заводов в мире, затем начала перезапуск. Тип атаки компания не назвала. [Источник](https://www.bleepingcomputer.com/news/security/lg-energy-solution-cyberattack-disrupts-global-production/)

## Чек-лист перед праздниками

- [ ] Обновить ServiceNow, Cisco ASA/FTD, FortiWeb, F5, SAP и Veeam
- [ ] Проверить скиллы, хуки и конфиги ИИ-агентов
- [ ] Перевыпустить старые токены GitHub и сократить их права
- [ ] Включить passkeys или FIDO2 хотя бы администраторам
- [ ] Проверить сторонние скрипты на страницах оплаты
- [ ] Назначить дежурного на праздники

---

*Подготовлено с помощью ИИ по результатам поиска на 24.12.2026. Полные тексты статей не открывались, поэтому перед техническими решениями сверяйтесь с бюллетенями вендоров.*

Версии для соцсетей: [Telegram](telegram.txt), [X / Twitter](twitter.txt)
