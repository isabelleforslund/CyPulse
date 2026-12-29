# This file tests load_feeds in __main__.py, which
# reads and validates config/feeds.toml

from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from cypulse import __version__
from cypulse.__main__ import (
    SUMMARY_LABEL,
    SUMMARY_WIDTH,
    ConfigError,
    check_python_version,
    filter_by_age,
    format_summary,
    load_feeds,
    main,
    normalize_summary,
)

# Path helps with file paths.
# pytest runs the tests and provides pytest.raises.
# We import ConfigError and load_feeds to test config loading.

def write_config(tmp_path: Path, text: str) -> Path:
# Helper function (not a test) that creates temporary files with test data
    path = tmp_path / "feeds.toml"
    # Build a temporary file path and append the filename "feeds.toml"

    path.write_text(text, encoding="utf-8")
    # Create the file and write the text, specifying UTF-8 encoding.

    return path
    # Return the path to the file

def test_load_feeds_returns_entries(tmp_path: Path) -> None:
# Verify that a valid file returns the expected result
    path = write_config(
        tmp_path,
        '[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n',
    )
    # Create a temporary TOML file with test data

    assert load_feeds(path) == [{"name": "A", "url": "https://a.example/feed"}]
    # Call load_feeds and compare with the expected result
    # if load_feeds returns an error -> the test fails


def test_missing_file_raises_config_error(tmp_path: Path) -> None:
# Verify that ConfigError is raised when the file is missing

    with pytest.raises(ConfigError, match="not found"):
    # The code in this block is expected to raise ConfigError matching "not found"
    # Any other result -> the test fails
        load_feeds(tmp_path / "missing.toml")
        # Point to a file that does not exist

def test_invalid_toml_raises_config_error(tmp_path: Path) -> None:
# Verify ConfigError for an invalid TOML file

    path = write_config(tmp_path, "this is not valid toml")
    # Create a file with the right name but invalid TOML
    with pytest.raises(ConfigError, match="invalid TOML"):
        load_feeds(path)
    # Expect loading to fail and raise ConfigError
    # with text "invalid TOML". Otherwise -> the test fails


def test_missing_feeds_key_raises_config_error(tmp_path: Path) -> None:
# Verify ConfigError for a wrong key

    path = write_config(tmp_path, 'other = "value"\n')
    # Create a valid file with "other" instead of "feeds"

    with pytest.raises(ConfigError, match=r"no \[\[feeds\]\]"):
        load_feeds(path)
    # Expect ConfigError with "no [[feeds]]"
    # Otherwise the test fails

def test_feed_without_url_raises_config_error(tmp_path: Path) -> None:
# Verify ConfigError for a missing URL
    path = write_config(tmp_path, '[[feeds]]\nname = "A"\n')
    # Create a valid file without a URL in the feeds block
    with pytest.raises(ConfigError, match="missing 'name' or 'url'"):
        load_feeds(path)
    # Expect ConfigError with "missing or "
    # Otherwise -> the test fails


def test_main_prints_article_fields(monkeypatch, capsys, tmp_path: Path) -> None:
    # Verify that main() prints title, URL, source, published date, and summary.

    config = tmp_path / "feeds.toml"
    config.write_text('[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n', encoding="utf-8")
    # Creates a temporary config file

    def fake_fetch_feed(url, source=""):
        assert url == "https://a.example/feed"
        assert source == "A"
        return [
            {
                "title": "A title",
                "link": "https://example.com/article",
                "published": "2026-01-01",
                "summary": "A summary",
                "source": source,
            },
            {
                "title": "No summary title",
                "link": "https://example.com/no-summary",
                "published": "",
                "summary": "",
                "source": source,
            },
        ]
        # Two articles: one normal and one with no summary
    monkeypatch.setattr("cypulse.__main__.CONFIG_PATH", config)
    monkeypatch.setattr("cypulse.__main__.fetch_feed", fake_fetch_feed)
    # Temporary changes CONFIG_PATH and fetch_feed so they use the test data

    main(["--limit", "10"])

    out = capsys.readouterr().out
    # Captures everything printed with print() to the terminal
    assert "A title" in out
    assert "https://example.com/article" in out
    assert "A summary" in out
    assert "[A]" in out
    assert "(no summary)" in out
    assert "2026-01-01" in out
    assert "(no published date)" in out
    assert "(showing 2 of 2)" in out
    # Checks that the values have been set as expected


def test_main_limits_articles_and_shows_hidden_count(monkeypatch, capsys, tmp_path: Path) -> None:
    # Verify that --limit caps printed articles and reports hidden count.

    config = tmp_path / "feeds.toml"
    config.write_text('[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n', encoding="utf-8")

    def fake_fetch_feed(url, source=""):
        return [
            {
                "title": f"Item {number}",
                "link": f"https://example.com/{number}",
                "published": "2026-01-01",
                "summary": f"Summary {number}",
                "source": source,
            }
            for number in range(1, 4)
        ]

    monkeypatch.setattr("cypulse.__main__.CONFIG_PATH", config)
    monkeypatch.setattr("cypulse.__main__.fetch_feed", fake_fetch_feed)

    main(["--limit", "2", "--max-age-days", "0"])

    out = capsys.readouterr().out
    assert "3 articles (showing 2 of 3)" in out
    assert "[A] Item 1" in out
    assert "[A] Item 2" in out
    assert "[A] Item 3" not in out
    assert "... 1 more not shown (use --limit to change)" in out


