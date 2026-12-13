"""Command-line entry point for CyberPulse."""

import sys
import tomllib
from pathlib import Path

from cypulse.feeds import fetch_feed

# Points to the location of the config file as it is not in the same directory
CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "feeds.toml"


class ConfigError(Exception):
    """Raised when the feed configuration is missing or invalid."""


# Open toml in binary mode and parse the file into a python dict.
# If something is wrong with the file we raise ConfigError with a
# message that explains what needs to be fixed.
def load_feeds(path: Path) -> list[dict]:
    """Read and validate the list of feeds from a TOML file."""
    try:
        with path.open("rb") as file:
            config = tomllib.load(file)
    except FileNotFoundError:
        raise ConfigError(f"config file not found: {path}") from None
    except tomllib.TOMLDecodeError as error:
        raise ConfigError(f"invalid TOML in {path}: {error}") from error

    feeds = config.get("feeds")
    if not feeds:
        raise ConfigError(f"no [[feeds]] entries in {path}")

    # Every feed needs a name for the summary and a URL to fetch.
    for feed in feeds:
        if "name" not in feed or "url" not in feed:
            raise ConfigError(f"feed is missing 'name' or 'url': {feed}")

    return feeds


# Core orchestration function
def main() -> None:
    """Fetch every configured feed and print a short summary."""
    try:
        feeds = load_feeds(CONFIG_PATH)
    except ConfigError as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(1) from None

    print(f"Fetching {len(feeds)} feeds from {CONFIG_PATH.name}...\n")
    # Loops through each feed dict, downloads and parses the feed
    # returns a list of normalized articles title/link/published/summary
    for feed in feeds:
        try:
            articles = fetch_feed(feed["url"])
        except Exception as error:  # noqa: BLE001 - keep going on any feed error
            # One broken feed should not stop the others.
            print(f"{feed['name']:<22} error: {error}")
            print()
            continue

        print(f"{feed['name']:<22} {len(articles):>3} articles")
        # Prints a summary line per feed, new articles as "latest"
        # If no new article a warning is printed
        if articles:
            print(f"{'':22} latest: {articles[0]['title']}")
        else:
            print(f"{'':22} warning: no articles found")

        print()


if __name__ == "__main__":
    main()
