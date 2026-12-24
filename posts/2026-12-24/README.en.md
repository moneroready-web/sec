# Cybersecurity: the top stories on 24 December 2026

![Seven rings, each labelled with one of the stories](cover-en.png)

[Русская версия](README.md)

Attackers are spending the run-up to Christmas on AI agents, shopping carts and enterprise platforms. Seven big December stories and what to do about them.

## 1. ServiceNow: a zero-day in AI Platform

**CVE-2026-138442** lets an unauthenticated attacker escape the sandbox and run arbitrary code. ServiceNow confirmed limited exploitation before the patch. CISA added it to the KEV catalog on December 22, with a **December 25** deadline for US federal agencies.

**What to do:** ServiceNow has updated the instances it hosts. If you self-host, patch immediately.

Sources: [BleepingComputer](https://www.bleepingcomputer.com/news/security/servicenow-warns-of-ai-platform-zero-day-exploited-in-attacks/), [SecurityWeek](https://www.securityweek.com/cisa-calls-for-urgent-patching-of-servicenow-flaw-exploited-as-zero-day/)

## 2. LeaderboardCoup: about 9,100 malicious AI agent skills

On December 21, JFrog disclosed a campaign on the skills.sh directory. Fakes copied the names of popular skills and used inflated install counts to climb the rankings. On install, the agent ran a script that, on Windows, downloaded a stealer for passwords, cookies and crypto wallets. Some fakes passed all three scanners shown on the site.

**What to do:** read a skill and its scripts before installing, and don't trust rankings. If you installed a fake, change passwords from a clean device, rotate tokens and treat wallets as compromised.

Sources: [The Hacker News](https://thehackernews.com/2026/12/nearly-5000-fake-ai-agent-skills-flood.html), [Computerworld](https://www.computerworld.com/article/4264708/your-ai-coding-agents-next-skill-could-be-a-malware-delivery-system-2.html)

## 3. AI-Hulud: a worm in AI agent configs

Using stolen GitHub tokens, the worm adds a stealer and files that agents and editors load automatically to the victim's repositories. Air Security counted about 385 repositories across 50 accounts. The worm copies the last commit's message and date, so the history looks untouched.

**What to do:** check Claude Code and Gemini CLI hooks, Cursor rules and VS Code tasks in your own and cloned repositories. Limit the permissions and lifetime of GitHub tokens.

> Sources disagree on whether `Agents.md` and `Claude.md` are among the infected files. Check them too.

Sources: [TechCrunch](https://techcrunch.com/2026/12/15/a-new-kind-of-cyberattack-is-targeting-coding-agents/), [The Outpost](https://theoutpost.ai/news-story/a-worm-that-infects-ai-coding-agents-through-their-own-config-files-is-spreading-on-github-35214/)

## 4. DigiCert: a skimmer in the shopping cart

On December 22, Sansec found code in DigiCert's cart that stole card data, including CVVs. It arrived through OneLink, a third-party translation service, and sent data out over WebRTC. Sansec reports no evidence that certificates were affected.

**What to do:** if you entered a card in DigiCert's cart in the past 30 days, check your statement. Site owners should remove third-party scripts from payment pages.

Sources: [Sansec](https://sansec.io/research/quickfetch-supply-chain-attacks), [BleepingComputer](https://www.bleepingcomputer.com/news/security/digicert-barnes-and-noble-sites-compromised-to-steal-credit-cards/)

## 5. Demon Cookies: Microsoft 365 phishing that gets past MFA

The lure looks like an Adobe Sign request. The kit sits between the victim and the real Microsoft login and takes the session cookie after MFA is approved. The number of victims has not been disclosed.

**What to do:** move to passkeys or FIDO2 keys, and monitor new device registrations.

Source: [The Hacker News](https://thehackernews.com/2026/12/new-demon-cookies-phishing-kit-enables.html)

## 6. CISA: 22 exploited vulnerabilities in one day

On December 16, 22 entries joined the KEV catalog at once. Among them:

| Product | CVE |
|---|---|
| Cisco ASA/FTD | CVE-2026-131524 |
| Fortinet FortiWeb | CVE-2026-142383 |
| SAP NetWeaver AS ABAP | CVE-2026-120017 |
| F5 BIG-IP | CVE-2026-41225 |
| Veeam Service Provider Console | CVE-2026-58072, CVE-2026-58073 |

**What to do:** start with anything exposed to the internet. The Cisco and FortiWeb deadline passed on December 19. A patch alone is not enough, so look for signs of compromise too.

Sources: [CISA](https://www.cisa.gov/news-events/alerts/2026/12/16/cisa-adds-22-known-exploited-vulnerabilities-catalog), [Security Affairs](https://securityaffairs.com/205774/security/u-s-cisa-adds-a-record-breaking-22-vulnerabilities-to-its-known-exploited-vulnerabilities-catalog.html)

## 7. Major incidents: Changi and LG Energy Solution

- **Changi Airport (Singapore)** confirmed the theft of booking data, including passport details, for about 1.7 million passengers. It says no banking data was affected. [Source](https://thenextweb.com/news/changi-airport-hack-passport-data-1-7-million-passengers)
- **LG Energy Solution** halted all 15 of its plants worldwide after an attack on December 6, then began restarting them. It has not named the type of attack. [Source](https://www.bleepingcomputer.com/news/security/lg-energy-solution-cyberattack-disrupts-global-production/)

## Pre-holiday checklist

- [ ] Update ServiceNow, Cisco ASA/FTD, FortiWeb, F5, SAP and Veeam
- [ ] Check AI agent skills, hooks and configs
- [ ] Rotate old GitHub tokens and reduce their permissions
- [ ] Turn on passkeys or FIDO2, at least for administrators
- [ ] Review third-party scripts on payment pages
- [ ] Put someone on call for the holidays

---

*Prepared with AI from search results on 24 December 2026. The full articles were not opened, so check vendor advisories before making technical decisions.*

Social versions: [Telegram](telegram.en.txt), [X / Twitter](twitter.en.txt)
