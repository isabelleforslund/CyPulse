# This file tests load_feeds in __main__.py, which
# reads and validates config/feeds.toml

from pathlib import Path

import pytest

from cypulse.__main__ import ConfigError, load_feeds, main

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

    main(["--limit", "2"])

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
