"""Command-line entry point for CyberPulse."""

import sys


# Check the Python version before importing 3.11+ stdlib features (tomllib, UTC).
def check_python_version(version: tuple[int, ...] | None = None) -> None:
    # Fail early with a clear message instead of a ModuleNotFoundError traceback.
    current = version if version is not None else sys.version_info
    if current < (3, 11):
        print("error: CyPulse requires Python 3.11+ (tomllib)", file=sys.stderr)
        raise SystemExit(1)


check_python_version()

import argparse
import textwrap
import tomllib
from datetime import UTC, datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path

from cypulse import __version__
from cypulse.feeds import fetch_feed, validate_feed_url

# sys: functions related to the Python runtime (stderr/stdout used here).
# tomllib: reads TOML files such as config/feeds.toml.
# pathlib.Path: helps with file paths.
# argparse: parses command-line flags such as --limit.
# datetime/timedelta/UTC: age filtering in UTC.
# textwrap: wraps long summaries with a hanging indent.
# html.parser: strips HTML tags and decodes HTML entities.

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "feeds.toml"
# Path from this directory to the config file

DEFAULT_LIMIT = 5
# Default number of articles shown per feed when --limit is not provided

DEFAULT_MAX_AGE_DAYS = 7
# Default age window in days (0 disables the age filter)

FEED_INDENT = " " * 22
# Indentation for per-feed warnings and article lines.
DETAIL_INDENT = " " * 24
# Indentation for URL and Published lines.
SUMMARY_LABEL = f"{DETAIL_INDENT} Summary: "
# Prefix of the summary line; continuation lines align under the text.
SUMMARY_WIDTH = 80
# Maximum terminal width for a wrapped summary line.


class _HTMLTextExtractor(HTMLParser):
    # Collect only text nodes; HTMLParser converts entities by default.
    BLOCK_TAGS = frozenset(
        {"br", "p", "div", "li", "tr", "td", "th", "blockquote", "section", "article"}
        | {f"h{level}" for level in range(1, 7)}
    )
    # Block/break tags separate words; inline tags should not split a word.

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.BLOCK_TAGS:
            self.parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.BLOCK_TAGS:
            self.parts.append(" ")

    def handle_data(self, data: str) -> None:
        self.parts.append(data)


def normalize_summary(html_text: str) -> str:
    # Strip HTML tags, decode entities and collapse all whitespace to single spaces.
    extractor = _HTMLTextExtractor()
    extractor.feed(html_text)
    extractor.close()
    return " ".join("".join(extractor.parts).split())


def format_summary(html_text: str) -> str:
    # Wrap a normalized summary with a hanging indent aligned under "Summary: ".
    text = normalize_summary(html_text) or "(no summary)"
    return "\n".join(
        textwrap.wrap(
            text,
            width=SUMMARY_WIDTH,
            subsequent_indent=" " * len(SUMMARY_LABEL),
        )
    )


class ConfigError(Exception):
    """Raised when the feed configuration is missing or invalid."""


def load_feeds(path: Path) -> list[dict]:
# Function to read the list of feeds from a TOML file
# Returns a list of dicts

    try:
        with path.open("rb") as file:
            config = tomllib.load(file)
    # Tries to read the config file feeds.toml
    # Transforms content to python objects
    # Objects are put in a dict called config
    except FileNotFoundError:
        raise ConfigError(f"config file not found: {path}") from None
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"invalid TOML in {path}: {error}") from error
    # Throws error if feeds.toml is missing or has invalid format

    feeds = config.get("feeds")
    # creates list of feed blocks
    if not feeds:
        raise ConfigError(f"no [[feeds]] entries in {path}")
    # Throws error if feed-key is missing

    for feed in feeds:
    # Walks through each feed block
        if "name" not in feed or "url" not in feed:
            raise ConfigError(f"feed is missing 'name' or 'url': {feed}")
        # throws an error if a name or url key is missing
        # lets user know which block it happens in
        try:
            validate_feed_url(feed["url"])
        except ValueError as error:
            raise ConfigError(f"invalid URL for feed '{feed['name']}': {error}") from None
        # Only http(s) URLs are accepted; the raw URL is kept out of the message.
    return feeds
    # Returns list if able to process all feeds without errors

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    # Reads command-line arguments (argv). None means "use real sys.argv".
    parser = argparse.ArgumentParser(
        prog="cypulse",
        description="Fetch configured RSS/Atom feeds and print a short summary.",
        epilog=(
            "examples:\n"
            "  python -m cypulse\n"
            "  python -m cypulse --limit 3\n"
            "  python -m cypulse --max-age-days 0 --limit 10\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"cypulse {__version__}",
        help="show version and exit",
    )
    # --version is handled by argparse and exits with code 0.
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        metavar="N",
        help=f"max number of articles to show per feed (default: {DEFAULT_LIMIT})",
    )
    # --limit N controls how many articles are printed per feed.
    # The default keeps terminal output readable for demos.
    parser.add_argument(
        "--max-age-days",
        type=int,
        default=DEFAULT_MAX_AGE_DAYS,
        metavar="D",
        help=(
            f"only show articles from the last D days "
            f"(default: {DEFAULT_MAX_AGE_DAYS}, 0 disables the age filter)"
        ),
    )
    # --max-age-days D filters on publication time before --limit is applied.
    args = parser.parse_args(argv)
    if args.limit < 0:
        parser.error("--limit must be 0 or greater")
    # Negative limits do not make sense, so we stop with a clear CLI error.
    if args.max_age_days < 0:
        parser.error("--max-age-days must be 0 or greater")
    # Negative age windows are meaningless, so we stop with a clear CLI error.
    return args


