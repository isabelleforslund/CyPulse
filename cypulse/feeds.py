"""Fetch and parse RSS/Atom feeds."""

import http.client
import ssl
import urllib.error
import urllib.request
from datetime import UTC, datetime
from urllib.parse import urlsplit

import feedparser

# feedparser fetches and parses RSS/Atom feeds.
# datetime/timezone turn feedparser's UTC struct_time into a real datetime.
# urllib.parse.urlsplit checks the URL scheme and host without fetching.
# http.client/ssl/urllib.request configure timeouts, TLS and redirects.

ALLOWED_SCHEMES = frozenset({"http", "https"})
# Only web schemes are allowed for feed URLs (no file://, ftp://, etc.).

REQUEST_TIMEOUT = 10
# Seconds before a connection or read is aborted (no hanging runs).
MAX_REDIRECTS = 5
# Cap on redirects per feed fetch (urllib's default is 10).


def validate_feed_url(url: str) -> None:
    # Reject anything that is not a valid http(s) URL with a host.
    # The URL itself is not included in the error to avoid leaking credentials.
    try:
        parts = urlsplit(url)
    except (TypeError, ValueError):
        raise ValueError("invalid feed URL") from None
    if parts.scheme.lower() not in ALLOWED_SCHEMES or not parts.netloc:
        raise ValueError("feed URL must use http:// or https:// with a host")


class _TimeoutHTTPHandler(urllib.request.HTTPHandler):
    # Applies REQUEST_TIMEOUT to plain HTTP requests before opening them.
    def http_open(self, req):
        req.timeout = REQUEST_TIMEOUT
        return self.do_open(http.client.HTTPConnection, req)


class _TimeoutHTTPSHandler(urllib.request.HTTPSHandler):
    # Applies REQUEST_TIMEOUT and enforces TLS verification with hostname check.
    def https_open(self, req):
        req.timeout = REQUEST_TIMEOUT
        context = ssl.create_default_context()
        return self.do_open(http.client.HTTPSConnection, req, context=context)


class _LimitedRedirectHandler(urllib.request.HTTPRedirectHandler):
    # Lower urllib's redirect cap and refuse redirects outside http(s).
    max_redirections = MAX_REDIRECTS

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            validate_feed_url(newurl)
        except ValueError:
            raise urllib.error.HTTPError(
                req.full_url, code, "redirect to unsupported URL scheme", headers, fp
            ) from None
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def safe_handlers() -> list:
    # Handler list passed to feedparser.parse (feedparser builds an opener from these).
    return [_TimeoutHTTPHandler(), _TimeoutHTTPSHandler(), _LimitedRedirectHandler()]


def parse_published_dt(entry: dict) -> datetime | None:
    # Convert an entry's published/updated date to a UTC datetime, or None.
    # feedparser's *_parsed fields are time.struct_time values in UTC.
    for key in ("published_parsed", "updated_parsed"):
        parsed_date = entry.get(key)
        if parsed_date and len(parsed_date) >= 6:
            try:
                return datetime(*parsed_date[:6], tzinfo=UTC)
            except (TypeError, ValueError):
                continue
        # Try published first, fall back to updated; skip anything unparseable.
    return None
    # None means the article has no usable date ("unknown date").

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
# Use a custom user agent in the HTTP header;
# some servers do not respond well to the default value.

def fetch_feed(url: str, source: str = "") -> list[dict]:
# Creates a function that takes a URL, downloads a feed,
# and returns its entries as a list of dicts.

    validate_feed_url(url)
    # Validate the scheme before handing the URL to feedparser.

    parsed = feedparser.parse(
        url,
        request_headers={"User-Agent": USER_AGENT},
        handlers=safe_handlers(),
    )
    # feedparser.parse is called with the feed URL, our custom user agent,
    # and handlers that enforce timeout, TLS verification and redirect limits.
    # The result is stored in 'parsed'; parsed.entries is used below.

    status = getattr(parsed, "status", None)
    # HTTP status if feedparser got a response (may be absent on network errors).
    if not parsed.entries:
        if getattr(parsed, "bozo", False):
            reason = getattr(parsed, "bozo_exception", "unknown parse error")
            raise RuntimeError(f"could not fetch or parse feed ({reason})")
        # bozo + no entries = fetch/parse failed -> raise a clear error.
        if isinstance(status, int) and status >= 400:
            raise RuntimeError(f"could not fetch or parse feed (HTTP {status})")
        # HTTP errors without entries are also treated as failed fetches.
    # A valid feed that genuinely has 0 articles returns an empty list.

    # Iterate over each entry in parsed.entries and add
    # its information to a dict.
    # If we change parser, only this block needs to change.
    # entry.get handles empty fields better than direct access.
    articles = []
    # Create an empty list to collect the parsed articles
    for entry in parsed.entries:
    # Step through parsed.entries one entry at a time
        articles.append(
            {
                "title": entry.get("title", "Untitled"),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
                "summary": entry.get("summary", ""),
                "source": source,
                "published_dt": parse_published_dt(entry),
            }
        )
        # Create a dict for each entry and append it to articles.
        # Fields are filled with entry.get, using a fallback default value.

    return articles
    # Return the list of articles
