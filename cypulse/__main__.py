"""Command-line entry point for CyberPulse."""

import argparse
import sys
import tomllib
from pathlib import Path

from cypulse.feeds import fetch_feed

# sys: functions related to the Python runtime (stderr/stdout used here).
# tomllib: reads TOML files such as config/feeds.toml.
# pathlib.Path: helps with file paths.
# argparse: parses command-line flags such as --limit.

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "feeds.toml"
# Path from this directory to the config file

DEFAULT_LIMIT = 5
# Default number of articles shown per feed when --limit is not provided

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
    return feeds
    # Returns list if able to process all feeds without errors

def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    # Reads command-line arguments (argv). None means "use real sys.argv".
    parser = argparse.ArgumentParser(
        prog="cypulse",
        description="Fetch configured RSS/Atom feeds and print a short summary.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        metavar="N",
        help=f"max number of articles to show per feed (default: {DEFAULT_LIMIT})",
    )
    # --limit N controls how many articles are printed per feed.
    # The default keeps terminal output readable for demos.
    args = parser.parse_args(argv)
    if args.limit < 0:
        parser.error("--limit must be 0 or greater")
    # Negative limits do not make sense, so we stop with a clear CLI error.
    return args


def main(argv: list[str] | None = None) -> None:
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

        shown = articles[: args.limit]
        # Slice the list so we only print the first N articles from the feed.
        # args.limit is the value from --limit (or the default).
        hidden = len(articles) - len(shown)
        # Number of articles that exist but are not shown.

        print(f"{feed['name']:<22} {len(articles):>3} articles (showing {len(shown)} of {len(articles)})")
        # Prints feed name, total count, and how many are shown vs total.
        if not articles:
            print(f"{'':22} warning: no articles found")
            print()
            continue
        # If articles[] is empty a warning is printed
        # then moves on to the next block

        for article in shown:
            summary = article["summary"] or "(no summary)"
            # Creates variable with a summary string
            # if there's no summary it sets to default value

            link = article["link"] or "(no url)"
            # Same as above but for URL

            published = article["published"] or "(no published date)"
            # Same pattern for the published date

            print(f"{'':22} - [{article['source']}] {article['title']}")
            print(f"{'':24} URL: {link}")
            print(f"{'':24} Published: {published}")
            print(f"{'':24} Summary: {summary}")
            # Prints the information about the article
            # Add a blank line between articles for readability
            print()

        if hidden:
            print(f"{'':22} ... {hidden} more not shown (use --limit to change)")
            print()
        # Tell the user how many articles were hidden so output is transparent.


if __name__ == "__main__":
    main()

# when starting cypulse as a program __name__ == __main__.py and main() runs
# if someone imports the file main() does not run automatically
