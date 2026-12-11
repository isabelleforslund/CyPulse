"""Command-line entry point for CyberPulse."""

import tomllib
from pathlib import Path

from cypulse.feeds import fetch_feed

#Denna

# Resolve the config path from this file's location, not the current directory.
CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "feeds.toml"


def load_feeds(path: Path) -> list[dict]:
    """Read the list of feeds from a TOML file."""
    with path.open("rb") as file:
        config = tomllib.load(file)
    return config["feeds"]


def main() -> None:
    """Fetch every configured feed and print a short summary."""
    feeds = load_feeds(CONFIG_PATH)
    print(f"Fetching {len(feeds)} feeds from {CONFIG_PATH.name}...\n")

    for feed in feeds:
        articles = fetch_feed(feed["url"])
        print(f"{feed['name']:<22} {len(articles):>3} articles")

        if articles:
            print(f"{'':22} latest: {articles[0]['title']}")
        else:
            print(f"{'':22} warning: no articles found")

        print()


if __name__ == "__main__":
    main()
