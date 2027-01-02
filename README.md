# SecDailyBrief

[![tests](https://github.com/itsanewborn-GIT/SecDailyBrief/actions/workflows/tests.yml/badge.svg)](https://github.com/itsanewborn-GIT/SecDailyBrief/actions/workflows/tests.yml)
[![release](https://img.shields.io/github/v/release/itsanewborn-GIT/SecDailyBrief)](https://github.com/itsanewborn-GIT/SecDailyBrief/releases/latest)
[![license](https://img.shields.io/github/license/itsanewborn-GIT/SecDailyBrief)](LICENSE)
[![platforms](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-informational)](#installation)
[![languages](https://img.shields.io/badge/interface-9%20languages-informational)](#what-it-does)

**214 sources catalogued, up to 212 attempted, one e-mail out. Every line traced to its source.**

![The control panel](docs/panel.png)

## Contents

- [What it does](#what-it-does)
- [Why not an RSS reader?](#why-not-an-rss-reader)
- [Connecting the alert channels](#connecting-the-alert-channels)
- [Editions : plusieurs vues, une seule mécanique](docs/EDITIONS.md)
- [Archive locale datée et vue tendances](docs/ARCHIVE.md)
- [Coûts et exploitation](docs/COUTS-EXPLOITATION.md)
- [Installation](#installation)
- [Principles](#principles)
- [Development](#development): [packaging](#packaging), [versioning](#versioning),
  [continuous integration](#continuous-integration), [encoding](#encoding)
- [Licence](#licence)

## What it does

- **214 sources** catalogued (193 feeds and 21 API collectors), **up to 212 attempted** in a fully configured run (two feeds are voluntarily disabled: CERT Santé temporarily and NÚKIB in offline observation; FrenchBreaches keeps its main feed with an official blog fallback; four API collectors wait for optional keys and the optional VulDB RSS monitor is off by default). The report denominator counts only the sources actually attempted. Includes CERT and public-authority advisory feeds such as CERT-FR,
  CERT-EU, NCSC, BSI, CSIRT Italia, INCIBE, CERT.at, NSM, NCSC-FI, NKI, DNSC, SK-CERT and more.
  Foreign advisory titles are **translated to English** by tables written from real titles, not
  guessed vocabulary.
- **Exposure, not just severity**: every CISA KEV entry carries its **remediation deadline**,
  and the forty highest-scoring CVEs of a run are enriched with the **CISA SSVC decision**
  (exploitation, automatable, technical impact) before ranking.
- **Your stack first**: the products you list drive the ranking. A flaw in your firewall
  outranks a theoretical one elsewhere. While you type a product name, a **local clickable
  catalogue** proposes its usual keywords (157 products plus 14 vetted listed companies;
  no network, no model) without overwriting what you typed. An ambiguous prefix such as
  `IBM` offers the matching product names to click; a precise name offers keywords.
  Click adds a term to the field; “Add / update” still decides what is saved.
  See [docs/SUGGESTIONS-STACK.md](docs/SUGGESTIONS-STACK.md).
- **Cross-checked, not merely aggregated.** When three independent sources report the same CVE,
  the brief says so (`3 sources`) and raises its rank; a CVE carried by one feed alone is not
  presented as if three outlets had confirmed it. A source that stops answering is counted and
  named in the report rather than silently dropped.
- **Alerts within three hours**, by e-mail, Slack, Discord, Telegram or BlueSky, on top of the daily
  report, and each channel is a checkbox. Each address field explains itself: hover for one
  sentence, click for the illustrated step-by-step guide
  [below](#connecting-the-alert-channels).
- **Official incident disclosures** from Google, Microsoft, AWS, Apple, OpenAI and SEC EDGAR
  8-K Item 1.05 also alert on their own, below the usual score threshold and ahead of other
  alerts in the hourly pass (the alert cap defaults to 10 items). EDGAR filings are read from
  the full-text search over a date range rather than from `getcurrent`, which served only
  about an hour and a half of filings, so a Sunday filing reaches the Monday pass. The
  matching stays keyword-based for the five vendor blogs; the engine README documents the
  limits.
- **Nine interface languages**: French, English, Dutch, German, Spanish, Italian, Portuguese,
  Hindi, Chinese.
- **Windows and Linux**, both built and tested in CI, and the Linux build verified by hand.
- **Daily e-mail in the formats you tick**: Text, HTML, PDF and JPG are independent checkboxes.
  Text and HTML are alternative bodies; PDF and JPG are attachments. Text + HTML remains the
  default. A JPG report is a numbered set of images; since JPEG cannot carry links, ticking JPG
  also adds the clickable HTML body. If PDF or JPG generation fails, the chosen body format(s)
  still go out without that attachment. Immediate alerts stay in text.
- **The essentials first**: the PDF opens on an “At a glance” strip with the run's counters and
  top three priorities. The local HTML preview gets a compact, escaped version of the same
  overview under a clear “LOCAL PREVIEW — NOTHING SENT” banner; the HTML e-mail keeps the
  engine's original rendering.
- **Preview before any sending setup**: `--preview` or **Voir un aperçu** works with an empty
  sender address, no password and no SMTP settings. It writes `preview.html` and
  `preview.txt`, changes no state and shows that nothing was sent.
- **Only the share logos are remote images.** The daily HTML e-mail, its local preview and
  dated archive pages, and the ordinary and AI alert e-mails end with the same “Partager sur”
  footer: 20×20 X, Bluesky and Telegram logos hosted on GitHub Pages, then **Discord as a
  plain text link** (no Discord logo). Loading the logos reveals your IP to that host; a mail
  client that blocks images shows the alt text and keeps the link usable. Discord has no
  official pre-filled web intent: its text link opens the Discord web client and you paste the
  alert there. The archive index and plain-text
  versions have no image.
- **Several editions, one engine**: an optional `editions.json` names profiles with their own
  recipient, window, format, title or perimeter. `--run --edition direction` and
  `--preview --edition direction` reuse the same verified engine; a named run keeps its own
  state. See [docs/EDITIONS.md](docs/EDITIONS.md); there is no secret in a profile.
- **A dated local archive, seven days**: the reports actually sent are copied under the data
  folder's `archive/`: one JSON per day is the source of truth, and its dated HTML page, the
  text and the index page are rebuilt from it without the engine or a server. The **Archive**
  button opens a date picker checked against the archived dates, a month list that works
  without JavaScript, and previous/next links on every page. Retention is seven dates and
  **Effacer toutes les données locales** removes the archive. See [docs/ARCHIVE.md](docs/ARCHIVE.md).
- **A trends view**: the **Tendances** button draws the seven full days before today (volume,
  critical share in red), the critical share and median, and the top sources, from the
  engine's own `weekly_stats`, `trend_line` and `sources_line`, with the daily series read
  from `stats.db` on the same seven-day window and threshold.
- **Exposure of your versions**: the **My versions** panel records the vendor, product and
  version you run and asks NVD for the CVE that affect that exact CPE, with KEV, SSVC, fixed
  version, end-of-life date and patch lag. A selected row can be **updated in place** under the
  same stable identifier; a CPE left over from the previous version is cleared.

The engine itself lives in [`Sec_Daily_report-`](https://github.com/itsanewborn-GIT/Sec_Daily_report-)
and is used here **without modifying it**: fetched at a pinned commit, checksummed, and
configured from the outside. [`SOURCES.md`](https://github.com/itsanewborn-GIT/Sec_Daily_report-/blob/d1e4149ea6cb95cdece56d7a32e8116b921a20d4/SOURCES.md)
lists every source, and every candidate examined and refused with its measurements.

The program does not run continuously: it wakes up, works for three to six minutes, then
stops. No account, no intermediary server, no telemetry. What it needs in disk, time, network
and optional API keys is listed in [docs/COUTS-EXPLOITATION.md](docs/COUTS-EXPLOITATION.md).

### Exposure of your versions

The **My versions** button opens an inventory of vendor, product and version. The check
resolves the NVD CPE for the version (`cpeName`), lists the CVE that affect it, reads the
CISA KEV and SSVC fields, derives the fixed version from the CPE ranges, and asks
endoflife.date for the latest version of the cycle, the end-of-life date and the patch lag.
It gives a reasoned exposure level, a short summary, actions, the top 15 CVE with the total,
and the request behind each result. The inventory is kept in `actifs.json` in the data
folder; the same check runs as `python -m secdailybrief --exposition`.

If NVD returns no CPE for the product, the check falls back to a 90-day NVD keyword search.
That result is marked approximate, gives no exposure level, and is never presented as a
verdict.

## Why not an RSS reader?

You could follow the same feeds in Inoreader or FreshRSS. Three things would be missing.

- **The titles stay in their original language.** A CERT-FR advisory arrives in French, a
  SI-CERT one in Slovenian, a SK-CERT one in Slovak. A reader shows them as published; this
  program rewrites the advisory formulas from tables written on real titles, so a product name
  survives, and translates the dates inside the title too.
- **"Known exploited" is not a date.** Every CISA KEV entry carries its remediation deadline, and
  the ranking uses the CISA SSVC decision (exploitation, automatable, technical impact) rather
  than publication order.
- **A feed does not know your stack.** The products you list decide what rises to the first
  screen, and an advisory touching one of them triggers an alert within three hours instead of
  waiting for the morning.

A reader shows you everything and lets you decide. This program decides what deserves the first
screen and says why.

## API keys (all optional)

The brief works without any account. Six keys improve it now (NVD, GitHub, Ransomware.live,
VulnCheck, abuse.ch and AlienVault OTX). The **single abuse.ch Auth-Key** covers all four programmes —
MalwareBazaar, ThreatFox, URLhaus and YARAify; only MalwareBazaar has an active collector,
the other three are reserved. All keys are entered in **Settings → Advanced settings**, and
all kept in the secret store. The sole compatibility exception is a pre-1.7.9 key still
present in `config.json`: it is copied to the store and removed from the file at startup
when the store is available, and kept readable only if that migration fails (the journal
then names it). Windows protects the store with
DPAPI and Linux uses the desktop keyring when available; on Linux without a keyring the file is
base64 in clear, mode 0600. See [docs/PROTECTION.md](docs/PROTECTION.md) and run `--doctor` for
the active case.

- **NVD**: 30 lookups instead of 10. Free key at
  [nvd.nist.gov/developers/request-an-api-key](https://nvd.nist.gov/developers/request-an-api-key).
- **GitHub**: 5 000 advisory requests an hour instead of 60. A personal access token with no
  scope is enough.
- **Ransomware.live**: the PRO API instead of the anonymous one.
- **VulnCheck KEV**: the vulncheck.com Community catalogue of vulnerabilities exploited in the
  wild, broader than CISA's and earlier - CVE-2026-140097 was listed there on 1 December, ten
  days before CISA added it. The catalogue is **free**; the terms ask for attribution, which the
  report gives by naming the source. To get a token: create a free account at
  [console.vulncheck.com](https://console.vulncheck.com), then open
  [console.vulncheck.com/settings/tokens](https://console.vulncheck.com/settings/tokens) and
  generate one; paste it here. Without it the source stays silent and nothing else changes; with it, the
  brief reports only what the canaries saw or what ransomware already uses, and never repeats a
  CVE CISA already lists.
- **MalwareBazaar (abuse.ch)**: the optional Auth-Key enables read-only metadata from
  `recent_detections` for recently labelled malware samples. Results are rolled up **one
  article per family over 24 h** (case-insensitive), sorted by score, sample count and
  recency, with the prior six-day average and filename diversity. A family with **at least
  50 distinct samples in 24 h** gets a numeric score above the alert threshold and is
  deduplicated weekly; this is a broad-distribution proxy, **not a count of infected
  people** or proof of compromise. Text fields never create a signal; only a numeric
  filename-diversity bonus capped at +2 can add to the score. No sample upload or download
  is used. The same single field and key cover **ThreatFox**, **URLhaus** and **YARAify**; their
  collectors remain reserved/inactive for now. Never paste the key in another provider
  field; the abuse.ch field accepts the raw Auth-Key only. Older versions with four separate
  abuse.ch fields are migrated automatically to this one shared encrypted key.
- **AlienVault OTX (optional, free)**: create a free account and paste the API key from
  [otx.alienvault.com/settings](https://otx.alienvault.com/settings) into the separate
  **AlienVault OTX (clé API)** field. The engine reads the recent public community pulses from
  `pulses/activity`, one article per pulse, with weight 1 and the explicit mention that they are
  unverified community reports. They enrich the daily Threat Intelligence section but never
  trigger an alert on their own. Only public TLP white/clear pulses are retained; no indicator
  values are copied, no pulse is created or modified, and no paid feature is required.

- **VulDB RSS (optional, off by default)**: no API key or credits. Tick **Activer le flux VulDB** in Advanced settings to poll `https://vuldb.com/rss/recent`; only `Risk: critical` CVE entries with an official VulDB link are kept. The default **Limiter VulDB aux produits de ma stack** setting keeps only matches from the configured stack; untick it for all critical entries. Because the feed stops at 100 entries (about 1 h 30), a dedicated hourly task `SecDailyBrief-VulDB` fills a bounded cache (`vuldb_seen.json`, 72 h, 4 000 entries) for the next daily report; it never sends an email and the source never triggers an alert alone. A fixed-weight report-only source; attribution **VulDB (CC BY-NC-SA 4.0)** appears with every entry and sharing is subject to that licence. API access with daily credits is not used.

## Installation

1. Download an archive from the [published releases](../../releases/latest): `win64` or
   `linux-x86_64`, each in a normal and a portable variant.
2. Extract it wherever you like, then run `SecDailyBrief` (`SecDailyBrief.exe` on Windows).
3. The wizard asks for your language, your sending address and an app password, not your usual
   password. For Gmail: <https://myaccount.google.com/apppasswords>.
4. **Test sending** checks the configuration before saving it, then **Finish** creates the
   scheduled task, either the Windows Task Scheduler or a systemd timer on Linux. The hour you
   pick is this computer's local time; the time zone field below it only decides which day the
   engine treats a report as covering.

Opening another copy of SecDailyBrief never silently adopts an existing scheduled task that
points to another valid executable: a dialog lists the old path, the new path and the tasks
concerned, and **No** leaves them unchanged. A legacy console task or a task whose executable
has disappeared is updated automatically. The startup check never creates a missing task;
changing the schedule itself still happens when you save the settings.

![The first-run wizard](docs/wizard.png)

## Connecting the alert channels

Immediate alerts can also go to **Discord**, **Slack**, **Telegram** or **BlueSky**, in addition to
e-mail. Each channel has its own checkbox in **Settings → Alerts** or at the end of the
setup wizard. A blue **?** beside a channel field shows a one-sentence summary on hover;
click it to open this section in your browser, with the corresponding illustration and
steps.

The images below are illustrations, not screenshots: provider menus move between versions, the
steps do not. They show no token or webhook of yours.

Where do these addresses go? Not into `config.json`. A webhook URL is a credential: anyone who
holds it can post to your channel. It is therefore stored with your mail password — in
`secret.dpapi` on Windows, in the desktop keyring on Linux — and it is sent to the service it
addresses on every alert. The BlueSky app password is stored in the same secret store; the
account identifier is stored there too, never in the readable configuration. See
[docs/PROTECTION.md](docs/PROTECTION.md) and run `--doctor` for the active case on your machine.

Webhook URLs must use `https://` by default. An `http://` address is accepted only after an
explicit confirmation for a self-hosted endpoint: the application records `webhooks_http: true`
in `config.json` (or reads `WEBHOOKS_HTTP=1` for existing command-line installations), and warns
that both the URL and the alert content will travel unencrypted.

How much the secret store protects them depends on the system. On Windows the system encrypts
it, and a copy taken to another account or another computer is unreadable. On Linux the
application keeps the secret in the desktop keyring (Secret Service) when the session has
one, and leaves only a marker in the file. On a Linux machine with no keyring — a server, a
container, a session without one — there is nothing to encrypt with: the file then holds
base64, not ciphertext, and its only protection is that you alone can read it (mode 0600),
and root. `--doctor` says which of the two you have; in the second case, treat the file as a
password.

### BlueSky

BlueSky needs **two** values: the account identifier and an **app password** dedicated to
SecDailyBrief.

1. Open Bluesky, then **Settings → Privacy & security → App passwords → Add App Password**.
   In the French interface: **Paramètres → Confidentialité et sécurité → Mots de passe
   d'application → Ajouter un mot de passe d'application**. Name it `SecDailyBrief` and copy
   the generated password: Bluesky shows it only once. Never use your main account password.
2. The identifier is the account handle, for example `name.bsky.social` (a leading `@` is
   accepted) or a DID. This channel targets accounts hosted on `bsky.social`; identifiers on
   another personal data server are not resolved.
3. Paste the identifier into the first box and the app password into the second, masked box.
4. To revoke it later: **Settings → Privacy & security → App passwords**, delete that entry.
   Publishing stops on the next alert.

Alerts are posted through the AT Protocol (`https://bsky.social`) with a conservative local
count of 300 units (NFC, combining marks excluded; extended grapheme clusters such as ZWJ
emoji may count as several units), also capped at 3,000 UTF-8 bytes. The short link and the
same alert header as the other channels are used.

### Discord

![Discord: Server Settings, Integrations, Webhooks](docs/img/discord-webhook.png)

1. Open the server where the alerts should arrive, then **Server Settings**.
2. In the left column, choose **Integrations**, then **Webhooks**, then **New Webhook** ①.
3. Give it a name (`SecDailyBrief alerts`), and pick the channel it posts to.
4. Click **Copy URL** ③. The address looks like
   `https://discord.com/api/webhooks/123456789/AbCdEf…`.

Paste that whole address into the Discord field. It is not a channel link and not an invite: if
what you copied starts with `https://discord.gg/`, it is the wrong thing.

Permissions needed: **Manage Webhooks** on that channel. You do not need to be the server owner.

### Slack

![Slack: Incoming Webhooks, Add New Webhook to Workspace](docs/img/slack-webhook.png)

1. Go to <https://api.slack.com/apps>, create an app (or pick an existing one).
2. In the app, open **Incoming Webhooks** and turn the feature on.
3. Click **Add New Webhook to Workspace** ①, then choose the channel ③.
4. Slack shows a URL like `https://hooks.slack.com/services/T00000000/B00000000/XXXXXXXX`.

Paste that address into the Slack field. It is tied to the channel you picked: to post in two
channels, create two webhooks and two entries, or use a channel that forwards.

A Slack *incoming webhook* URL is enough. You do not need a bot token, and you do not need to
publish the app.

### Telegram

![Telegram: BotFather, /newbot, the token](docs/img/telegram-bot.png)

Telegram needs **two** values, which is why this field has two boxes.

1. Open a chat with **@BotFather**, send `/newbot` ①, choose a name and a username ending in
   `bot`. BotFather answers with a token like `123456789:AAH…`. That is the **first box**.
2. The **second box** is the chat identifier. The simplest way to get it: add your bot to the
   channel or group, post a message there, then open
   `https://api.telegram.org/bot<your-token>/getUpdates` in a browser and read
   `"chat":{"id":-1001234567890, …`. Private chats have a positive id, groups and channels a
   negative one, starting with `-100` for supergroups ②.
3. Send your bot a message once, or it cannot write to you: a bot can never start a conversation.

If the token is wrong, Telegram answers `401 Unauthorized`. If the bot is not in the chat, it
answers `403 Forbidden`: the two errors mean different things.

### Testing a channel

The **Tester Slack**, **Tester Discord**, **Tester Telegram** and **Tester Bluesky** buttons
(the labels are currently displayed in French) send only an explicit test message, using the
values currently typed in the form. They do not save those values and do not consume the
alert state. A successful test displays `Message de test accepté par le service.`; an invalid
field or an unreachable service displays an error and sends no alert. The e-mail channel has
its own **Test sending** button in the setup wizard.

The **Tester Bluesky** button creates one explicit test post; alert delivery uses the same
session endpoint with deterministic records, so a repeated test remains a separate, visible
post and never consumes the alert state.

<a id="if-a-webhook-leaks"></a>

### If a credential leaks

Delete it at the source: **Discord** → Integrations → Webhooks → your entry → *Delete*;
**Slack** → your app → Incoming Webhooks → *Remove*; **Telegram** → @BotFather → `/revoke`;
**BlueSky** → Settings → Privacy & security → App passwords → your entry → delete (French:
**Paramètres → Confidentialité et sécurité → Mots de passe d'application**).
For a webhook URL or a Telegram bot token, the old credential stops working immediately. For
BlueSky, deleting the app password immediately prevents new sessions and publications. In each
case the application reports the channel as failing on the next report.

## Principles

- **Nothing is changed on the engine side.** `vendor/veille.py` is downloaded at a precise SHA
  and watched by a checksum; the stack and the configuration are injected from the
  application, before `main()` is called.
- **No monitoring of your machine.** The application reads public feeds and sends an e-mail.
  It reads no document, captures nothing, and transmits nothing to its author.
- **Your settings stay with you**, in `%APPDATA%\SecDailyBrief` on Windows and
  `~/.local/share/SecDailyBrief` on Linux, and are erased from the application itself.

## Development

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install --require-hashes -r requirements-ci.lock
.venv\Scripts\python.exe -m pip install --no-deps --no-build-isolation -e .

.venv\Scripts\python.exe tools\fetch_engine.py --sha <commit>   # fetch the pinned engine
.venv\Scripts\python.exe tools\fetch_engine.py --verify         # replay the checksum check

.venv\Scripts\python.exe -m pytest -q

.venv\Scripts\python.exe -m secdailybrief --doctor          # 12 checks on Windows, 13 on Linux; exit 1 on a failure
.venv\Scripts\python.exe -m secdailybrief --doctor --json   # the same checks, for a script or CI
```

`requirements-ci.lock` is the authoritative, hashed dependency list, generated from
`requirements-ci.in` (which includes `requirements.txt` and `requirements-dev.txt`). CI and the
release install it with `--require-hashes`; the two source lists are inputs to the lock, not a
second installation path.

For agent-driven or local changes, enable the versioned guardrail hook once with
`git config core.hooksPath scripts/hooks`. Before each commit it runs gitleaks when available,
then `tools/garde_fous.py chemins --action commit --staged`: secrets and oversized changes are
refused, sensitive code is allowed with a human-review warning, and automatic merge is not
authorised. CI applies the same policy to pull-request and `main` diffs. Untrusted third-party
text must pass through `tools/garde_fous.py texte` before entering a state document. See
[SECURITY.md](SECURITY.md) for the rules and the explicitly controlled bypass.

### Packaging

Windows:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File build\build.ps1
```

Linux, on a machine whose glibc is no newer than the oldest target:

```bash
PYTHON=python bash build/build.sh
```

A frozen binary requires the glibc of the machine that built it. Built on Ubuntu 26.04 (2.42), the
archive refused to start on Debian 13 (2.41), which is [issue #5](https://github.com/itsanewborn-GIT/SecDailyBrief/issues/5).
CI therefore builds on ubuntu-22.04, and `SDB_GLIBC_MAX` makes the script fail when a built binary
asks for more than that ceiling, so a runner upgrade breaks the build instead of the first launch.

The script first verifies the engine checksum and its origin on GitHub (`--verify --reseau`; a
binary embedding an altered engine would be undetectable once shipped), so a local build needs
network access and fails closed if the pinned commit cannot be confirmed. It then produces
`dist\SecDailyBrief\` and **two** archives: a normal one, and a portable one whose `portable.flag`
file moves the data into a `data\` folder beside the executable. Both contain the executable,
`README.txt`, `LICENSE`, `NOTICE` and `CHANGELOG.md`; the Windows archive also carries
`uninstall.ps1`, the Linux one `uninstall.sh`.

The script refuses to build if any of the five version declarations disagree: the package,
`pyproject.toml`, the four fields of `build/version.txt`, and the titles of the two archive
READMEs.

### Versioning

The numbering starts from a clean base and follows **`1.0.0` → `1.0.1` → `1.0.2`**, then
the same last-digit progression. The current version is **`1.0.2`**; the old chronological
notes are archived outside the active tree.

**Version numbers change only on the owner's explicit request.** Ordinary local work —
commits, tests, reviews, CI runs and fixes — never bumps the version and never creates a
release. Changes accumulate in CHANGELOG.md under the current version until the owner asks
for the next number. Do not create one release per day or per change. When a version is
explicitly requested, only the last number moves, whether the change is a fix, a new
capability or a compatibility break. `minor` and `major` still parse, so a mistaken call gets
the rule explained, but both are refused. The GitHub release page itself lists merged pull
requests (`--generate-notes`): the two records are complementary, not duplicates.

**Every publication carries a new number.** A version already published is never republished,
not even after a moved tag: the release job refuses it, and the only re-run it accepts is the
one that completes a draft, which has not been published yet.

```powershell
.venv\Scripts\python.exe tools\bump_version.py patch --dry-run
.venv\Scripts\python.exe tools\bump_version.py patch
```

The script writes the version in all five places that carry it: the package, `pyproject.toml`,
the Windows properties of the executable, and the titles of the two archive READMEs (Windows
and Linux). Hand-editing only some of them would ship mismatched version declarations.

### Continuous integration

Three workflows live in `.github/workflows/`:

- **`tests.yml`** runs the suite on every push and pull request, on Windows and Linux, after
  checking the engine checksum.
- **`release.yml`** runs on a `v*` tag: it rebuilds the four archives on two runners (Windows and
  Ubuntu 22.04), refuses to continue when the tag and the package version disagree, attaches
  them to the release with a `SHA256SUMS` file, and attests their build provenance (Sigstore).
  Every job checks out the exact `GITHUB_SHA`, and a tag that moved is refused.
- **`codeql.yml`** runs GitHub's static analysis on every push to `main`, every pull request,
  and once a week; its `analyser` check is required before a merge.

Publishing therefore does not depend on a particular workstation. `SDB_PYTHON` and
`SDB_SORTIE` let `build.ps1` use another interpreter and write elsewhere.

### Encoding

Everything is read and written as explicit UTF-8. Two traps met for real, and how each was
handled:

- **Windows PowerShell 5.1**, the one Windows still ships, reads and writes ANSI by
  default. A `Get-Content` / `Set-Content` round trip on a UTF-8 file corrupts it
  (`é` becomes `Ã©`). A source file is never rewritten through this shell: use an editor, or
  an explicit `-Encoding UTF8`.
- **The BOM**: Notepad and `Out-File` produce one, and `json` rejects it. The configuration
  file is therefore read as `utf-8-sig`, which accepts it as well as its absence.

In the code, every `read_text` / `write_text` carries its encoding, and console output goes
through `PYTHONIOENCODING=utf-8` whenever it contains anything beyond ASCII.

**No em dash in prose.** A colon, a comma or parentheses say the same thing, survive every editor
and every mail client, and do not change width from one font to the next. Quoted interface strings
keep their exact characters.

## Publishing a version

docs/RELEASE.md holds the ordered checklist. Among its manual controls, tools/audit_sortie.py
reads the seven-day journal for repeated errors, checks that SOURCES.md still describes the code,
and lists sources that have stopped producing. It is not called by the release workflows yet: run
it by hand before publishing. A version does not leave while a check fails.

## Licence

Apache License 2.0 : see `LICENSE` and `NOTICE`.

Developed by Hormerty · © 2026
