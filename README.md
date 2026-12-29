# CyberPulse

**Personal Cyber Intelligence & Strategic Monitoring**

> **Documentation note:** Documentation is being migrated to English step by step.
> Older Swedish notes (for example in `docs/`) may remain during the transition.

CyberPulse collects cybersecurity news from RSS feeds, categorizes articles by
topic, prioritizes them against a personal profile, detects recurring themes,
and produces a personalized Markdown intelligence briefing.

The feed is currently focused on sources reporting on the bigger picture (systemic issues, strategic impact, policy,
geopolitics, and organizational security)rather than low-level technical
detail.

![Example terminal run of CyPulse](run.png)

## Status

The project is in early development with few options to personalize the generated briefing.

CyberPulse reads the configured feeds, validates the configuration, parses the
articles, filters by age, and prints a short summary per source. One failing
feed does not stop the others. Output currently goes to the terminal only.

> Note: network hardening for feed fetching was added in PR #56
> 
## Requirements

- Python 3.11+ (developed with 3.14)
- Dependencies listed in `requirements.txt`

## Setup
Follow these steps after cloning the repository

### 1. Check and install requirements

Python 3.11+ with venv module installed

#### Linux & macOS

Check with:

  ```bash
  python --version
  ```
  (Use `python3` if your system uses that name.)

#### Windows

Check with:
```powershell
py --version
```

### 2. Create the virtual environment

From the repository root, create a local `.venv/` directory (gitignored, not included in the repository):

#### Linux & macOS

```bash
python -m venv .venv
```
>Note for Linux-users: The `venv` module is included with standard Python installs. On some Linux distributions you may need to install it separately using the following command
>```bash
> sudo apt install python3-venv
>```

#### Windows

```powershell
python -m venv .venv
```
> Note: `venv` is included with the standard Python installer from python.org (and with the Microsoft Store version), so no separate installation is needed. If `python -m venv .venv` is not available, reinstall Python and keep the default standard-library features selected.

### 3. Activate the virtual environment and install dependencies

#### Linux & macOS

Activate `.venv/`:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

#### Windows

Activate `.venv/`:

```powershell
.venv\Scripts\activate           # Windows (Command Prompt)
.venv\Scripts\Activate.ps1       # Windows (PowerShell)
```

>If PowerShell blocks script activation, allow scripts for the current shell
session only, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

### Environment verification and exit codes

CyberPulse checks what it needs at runtime ("when needed"):

- **Python version:** startup checks for Python 3.11+ (required by `tomllib` and
  `datetime.UTC`). Older versions print `error: CyPulse requires Python 3.11+
  (tomllib)` to stderr and exit with code `1`, instead of a traceback.
- **Dependencies:** `requirements.txt` pins the versions to install in `.venv`.
  There is no OS-specific code, so no separate OS check is needed; setup works
  the same on Linux, macOS and Windows.
- **Paths and input:** the config path is derived from `__file__`, so the script
  works from any working directory. Missing/invalid TOML, missing `[[feeds]]`
  or `name`/`url`, and non-http(s) feed URLs produce a clear `ConfigError`
  message on stderr and exit code `1`.

Exit codes: `0` = success (a single failing feed is reported and the remaining
feeds still run), `1` = configuration/environment error, `2` = invalid CLI
arguments. `--help` and `--version` exit with `0`.

## Usage

Fetch all configured feeds and print a short summary per source:

```bash
python -m cypulse
```

> Note: Running CyberPulse work the same for Linux, macOS, and Windows
> 
Sources are read from `config/feeds.toml`; each `[[feeds]]` entry needs a
`name` and a `url` using `http://` or `https://` with a host. A missing or
invalid configuration (including unsupported URL schemes such as `file://`)
prints an error to stderr and exits with code `1`. If a single feed fails, the
error is printed and the remaining feeds are still processed.

Feeds are fetched with a 10-second timeout, TLS certificate verification and a
limit of 5 redirects. Timeouts and network errors are reported per feed without crashing the run.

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
Negative values for `--limit` or `--max-age-days`, and unknown flags, give a clear error message with exit code `2`.

### Output and reports

Everything is printed to the terminal today: one block per feed with the article count, age breakdown (when the age filter is active), and for each shown
article the source, title, URL, publication date and a cleaned summary. Hidden
articles are counted. **No report file is written yet.** 

Example (content varies with the feeds):

```text
Fetching 6 feeds from feeds.toml...

The Record               5 articles: 5 within 7 days, 0 older hidden (showing 1 of 5)
                       - [The Record] Example headline
                         URL: https://example.com/article
                         Published: Thu, 24 Dec 2026 15:00:00 GMT
                         Summary: Short cleaned summary text.

                       ... 4 more not shown (use --limit to change)
```
### Flow

```text
[Start]
  |
  |  python -m cypulse [--limit N] [--max-age-days D]
  v
[Parse CLI flags] (--help/--version exit 0; invalid/negative -> exit 2)
  |
  v
[Read and validate config/feeds.toml] (name + http(s) URL required)
  |
  |-- Invalid --> [Print error to stderr and exit with code 1]
  |
  | Valid
  v
[For each feed in order] <------------------------------------------+
  |                                                                 |
  v                                                                 |
[Fetch RSS/Atom over HTTP/HTTPS] (User-Agent; URL validated again)  |
  |  (10s timeout, TLS context, max 5 redirects, reject non-http(s)   |
  |   redirect targets; #20 / PR #56)                                 |
  v                                                                 |
<Fetch/parse OK?>                                                    |
  |                                                                 |
  |-- No --> [Print feed error, continue] --------------------------+
  |
  | Yes
  v
[Normalize: title, link, published, summary, source, published_dt]
  |
  v
[Filter by age (--max-age-days), then apply --limit]
  |
  v
[Print summary and article fields (hidden articles counted)]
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
3. **Secret scan (Gitleaks)** — scans the repository/history for leaked secrets or tokens.

Each check runs as its own job and fails (red) on findings. Run history
(passed/failed) is visible in the repository under **GitHub → Actions →
Security checks** and on each pull request's **Checks** tab. The workflow can
also be started manually (`workflow_dispatch`).

## Agent skills

Two reusable agent skills live in `skills/` and are invoked manually in the  terminal (user-invoked, so they are only loaded on demand):

| Skill | Invoke | What it does |
|---|---|---|
| `skills/pr-verification/SKILL.md` | `@pr-verification` | Runs pytest, ruff and a manual `python -m cypulse`; checks the issue's acceptance criteria, `AGENTS.md`, `Closes #...`, `--help`/README sync and AI attribution. |
| `skills/security-review/SKILL.md` | `@security-review` | Reviews the diff against the guardrails in `AGENTS.md`, checks validation of config/feed data and error messages, and verifies the three GitHub Actions security checks. |

Every PR uses `.github/pull_request_template.md`, which has fixed sections for
**Skills tillämpade** and **Verifiering**. When a skill is applied, record its
name and the exact commands/results (for example:
`pr-verification: pytest 31 passed, ruff clean, manual run OK`; `security-review: no shell=True/eval/exec, http(s) validation, CI 3/3 green`).

Isabelle reviews and decides every merge (human-in-the-loop).