def filter_by_age(
    articles: list[dict],
    max_age_days: int,
    now: datetime | None = None,
) -> tuple[list[dict], int, int, int]:
    # Age filter first: keep articles within the rolling UTC window or with
    # an unknown date. Returns (passing, within, unknown, older_hidden).
    if max_age_days == 0:
        return articles, 0, 0, 0
    # 0 means the age filter is disabled; every article passes.

    if now is None:
        now = datetime.now(UTC)
    # "now" is injectable so tests can use a fixed UTC time.
    cutoff = now - timedelta(days=max_age_days)
    # Rolling window: now - N days, compared in UTC.

    passing: list[dict] = []
    within = 0
    unknown = 0
    for article in articles:
        published_dt = article.get("published_dt")
        if published_dt is None:
            unknown += 1
            passing.append(article)
            # Unknown date: shown, but counted separately (not "within N days").
            continue
        if published_dt.tzinfo is None:
            published_dt = published_dt.replace(tzinfo=UTC)
        # Treat naive datetimes as UTC for a safe comparison.
        if published_dt >= cutoff:
            within += 1
            passing.append(article)
    older_hidden = len(articles) - len(passing)
    return passing, within, unknown, older_hidden


def main(argv: list[str] | None = None, now: datetime | None = None) -> None:
    """Fetch every configured feed and print a short summary."""
    # Core orchestration function
    args = parse_args(argv)
    # Parse CLI flags before doing any network work.

    try:
        feeds = load_feeds(CONFIG_PATH)
    # tries to set variable 'feeds' as output from load_feeds above
    # uses the pre-defined config path as input

    except ConfigError as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1) from None
    # if ConfigError throws an exception
    # message prints to a file and exits the program
    # exit code 1 - something went wrong

    print(f"Fetching {len(feeds)} feeds from {CONFIG_PATH.name}...\n")
    # prints a message to terminal about what is being worked on
    for feed in feeds:
    # Loops through each feed block
        try:
            articles = fetch_feed(feed["url"], source=feed["name"])
        # Tries to fetch and interpret feed block
        except Exception as error:  # noqa: BLE001 - keep going on any feed error
            print(f"{feed['name']:<22} error: {error}")
            print()
            continue
        # Throws an exception if something goes wrong
        # moves to next block

        passing, within, unknown, older_hidden = filter_by_age(
            articles, args.max_age_days, now=now
        )
        # Filter by age first, then apply --limit to what passed.
        shown = passing[: args.limit]
        # Slice the list so we only print the first N passing articles.
        hidden = len(passing) - len(shown)
        # Number of passing articles that exist but are not shown.

        if args.max_age_days == 0:
            header = f"{feed['name']:<22} {len(articles):>3} articles (showing {len(shown)} of {len(articles)})"
        else:
            details = f"{within} within {args.max_age_days} days"
            if unknown:
                details += f", {unknown} unknown date"
            details += f", {older_hidden} older hidden"
            header = (
                f"{feed['name']:<22} {len(articles):>3} articles: {details} "
                f"(showing {len(shown)} of {len(passing)})"
            )
        print(header)
        # Prints feed name, total count, age breakdown when active, and shown vs total.
        if not articles:
            print(f"{FEED_INDENT} warning: no articles found")
            print()
            continue
        # If articles[] is empty a warning is printed
        # then moves on to the next block

        for article in shown:
            link = article["link"] or "(no url)"
            # Fallback when the feed entry has no URL.

            published = article["published"] or "(no published date)"
            # Same pattern for the published date

            print(f"{FEED_INDENT} - [{article['source']}] {article['title']}")
            print(f"{DETAIL_INDENT} URL: {link}")
            print(f"{DETAIL_INDENT} Published: {published}")
            print(f"{SUMMARY_LABEL}{format_summary(article['summary'])}")
            # Prints the article; HTML is stripped and long summaries are wrapped
            # with a hanging indent. Add a blank line between articles.
            print()

        if hidden:
            print(f"{FEED_INDENT} ... {hidden} more not shown (use --limit to change)")
            print()
        # Tell the user how many articles were hidden so output is transparent.


if __name__ == "__main__":
    main()

# when starting cypulse as a program __name__ == __main__.py and main() runs
# if someone imports the file main() does not run automatically
