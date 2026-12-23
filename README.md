# CyberPulse

**Personal Cyber Intelligence & Strategic Monitoring**

> **Documentation note:** Documentation is being migrated to English step by step.
> Older Swedish notes (for example in `docs/`) may remain during the transition.

CyberPulse collects cybersecurity news from RSS feeds, categorizes articles by
topic, prioritizes them against a personal profile, detects recurring themes,
and produces a personalized Markdown intelligence briefing.

The focus is on the bigger picture — systemic issues, strategic impact, policy,
geopolitics, and organizational security — rather than low-level technical
detail.

## Status

Early development. Week 1 (project setup and feed collection) is done:
CyberPulse reads the configured feeds, parses the articles, and prints a short
summary per source. The configuration is validated and one failing feed does
not stop the others. Output currently goes to the terminal only; the Markdown
briefing is still planned (see [Output and reports](#output-and-reports)).

## Requirements

- Python 3.11+ (developed with 3.14)
- Dependencies listed in `requirements.txt`

## Setup

The virtual environment is already present in `.venv/`:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Fetch all configured feeds and print a short summary per source:

```bash
python -m cypulse
```

Sources are read from `config/feeds.toml`; each `[[feeds]]` entry needs a
`name` and a `url`. A missing or invalid configuration prints an error and exits
with code `1`. If a single feed fails, the error is printed and the remaining
feeds are still processed.

### Flags and options

The CLI currently takes no flags. The following are planned (issue #8):

- `--help` — show usage, flags and examples.
- `--version` — show the installed version.

Limiting the amount of output is tracked separately (issue #11).

### Output and reports

Everything is printed to the terminal today: one block per feed with the
number of articles and the latest headline. **No report file is written yet.**
The planned Markdown report will be written to `reports/<YYYY-MM-DD_HHMM>.md`
(issue #10), with safe path handling (issue #21).

Example (content varies with the feeds):

```text
Fetching 4 feeds from feeds.toml...

The Record               5 articles
                       latest: Quest Diagnostics says data stolen in cyberattack affects more than 2.4 million people

Schneier on Security    10 articles
                       latest: Meta Spies on Muse Conversations

CyberScoop              10 articles
                       latest: Microsoft’s Nadella says cyber defense is becoming a ‘permanent tax’ on the world

Risky Business         100 articles
                       latest: Soap Box: AI assistants are being attacked via email
```

### Flow

```text
[Start]
  |
  |  python -m cypulse
  v
[Read config/feeds.toml]
  |
  v
<Valid config? (name + url for every feed)>
  |
  |-- No --> [Print error and exit with code 1]
  |
  | Yes
  v
[For each feed in order] <------------------------------+
  |                                                     |
  v                                                     |
[Fetch RSS/Atom feed over HTTP]                          |
  |                                                     |
  v                                                     |
<Fetch/parse OK?>                                        |
  |                                                     |
  |-- No --> [Print feed error, continue] --------------+
  |
  | Yes
  v
[Normalize articles: title, link, published, summary]
  |
  v
[Print summary: article count + latest headline]
  |
  +-- next feed
  |
  v
[End]
```

Planned extensions: collect and deduplicate articles (issue #14), categorize
and prioritize them (issue #13), detect recurring themes, and write a Markdown
briefing under `reports/` (issue #10).

## Development

Run the test suite and the linter:

```bash
python -m pytest
ruff check .
```

## Security checks (GitHub Actions)

Pull requests trigger the workflow `.github/workflows/security-checks.yml`
("Security checks") with three separate security checks:

1. **Dependency audit (pip-audit)** — scans `requirements.txt` for known
   vulnerabilities in third-party dependencies.
2. **SAST (Bandit)** — static security analysis of the project code in
   `cypulse/`.
3. **Secret scan (Gitleaks)** — scans the repository/history for leaked
   secrets or tokens.

Each check runs as its own job and fails (red) on findings. Run history
(passed/failed) is visible in the repository under **GitHub → Actions →
Security checks** and on each pull request's **Checks** tab.
