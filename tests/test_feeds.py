""" Tests for fetch_feed using fake entries
"""
from types import SimpleNamespace

import pytest

from cypulse import feeds

# SimpleNamespace is used to create a fake result similar to what
# feedparser.parse normally returns.
# We import the whole feeds module so we can replace feeds.feedparser.parse in the test.

def test_fetch_feed_normalizes_entries(monkeypatch) -> None:
 # Check that fetch_feed normalizes entries
 # monkeypatch allows a temporary replacement
 # in this case feedparser.parse, which is restored automatically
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
    # Create a fake response as a list of two "articles":
    # one with all fields filled in and one empty.
    # Missing fields should be set to default values.

    def fake_parse(url, request_headers=None):
    # Custom function that replaces feedparser.parse

        assert url == "https://example.com/feed"
        # Check that the correct URL was passed on

        assert "User-Agent" in request_headers
        # Check that the User-Agent header is included

        return parsed
        # Return our fake response

    monkeypatch.setattr(feeds.feedparser, "parse", fake_parse)
    # Replace feedparser.parse with our own function

    assert feeds.fetch_feed("https://example.com/feed", source="Example") == [
    # Call fetch_feed, which calls fake_parse
        {
            "title": "A title",
            "link": "https://example.com/article",
            "published": "Mon, 01 Jan 2026",
            "summary": "A summary",
            "source": "Example",
        },
        {"title": "Untitled", "link": "", "published": "", "summary": "", "source": "Example"},
    ]
        # The first entry keeps its values; the second was empty -> defaults.
        # source is set to the feed name so we know where the article came from.

def test_fetch_feed_with_no_entries(monkeypatch) -> None:
#  Like the previous test, but using a lambda instead of fake_parse
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(entries=[]),
        # a function that accepts any arguments
        # and returns an empty "entries" list
    )

    assert feeds.fetch_feed("https://example.com/feed") == []
    # if the feed has no articles, an empty list is returned so main can
    # report that no articles were found


def test_fetch_feed_raises_on_bozo_without_entries(monkeypatch) -> None:
    # If fetching/parsing fails and no entries are returned, raise a clear error.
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

    with pytest.raises(RuntimeError) as exc_info:
        feeds.fetch_feed("https://bad.example/feed")

    assert "could not fetch or parse feed" in str(exc_info.value)
    assert "name or service not known" in str(exc_info.value)


def test_fetch_feed_raises_on_http_error_without_entries(monkeypatch) -> None:
    # HTTP errors without entries should also be reported as failed fetches.
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(entries=[], bozo=False, status=404),
    )

    with pytest.raises(RuntimeError) as exc_info:
        feeds.fetch_feed("https://example.com/missing")

    assert "HTTP 404" in str(exc_info.value)


def test_fetch_feed_returns_entries_when_bozo_but_parseable(monkeypatch) -> None:
    # Some feeds are slightly broken but still readable; keep their entries.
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
