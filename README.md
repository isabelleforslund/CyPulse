# CyberPulse

**Personal Cyber Intelligence & Strategic Monitoring**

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
not stop the others.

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

Fetch all configured feeds and print a summary per source:

```bash
python -m cypulse
```

## Development

Run the test suite and the linter:

```bash
python -m pytest
ruff check .
```
