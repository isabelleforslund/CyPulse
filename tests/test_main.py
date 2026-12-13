from pathlib import Path

import pytest

from cypulse.__main__ import ConfigError, load_feeds


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "feeds.toml"
    path.write_text(text, encoding="utf-8")
    return path


def test_load_feeds_returns_entries(tmp_path: Path) -> None:
    path = write_config(
        tmp_path,
        '[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n',
    )

    assert load_feeds(path) == [{"name": "A", "url": "https://a.example/feed"}]


def test_missing_file_raises_config_error(tmp_path: Path) -> None:
    with pytest.raises(ConfigError, match="not found"):
        load_feeds(tmp_path / "missing.toml")


def test_invalid_toml_raises_config_error(tmp_path: Path) -> None:
    path = write_config(tmp_path, "this is not valid toml")

    with pytest.raises(ConfigError, match="invalid TOML"):
        load_feeds(path)


def test_missing_feeds_key_raises_config_error(tmp_path: Path) -> None:
    path = write_config(tmp_path, 'other = "value"\n')

    with pytest.raises(ConfigError, match=r"no \[\[feeds\]\]"):
        load_feeds(path)


def test_feed_without_url_raises_config_error(tmp_path: Path) -> None:
    path = write_config(tmp_path, '[[feeds]]\nname = "A"\n')

    with pytest.raises(ConfigError, match="missing 'name' or 'url'"):
        load_feeds(path)
