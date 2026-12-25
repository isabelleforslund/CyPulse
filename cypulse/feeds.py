"""Fetch and parse RSS/Atom feeds."""

import feedparser

# feedparser fetches and parses RSS/Atom feeds.

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
# Use a custom user agent in the HTTP header;
# some servers do not respond well to the default value.

def fetch_feed(url: str, source: str = "") -> list[dict]:
# Creates a function that takes a URL, downloads a feed,
# and returns its entries as a list of dicts.

    parsed = feedparser.parse(url, request_headers={"User-Agent": USER_AGENT})
    # feedparser.parse is called with the feed URL
    # and our custom user agent.
    # The result is stored in 'parsed'; parsed.entries is used below.

    status = getattr(parsed, "status", None)
    # HTTP status if feedparser got a response (may be absent on network errors).
    if not parsed.entries:
        if getattr(parsed, "bozo", False):
            reason = getattr(parsed, "bozo_exception", "unknown parse error")
            raise RuntimeError(f"could not fetch or parse feed ({reason})")
        # bozo + no entries = fetch/parse failed -> raise a clear error.
        if isinstance(status, int) and status >= 400:
            raise RuntimeError(f"could not fetch or parse feed (HTTP {status})")
        # HTTP errors without entries are also treated as failed fetches.
    # A valid feed that genuinely has 0 articles returns an empty list.

    # Iterate over each entry in parsed.entries and add
    # its information to a dict.
    # If we change parser, only this block needs to change.
    # entry.get handles empty fields better than direct access.
    articles = []
    # Create an empty list to collect the parsed articles
    for entry in parsed.entries:
    # Step through parsed.entries one entry at a time
        articles.append(
            {
                "title": entry.get("title", "Untitled"),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": entry.get("summary", ""),
                "source": source,
            }
        )
        # Create a dict for each entry and append it to articles.
        # Fields are filled with entry.get, using a fallback default value.

    return articles
    # Return the list of articles
