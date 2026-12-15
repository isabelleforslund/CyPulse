""" Tests for fetch_feed using fake entries
"""
from types import SimpleNamespace

from cypulse import feeds

# SimpleNamespace används för att skapa ett fejk-resultat som liknar det
# feedparser.parse normalt returnerar.
# Vi importerar hela modulen feeds så vi kan byta ut feeds.feedparser.parse i testet.

def test_fetch_feed_normalizes_entries(monkeypatch) -> None:
 # Kolla att fetch_feed normaliserar poster
 # monkeypatch tillåter tilfälligt utbyte av något
 # i detta fall feedparser.parse som återställs automatiskt
    parsed = SimpleNamespace(
        entries=[
            {
                "title": "A title",
                "link": "https://example.com/article",
                "published": "Mon, 01 Jan 2026",
                "summary": "A summary",
            },
            {},
        ]
    )
    # Skapar ett fejk-svar i form av en lista med två "artiklar"
    # en med alla fält ifyllda och en tom
    # saknade fält ska sättas till standardvärde

    def fake_parse(url, request_headers=None):
    # Egen funktion som ersätter feedparser.parse

        assert url == "https://example.com/feed"
        # Kollar att rätt URL skickades vidare

        assert "User-Agent" in request_headers
        # Kontrollerar att user-agent-header skickas med

        return parsed
        # Returnerar vår fejk-svar

    monkeypatch.setattr(feeds.feedparser, "parse", fake_parse)
    # Byter ut feedparser.parse mot vår egen funktion

    assert feeds.fetch_feed("https://example.com/feed", source="Example") == [
    # Anropa fetch_feed som anropar fake_parse
        {
            "title": "A title",
            "link": "https://example.com/article",
            "published": "Mon, 01 Jan 2026",
            "summary": "A summary",
            "source": "Example",
        },
        {"title": "Untitled", "link": "", "published": "", "summary": "", "source": "Example"},
    ]
        # Första posten behåller sina värden. Andra posten var tom -> standardvärden
        # source sätts till feedens namn så vi vet var artikeln kommer från

def test_fetch_feed_with_no_entries(monkeypatch) -> None:
#  Likt förra testet men stället för fake_parse används en lambda
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(entries=[]),
        # en funktion som tar vilka argument som helst
        # returnera en tom lista "entries"
    )

    assert feeds.fetch_feed("https://example.com/feed") == []
    # om feeden inte har några artiklar returneras en tom lista så att main kan
    # svara att inga artiklar kunde hittas
