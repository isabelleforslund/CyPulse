"""Fetch and parse RSS/Atom feeds."""

import feedparser

# feedparser hämtar och tolkar RSS/Atom-flöden.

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

    status = getattr(parsed, "status", None)
    # HTTP-status om feedparser fick ett svar (kan saknas vid t.ex. nätverksfel).
    if not parsed.entries:
        if getattr(parsed, "bozo", False):
            reason = getattr(parsed, "bozo_exception", "unknown parse error")
            raise RuntimeError(f"could not fetch or parse feed ({reason})")
        # bozo + inga entries = hämtning/parsning misslyckades -> tydligt fel.
        if isinstance(status, int) and status >= 400:
            raise RuntimeError(f"could not fetch or parse feed (HTTP {status})")
        # HTTP-fel utan entries behandlas också som misslyckad hämtning.
    # En giltig feed som faktiskt har 0 artiklar returnerar en tom lista.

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