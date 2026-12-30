""" Tests for fetch_feed using fake entries
"""
import http.client
import ssl
import urllib.error
import urllib.request
from datetime import UTC, datetime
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

    def fake_parse(url, request_headers=None, handlers=None):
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
            "published_dt": None,
        },
        {
            "title": "Untitled",
            "link": "",
            "published": "",
            "summary": "",
            "source": "Example",
            "published_dt": None,
        },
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


def test_fetch_feed_with_no_entries_and_none_status(monkeypatch) -> None:
    # A missing/None HTTP status must not be treated as an HTTP error.
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(entries=[], bozo=False, status=None),
    )

    assert feeds.fetch_feed("https://example.com/feed") == []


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
            "published_dt": None,
        }
    ]


def test_fetch_feed_adds_published_dt_and_keeps_existing_fields(monkeypatch) -> None:
    # published_parsed wins over updated_parsed, and all original fields stay intact.
    published = datetime(2026, 12, 20, 12, 0, tzinfo=UTC).timetuple()
    updated = datetime(2026, 12, 21, 12, 0, tzinfo=UTC).timetuple()
    parsed = SimpleNamespace(
        entries=[
            {
                "title": "Published wins",
                "link": "https://example.com/1",
                "published": "Sun, 20 Dec 2026 12:00:00 GMT",
                "summary": "A summary",
                "published_parsed": published,
                "updated_parsed": updated,
            },
            {
                "title": "Updated fallback",
                "link": "https://example.com/2",
                "published": "",
                "summary": "",
                "published_parsed": None,
                "updated_parsed": updated,
            },
            {"title": "No date", "link": "", "published": "", "summary": ""},
        ]
    )
    monkeypatch.setattr(feeds.feedparser, "parse", lambda *args, **kwargs: parsed)

    articles = feeds.fetch_feed("https://example.com/feed", source="Example")

    assert articles[0]["published_dt"] == datetime(2026, 12, 20, 12, 0, tzinfo=UTC)
    assert articles[0]["published"] == "Sun, 20 Dec 2026 12:00:00 GMT"
    assert articles[0]["title"] == "Published wins"
    assert articles[1]["published_dt"] == datetime(2026, 12, 21, 12, 0, tzinfo=UTC)
    assert articles[2]["published_dt"] is None


def test_fetch_feed_rejects_invalid_url_scheme(monkeypatch) -> None:
    # fetch_feed validates the scheme itself before calling feedparser.
    def fail_parse(*args, **kwargs):
        raise AssertionError("feedparser.parse must not be called for invalid URLs")

    monkeypatch.setattr(feeds.feedparser, "parse", fail_parse)

    with pytest.raises(ValueError, match="http:// or https://"):
        feeds.fetch_feed("file:///etc/passwd")


def test_fetch_feed_passes_safe_handlers(monkeypatch) -> None:
    # fetch_feed configures timeout/TLS/redirect handlers on every parse call.
    captured = {}

    def fake_parse(url, request_headers=None, handlers=None):
        captured["headers"] = request_headers
        captured["handlers"] = handlers
        return SimpleNamespace(entries=[])

    monkeypatch.setattr(feeds.feedparser, "parse", fake_parse)

    assert feeds.fetch_feed("https://example.com/feed") == []

    assert captured["headers"]["User-Agent"] == feeds.USER_AGENT
    assert [type(handler) for handler in captured["handlers"]] == [
        feeds._TimeoutHTTPHandler,
        feeds._TimeoutHTTPSHandler,
        feeds._LimitedRedirectHandler,
    ]
    assert feeds.REQUEST_TIMEOUT > 0


def test_timeout_handlers_set_timeout_and_tls_verification(monkeypatch) -> None:
    # HTTPS uses a default SSLContext (certificate + hostname verification).
    captured = {}

    def fake_do_open(handler, connection_class, req, **kwargs):
        captured["timeout"] = req.timeout
        captured["connection_class"] = connection_class
        captured.update(kwargs)
        return "fake response"

    monkeypatch.setattr(feeds.urllib.request.AbstractHTTPHandler, "do_open", fake_do_open)

    http_req = urllib.request.Request("http://example.com/feed")
    assert feeds._TimeoutHTTPHandler().http_open(http_req) == "fake response"
    assert captured["timeout"] == feeds.REQUEST_TIMEOUT
    assert captured["connection_class"] is http.client.HTTPConnection

    https_req = urllib.request.Request("https://example.com/feed")
    assert feeds._TimeoutHTTPSHandler().https_open(https_req) == "fake response"
    assert captured["timeout"] == feeds.REQUEST_TIMEOUT
    assert captured["connection_class"] is http.client.HTTPSConnection
    context = captured["context"]
    assert isinstance(context, ssl.SSLContext)
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname is True


def test_limited_redirect_handler_caps_and_rejects_bad_scheme() -> None:
    # Redirects are capped at MAX_REDIRECTS and cannot escape http(s).
    handler = feeds._LimitedRedirectHandler()
    req = urllib.request.Request("https://example.com/feed")

    assert handler.max_redirections == feeds.MAX_REDIRECTS
    with pytest.raises(urllib.error.HTTPError):
        handler.redirect_request(req, None, 302, "Found", {}, "file:///etc/passwd")

    redirected = handler.redirect_request(req, None, 302, "Found", {}, "https://example.com/next")
    assert redirected.full_url == "https://example.com/next"


def test_fetch_feed_reports_timeout_clearly(monkeypatch) -> None:
    # A timeout becomes a clear feed error instead of a crash.
    monkeypatch.setattr(
        feeds.feedparser,
        "parse",
        lambda *args, **kwargs: SimpleNamespace(
            entries=[],
            bozo=True,
            bozo_exception=TimeoutError("timed out"),
            status=0,
        ),
    )

    with pytest.raises(RuntimeError) as exc_info:
        feeds.fetch_feed("https://example.com/feed")

    assert "could not fetch or parse feed (timed out)" in str(exc_info.value)
