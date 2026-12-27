---
name: pr-verification
description: Verify a CyPulse change against tests, lint, manual run and PR requirements before opening a PR.
disable-model-invocation: true
---

# PR-verification

Run before opening or updating any CyPulse PR. Human-in-the-loop: Isabelle
reviews and decides the merge.

## Steps

1. Run the full local check set from the repository root:
   `.venv/bin/python -m pytest -q`, `.venv/bin/ruff check .`,
   `.venv/bin/python -m cypulse`.
   Completion criterion: all tests pass, ruff reports no findings, and the
   manual run prints feed summaries without an unhandled traceback.
2. Check the change against the issue's acceptance criteria and `AGENTS.md`
   (code standard, guardrails, commit/PR rules). List each criterion as met
   or not met; stop and report any gap instead of opening the PR.
3. Check PR hygiene: `Closes #<nummer>`, small diff scoped to one issue,
   version and new flags in both `--help` and `README.md`, and the
   AI-attribution line described in `AGENTS.md`.
   Completion criterion: every applicable item passes, or the gap is reported
   to Isabelle.
4. Fill in `.github/pull_request_template.md` with: purpose, what changed,
   `## Skills tillämpade`, `## Verifiering` (exact commands and results) and
   `## AI-användning`. Record `pr-verification` as applied with the results
   from step 1.
   Completion criterion: the PR description states the commands run, their
   outcomes, and which skills were applied.

Use `@security-review` as well when the change touches config, networking,
file writing, or external feed data.
