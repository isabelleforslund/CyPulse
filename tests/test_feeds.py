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


def test_fetch_feed_raises_on_bozo_without_entries(monkeypatch) -> None:
    # Om hämtning/parsning misslyckas och inga entries finns ska vi ge tydligt fel.
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(
            entries=[],
            bozo=True,
            bozo_exception=Exception("name or service not known"),
            status=0,
        ),
    )

    import pytest

    with pytest.raises(RuntimeError) as exc_info:
        feeds.fetch_feed("https://bad.example/feed")

    assert "could not fetch or parse feed" in str(exc_info.value)
    assert "name or service not known" in str(exc_info.value)


def test_fetch_feed_raises_on_http_error_without_entries(monkeypatch) -> None:
    # HTTP-fel utan entries ska också rapporteras som misslyckad hämtning.
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(entries=[], bozo=False, status=404),
    )

    import pytest

    with pytest.raises(RuntimeError) as exc_info:
        feeds.fetch_feed("https://example.com/missing")

    assert "HTTP 404" in str(exc_info.value)


def test_fetch_feed_returns_entries_when_bozo_but_parseable(monkeypatch) -> None:
    # Vissa feeds är lite trasiga men fortfarande läsbara; då behåller vi entries.
    parsed = SimpleNamespace(
        entries=[{"title": "Still works", "link": "", "published": "", "summary": ""}],
        bozo=True,
        bozo_exception=Exception("minor xml issue"),
        status=200,
    )
    monkeypatch.setattr(feeds.feedparser, "parse", lambda *args, **kwargs: parsed)

    articles = feeds.fetch_feed("https://example.com/feed", source="Example")

    assert articles == [
        {
            "title": "Still works",
            "link": "",
            "published": "",
            "summary": "",
            "source": "Example",
        }
    ]
