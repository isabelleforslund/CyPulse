# Denna fil testar fetch_feed i feeds.py
# Testerna görs utan tillgång till nätverk
# -> låtsas att feedparser.parse returnerar ett svar

from types import SimpleNamespace
# Används för att skapa ett fejk-resultat
# liknar det feedparser.parse normalt reurnerar
from cypulse import feeds
# Importerar modulen feeds

def test_fetch_feed_normalizes_entries(monkeypatch) -> None:
 # Kolla att fetch_feed normaliserar poster
 # monkeypatch tillåter tilfälligt utbyte av något
 # i detta fall feedparser.parse, vilket återställs automatiskt
    parsed = SimpleNamespace(
        entries=[
            {
                "title": "A title",
                "link": "https://example.com/article",
                "published": "Mon, 01 Jan 2026",
                "summary": "A summary",
            },
            {},  # missing fields should fall back to defaults
        ]
    )

    def fake_parse(url, request_headers=None):
        assert url == "https://example.com/feed"
        assert "User-Agent" in request_headers
        return parsed

    monkeypatch.setattr(feeds.feedparser, "parse", fake_parse)

    assert feeds.fetch_feed("https://example.com/feed") == [
        {
            "title": "A title",
            "link": "https://example.com/article",
            "published": "Mon, 01 Jan 2026",
            "summary": "A summary",
        },
        {"title": "Untitled", "link": "", "published": "", "summary": ""},
    ]


def test_fetch_feed_with_no_entries(monkeypatch) -> None:
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(entries=[]),
    )

    assert feeds.fetch_feed("https://example.com/feed") == []
