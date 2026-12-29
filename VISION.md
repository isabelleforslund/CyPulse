## Background, vision, origin, and ideas for the future

> This document describes the long-term direction of CyberPulse if, or when, development continues past the school project it was created for.
For the current implementation and how to run it, see [README.md](README.md).

## The problem

Today, cybersecurity news arrives as a constant stream from many sources. Keeping up
with what matters to oneself is very time-consuming.
- Read every feed? Takes hours.
- Aggressive filtering? High risk of missing important events.

It can also be hard to understand how incidents, geopolitical developments,
and new technology connect across several layers and multiple perspectives when
looking at one piece of the puzzle at a time.

## Vision - what CyberPulse aims to become, and for whom

The purpose of CyberPulse is to enable anyone to curate a personal intelligence
briefing. It shouldn't matter if you are just dipping your toes or if you've been
in the game for a long time.

The briefing should be:

- **Personal:** built from sources and interests the user trusts and cares about
- **Traceable:** every item points back to its source, title, URL, and publication time
- **Focused:** signal over noise, with recurring themes and connections brought to the front

Contributing CyberPulse should be done:
- **Safely:** configuration is validated, feed failures are contained, no secrets
  are logged, and generated files are written only to an intended directory
- **Incrementally:** each iteration is runnable and documented before the next one.

## Intended audience

Any individual with an interest in cybersecurity who wants to understand what's going on without finding and reading every feed. 

For those just starting out, CyberPulse comes with a pre-configured list of sources and topics to provide a broad perspective out of the box.
Users who already know what they want can fully configure their feeds to match their preferences.

## Minimum Viable Product

The MVP was designed and built as a project for the course Applied Script at Frans Schartau
in Stockholm, Sweden. With a short timeframe, the scope had to be kept as small as
possible, in many ways resembling a PoC more than an MVP.

Planned scope:
- Read RSS/Atom feeds from a small set of pre-defined sources
- Produce terminal output as a minimum; export to Markdown as preferred solution
- List articles with their URL, source, title, summary and publication time
- Small degree of sorting and filtering of articles to not overwhelm the user
- If time allows: a simple personal interest profile and filtering based on that, and a larger source pool

## Concepts to be explored

- Improve on the curation of feeds based on personal preferences (sources, interests, geographical areas, etc)
- Provide multi-source summaries for when the perspective differs on the same event/topic
- Provide a coherent narrative and analysis that spans various lengths of time - building on previous reports
- Suggestions on further reading to dive deeper on specific topics
- Suggestions on actions one might take to move from theory to practice or to expand one's horizons

## Loose ideas that may not fully make sense right now (or ever)

- Packaging it all in some sort of interactive app or website
- Option to get a briefing as a podcast
- Moving to a sort of "white label" version that can be modified to brief on any topic

## Non-goals

- Exhaustive coverage of every incident or feed.
- Low-level exploit and write-up detail.
- Replacing the user's own judgement; the briefing is input to it.

## How this vision guides the work

Issues and pull requests move the project forward one small step at a time. Each
step keeps the script runnable, documents new behaviour in the README, and is
verified with tests, lint and a manual run before review.
