from types import SimpleNamespace

from cypulse import feeds


def test_fetch_feed_normalizes_entries(monkeypatch) -> None:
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
