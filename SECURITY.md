# Security policy

## Reporting a vulnerability

Please do not open a public issue for a security problem. Use GitHub's private reporting
channel: **Security** tab of this repository, then **Report a vulnerability**. It opens a
private advisory visible only to the maintainer.

Include what you can: affected version (shown in the About window), steps to reproduce, and
the impact you expect. You will get an answer before any public disclosure.

## Supported versions

Only the latest published patch is supported. Fixes go to the next patch number; a published
version is never rebuilt or republished.

## What the program does with your data

The application reads public feeds and sends an e-mail. Optional alerts can also be posted to
Slack, Discord or Telegram. Its version-exposure check sends the recorded vendor, product and
version to NVD and the product name to endoflife.date; its update check asks GitHub for the
latest release. It has no account, no server and no telemetry. Settings stay in the data folder
(`%APPDATA%\SecDailyBrief`, `~/.local/share/SecDailyBrief`, or the folder named by
`SECDailyBrief_DATA`). Secrets are
protected with DPAPI on Windows. On Linux, when the session has a desktop keyring (Secret
Service), the secret is placed there and the file holds only a marker; without a keyring, the
file holds base64 of the clear text, protected only by your account's permissions (0600).
`--doctor` says which case you have. The cross-repository threat model is in
[docs/THREAT-MODEL.md](docs/THREAT-MODEL.md); `docs/PROTECTION.md` records the GitHub protection
measurements and their limits.

In portable mode the data folder travels with the executable, but DPAPI and the keyring stay
bound to the account: the password, webhooks and API keys may have to be entered again on the
machine that opens the stick. The Linux base64 fallback is not bound to an account: it travels
with the folder and is readable by anyone who can read the medium.

## Guardrails for agent-driven changes

`scripts/hooks/pre-commit` runs gitleaks when available and
`python tools/garde_fous.py chemins --action commit --staged` before each local commit; enable it
with `git config core.hooksPath scripts/hooks`. CI applies the same policy to the complete diff
of pull requests and pushes to `main`. The denylist blocks secrets and runtime state, and a
change above the measured file ceiling blocks until reduced. Sensitive code and infrastructure
paths only print `REVUE HUMAINE RECOMMANDEE`. The automatic-merge allowlist is empty on purpose.
An explicitly requested sensitive change may use `git commit --no-verify`; CI still checks its
diff. Untrusted text copied into a state document must first pass through
`python tools/garde_fous.py texte --fichier ...`, which removes invisible and directional
controls and variation selectors, bounds the length and renders the value in an inert, labelled
code span. `python tools/garde_fous.py drill` and its tests prove refusal and the benign case.
The hook and CI do not replace tests, review or the release gate.
