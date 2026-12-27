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

Follow these steps after cloning the repository.

### 1. Requirements

- Python 3.11+ installed. Check with:
  ```bash
  python --version
  ```
  (Use `python3` if your system uses that name.)
- The built-in `venv` module. It is included with standard Python installs. On
  some Linux distributions you may need to install it separately, for example:
  ```bash
  sudo apt install python3-venv
  ```

### 2. Create the virtual environment

From the repository root, create a local `.venv/` directory (gitignored, not
included in the repository):

```bash
python -m venv .venv
```

### 3. Activate the virtual environment and install dependencies

Activate `.venv/`:

```bash
source .venv/bin/activate        # macOS/Linux
.venv\Scripts\activate           # Windows (Command Prompt)
```

Then install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Fetch all configured feeds and print a short summary per source:

```bash
python -m cypulse
```

Sources are read from `config/feeds.toml`; each `[[feeds]]` entry needs a
`name` and a `url` using `http://` or `https://` with a host. A missing or
invalid configuration (including unsupported URL schemes such as `file://`)
prints an error to stderr and exits with code `1`. If a single feed fails, the
error is printed and the remaining feeds are still processed.

Feeds are fetched with a 10-second timeout, TLS certificate verification and a
limit of 5 redirects. Timeouts and network errors are reported per feed without
crashing the run.

### Flags and options

- `-h`, `--help` — show usage, flags and examples.
- `--version` — show the installed version (`cypulse 0.1.0`).
- `--limit N` — max number of articles shown per feed (default: `5`; `0` shows
  none). Hidden articles are counted in the output (issue #11).
- `--max-age-days D` — only show articles from the last D days, using a rolling
  UTC window (default: `7`; `0` disables the age filter). Articles with an
  unknown publication date are still shown and counted separately. Age filtering
  runs before `--limit` (issue #37).

```bash
python -m cypulse --help
python -m cypulse --version
python -m cypulse --limit 3
python -m cypulse --max-age-days 0 --limit 10
```

Negative values for `--limit` or `--max-age-days`, and unknown flags, give a
clear error message with exit code `2`.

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

## Agent skills

Two reusable agent skills live in `skills/` and are invoked manually in the
terminal (user-invoked, so they are only loaded on demand):

| Skill | Invoke | What it does |
|---|---|---|
| `skills/pr-verification/SKILL.md` | `@pr-verification` | Runs pytest, ruff and a manual `python -m cypulse`; checks the issue's acceptance criteria, `AGENTS.md`, `Closes #...`, `--help`/README sync and AI attribution. |
| `skills/security-review/SKILL.md` | `@security-review` | Reviews the diff against the guardrails in `AGENTS.md`, checks validation of config/feed data and error messages, and verifies the three GitHub Actions security checks. |

Every PR uses `.github/pull_request_template.md`, which has fixed sections for
**Skills tillämpade** and **Verifiering**. When a skill is applied, record its
name and the exact commands/results (for example:
`pr-verification: pytest 31 passed, ruff clean, manual run OK`;
`security-review: no shell=True/eval/exec, http(s) validation, CI 3/3 green`).
Isabelle reviews and decides every merge (human-in-the-loop).
