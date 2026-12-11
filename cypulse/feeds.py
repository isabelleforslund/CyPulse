"""Fetch and parse RSS/Atom feeds."""

import feedparser

# Vissa sidor avvisar standard user agent
# Denna del ger ett nytt värde för att komma runt probblemet

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

# Skapar funktionen fetch_feed
# !!! Kolla mer i detalj hur det funkar


def fetch_feed(url: str) -> list[dict]:
    """Download one feed and return its entries as simple dictionaries.

    Each dictionary has the keys: title, link, published, summary.
    """
    # feedparser.parse() laddar ner url, avgör om RSS eller Atom,
    # gör om XML till dictionary-aktigt format.
    # Resulterat i parsed.feed (info om källa, länk, beskrivning)
    # och parsed.entries (artiklarna)
    parsed = feedparser.parse(url, request_headers={"User-Agent": USER_AGENT})

    # Går igenom varje artikel i parsed.entries och lägger till
    # information i en dict
    # Om byta parser ändras det bara här
    # entry.get hanterar tomma fält bättre än entry
    articles = []
    for entry in parsed.entries:
        articles.append(
            {
                "title": entry.get("title", "Untitled"),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": entry.get("summary", ""),
            }
        )

    return articles