def test_parse_args_rejects_negative_limit(capsys) -> None:
    # Verify that a negative --limit gives a clear CLI error.

    with pytest.raises(SystemExit) as exc_info:
        main(["--limit", "-1"])

    assert exc_info.value.code == 2
    captured = capsys.readouterr()
    assert "--limit must be 0 or greater" in captured.err


NOW = datetime(2026, 12, 25, 12, 0, tzinfo=UTC)
# Fixed UTC time so age-filter tests never depend on the real clock.


def article(title: str, age_days: int | None) -> dict:
    # Build a normalized article dict with a UTC published_dt (or None).
    published_dt = None if age_days is None else NOW - timedelta(days=age_days)
    return {
        "title": title,
        "link": f"https://example.com/{title}",
        "published": "2026-12-20",
        "summary": f"Summary {title}",
        "source": "A",
        "published_dt": published_dt,
    }


def test_filter_by_age_includes_cutoff_and_treats_naive_as_utc() -> None:
    # Boundary is inclusive; naive datetimes are interpreted as UTC.
    cutoff = NOW - timedelta(days=7)
    articles = [article("At cutoff", 7), article("Just older", 8), article("Unknown", None)]
    articles.append({**article("Naive", 1), "published_dt": cutoff.replace(tzinfo=None)})

    passing, within, unknown, older_hidden = filter_by_age(articles, 7, now=NOW)

    assert [item["title"] for item in passing] == ["At cutoff", "Unknown", "Naive"]
    assert (within, unknown, older_hidden) == (2, 1, 1)


def test_main_filters_age_before_limit(monkeypatch, capsys, tmp_path: Path) -> None:
    # Age filter runs first; --limit then caps only the passing articles.
    config = tmp_path / "feeds.toml"
    config.write_text('[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n', encoding="utf-8")
    fake_articles = [
        article("Within 1", 1),
        article("Older 1", 10),
        article("Within 2", 2),
        article("Unknown date", None),
        article("Within 3", 3),
        article("Older 2", 20),
    ]
    monkeypatch.setattr("cypulse.__main__.CONFIG_PATH", config)
    monkeypatch.setattr("cypulse.__main__.fetch_feed", lambda *args, **kwargs: fake_articles)

    main(["--limit", "2"], now=NOW)

    out = capsys.readouterr().out
    assert "6 articles: 3 within 7 days, 1 unknown date, 2 older hidden (showing 2 of 4)" in out
    assert "[A] Within 1" in out
    assert "[A] Within 2" in out
    assert "[A] Within 3" not in out
    assert "[A] Older 1" not in out
    assert "[A] Older 2" not in out
    assert "[A] Unknown date" not in out
    assert "... 2 more not shown (use --limit to change)" in out


def test_main_shows_unknown_date_when_nothing_within_window(monkeypatch, capsys, tmp_path: Path) -> None:
    # A low-frequency feed can have unknown dates but nothing inside the window.
    config = tmp_path / "feeds.toml"
    config.write_text('[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n', encoding="utf-8")
    fake_articles = [article("Unknown date", None)] + [
        article(f"Older {number}", 10 + number) for number in range(1, 5)
    ]
    monkeypatch.setattr("cypulse.__main__.CONFIG_PATH", config)
    monkeypatch.setattr("cypulse.__main__.fetch_feed", lambda *args, **kwargs: fake_articles)

    main([], now=NOW)

    out = capsys.readouterr().out
    assert "5 articles: 0 within 7 days, 1 unknown date, 4 older hidden (showing 1 of 1)" in out
    assert "[A] Unknown date" in out


def test_main_omits_unknown_date_count_when_zero(monkeypatch, capsys, tmp_path: Path) -> None:
    # "unknown date" is only printed when at least one article has no date.
    config = tmp_path / "feeds.toml"
    config.write_text('[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n', encoding="utf-8")
    fake_articles = [article(f"Older {number}", 10 + number) for number in range(1, 6)]
    monkeypatch.setattr("cypulse.__main__.CONFIG_PATH", config)
    monkeypatch.setattr("cypulse.__main__.fetch_feed", lambda *args, **kwargs: fake_articles)

    main([], now=NOW)

    out = capsys.readouterr().out
    assert "5 articles: 0 within 7 days, 5 older hidden (showing 0 of 0)" in out
    assert "unknown date" not in out


def test_parse_args_rejects_negative_max_age_days(capsys) -> None:
    # Verify that a negative --max-age-days gives a clear CLI error.

    with pytest.raises(SystemExit) as exc_info:
        main(["--max-age-days", "-1"])

    assert exc_info.value.code == 2
    captured = capsys.readouterr()
    assert "--max-age-days must be 0 or greater" in captured.err


