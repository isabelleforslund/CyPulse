""" Tests for fetch_feed using fake entries
"""
from types import SimpleNamespace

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
