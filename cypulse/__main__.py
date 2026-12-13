"""Command-line entry point for CyberPulse."""

import tomllib
from pathlib import Path

from cypulse.feeds import fetch_feed

# Points to the location of the config file as it is not in the same directory
CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "feeds.toml"


# Open toml in binary mode and parse the file into a python dict
# No handling of exceptions yet - TODO
def load_feeds(path: Path) -> list[dict]:
    """Read the list of feeds from a TOML file."""
    with path.open("rb") as file:
        config = tomllib.load(file)
    return config["feeds"]


# Core orchestration function
def main() -> None:
    """Fetch every configured feed and print a short summary."""
    feeds = load_feeds(CONFIG_PATH)
    print(f"Fetching {len(feeds)} feeds from {CONFIG_PATH.name}...\n")
    # Loops through each feed dict, downloads and parses the feed
    # returns a list of normalized articles title/link/published/summary
    for feed in feeds:
        articles = fetch_feed(feed["url"])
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