def test_normalize_summary_strips_html_entities_and_whitespace() -> None:
    # HTML tags and entities are removed/decoded; all whitespace becomes one space.
    html_text = (
        '<p>Hello <a href="https://example.com?a=1&amp;b=2">world &amp; friends</a>&#39;s<br/>'
        "news</p>\n\n   Second   line\twith  spaces  "
    )

    assert normalize_summary(html_text) == (
        "Hello world & friends's news Second line with spaces"
    )
    assert normalize_summary("") == ""


def test_format_summary_wraps_with_hanging_indent() -> None:
    # Long summaries wrap at SUMMARY_WIDTH and continuation lines align under the text.
    html_text = "<p>" + ("word " * 40).strip() + "</p>"

    lines = format_summary(html_text).split("\n")

    assert len(lines) > 1
    assert all(len(line) <= SUMMARY_WIDTH for line in lines)
    assert all(line.startswith(" " * len(SUMMARY_LABEL)) for line in lines[1:])
    assert "<p>" not in lines[0]


def test_main_prints_normalized_wrapped_summary(monkeypatch, capsys, tmp_path: Path) -> None:
    # A fake HTML summary is cleaned and wrapped in the terminal output.
    config = tmp_path / "feeds.toml"
    config.write_text('[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n', encoding="utf-8")
    fake_articles = [
        {
            "title": "HTML feed",
            "link": "https://example.com/1",
            "published": "2026-12-25",
            "summary": "<p>First &amp; <b>second</b><br/>" + ("word " * 35).strip() + "</p>",
            "source": "A",
            "published_dt": None,
        }
    ]
    monkeypatch.setattr("cypulse.__main__.CONFIG_PATH", config)
    monkeypatch.setattr("cypulse.__main__.fetch_feed", lambda *args, **kwargs: fake_articles)

    main(["--max-age-days", "0"])

    out = capsys.readouterr().out
    assert "<p>" not in out
    assert "&amp;" not in out
    assert f"{SUMMARY_LABEL}First & second" in out
    summary_lines = [
        line
        for line in out.splitlines()
        if line.startswith((SUMMARY_LABEL, " " * len(SUMMARY_LABEL)))
    ]
    assert len(summary_lines) > 1
    assert all(line.startswith(" " * len(SUMMARY_LABEL)) for line in summary_lines[1:])


def test_main_help_shows_usage_flags_and_examples(capsys) -> None:
    # --help exits with code 0 and lists usage, all flags and examples.
    with pytest.raises(SystemExit) as exc_info:
        main(["--help"])

    assert exc_info.value.code == 0
    captured = capsys.readouterr()
    assert "usage: cypulse" in captured.out
    for flag in ("--help", "--version", "--limit", "--max-age-days"):
        assert flag in captured.out
    assert "examples:" in captured.out
    assert "python -m cypulse --limit 3" in captured.out


def test_main_version_prints_version(capsys) -> None:
    # --version exits with code 0 and prints the package version.
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])

    assert exc_info.value.code == 0
    assert capsys.readouterr().out.strip() == f"cypulse {__version__}"


def test_main_rejects_unknown_flag(capsys) -> None:
    # Unknown flags give a clear argparse error and exit code 2.
    with pytest.raises(SystemExit) as exc_info:
        main(["--does-not-exist"])

    assert exc_info.value.code == 2
    assert "unrecognized arguments: --does-not-exist" in capsys.readouterr().err


@pytest.mark.parametrize(
    "bad_url",
    ["file:///etc/passwd", "ftp://example.com/feed", "example.com/feed", "https://"],
)
def test_load_feeds_rejects_invalid_url_scheme(tmp_path: Path, bad_url: str) -> None:
    # Only http(s) URLs with a host are accepted in the config.
    path = write_config(tmp_path, f'[[feeds]]\nname = "A"\nurl = "{bad_url}"\n')

    with pytest.raises(ConfigError, match=r"invalid URL for feed 'A'"):
        load_feeds(path)


def test_main_exits_on_invalid_url_scheme(monkeypatch, capsys, tmp_path: Path) -> None:
    # Invalid config URLs give a clear stderr message and exit code 1.
    config = tmp_path / "feeds.toml"
    config.write_text('[[feeds]]\nname = "A"\nurl = "file:///etc/passwd"\n', encoding="utf-8")
    monkeypatch.setattr("cypulse.__main__.CONFIG_PATH", config)

    with pytest.raises(SystemExit) as exc_info:
        main([])

    assert exc_info.value.code == 1
    assert "invalid URL for feed 'A'" in capsys.readouterr().err


def test_check_python_version_rejects_older_python(capsys) -> None:
    # Python < 3.11 lacks tomllib and datetime.UTC; fail with a clear error.
    with pytest.raises(SystemExit) as exc_info:
        check_python_version((3, 10))

    assert exc_info.value.code == 1
    assert "CyPulse requires Python 3.11+" in capsys.readouterr().err


def test_check_python_version_accepts_supported_versions() -> None:
    # The minimum and newer versions pass without raising.
    check_python_version((3, 11))
    check_python_version((3, 14))
