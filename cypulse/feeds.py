"""Fetch and parse RSS/Atom feeds."""

import feedparser
# Hämtar verktyg som kan hämta och tolka RSS/Atom-flöden

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
# Sätter egen user agent som skickas som HTTP-header
# vissa servrar svarar inte bra på stadardvärdet

def fetch_feed(url: str, source: str = "") -> list[dict]:
# Skapar funktion som tar in en url, laddar ner en feed
# returnerar dess poster till en dict

    parsed = feedparser.parse(url, request_headers={"User-Agent": USER_AGENT})
    # feedparser.parse anropas med url tll feeden
    # skickar med vår egna user agent
    # resultatet sparas i objektet parsed varav parsed.entries används nedan

    # Går igenom varje artikel i parsed.entries och lägger till
    # information i en dict
    # Om byta parser ändras det bara här
    # entry.get hanterar tomma fält bättre än entry
    articles = []
    # Skapar en tom lista där parsade artiklar samlas
    for entry in parsed.entries:
    # Stegar igenom parsed.entries en post i taget
        articles.append(
            {
                "title": entry.get("title", "Untitled"),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": entry.get("summary", ""),
                "source": source,
            }
        )
        # För varje entry skapas en dict och lägger till den i articles
        # Fälten fylls mha entry.get med ett standardvärde att falla tillbaka till

    return articles
    # Returnerar listan av artiklar