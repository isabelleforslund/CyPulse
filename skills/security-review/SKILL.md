---
name: security-review
description: Review a CyPulse change against the AGENTS.md guardrails and the three GitHub Actions security checks.
disable-model-invocation: true
---

# Security-review

Apply to changes touching config parsing, URL handling, networking,
report/file writing, or external feed data. Human-in-the-loop: Isabelle
reviews and decides the merge.

## Steps

1. Read the **Guardrails** section of `AGENTS.md` as the single source of
   truth, then inspect the diff line by line against every rule that applies
   to the changed files.
   Completion criterion: each applicable guardrail is explicitly marked
   satisfied or violated, with the file/line that proves it.
2. Check the trust boundary for feed data and config: values from feeds are
   normalized before output, invalid input gives a clear error and relevant
   exit code, and error messages do not echo raw URLs or secrets.
   Completion criterion: no untrusted value reaches execution, a file path,
   or a log line without validation/normalization.
   Note: `validate_feed_url()` keeps raw URLs out of config errors, but
   `fetch_feed()` currently prints `bozo_exception` as-is; check whether that
   exception text can contain a URL with credentials and flag it if so.
3. Check the PR's CI run in **Checks**: `Dependency audit (pip-audit)`,
   `SAST (Bandit)` and `Secret scan (Gitleaks)`.
   Completion criterion: all three jobs are green, or findings are fixed
   before the PR is merged.
4. In the PR description, under `## Skills tillämpade`, record
   `security-review` together with the guardrails checked and the CI results.
   Completion criterion: a reviewer can see what was checked and how it was
   verified without asking.

Pair with `@pr-verification` before opening the PR.
