# Den här filen testar load_feeds i __main__.py som
# läser in och kontrollerar config/feeds.toml

from pathlib import Path
# Path hjälper till vid arbete med sökvägar

import pytest
# pytest letar upp och kör tester baserat på namn på filer, funktioner, klasser
# med tmp_path eller monkeypatch skapas färdiga objekt

from cypulse.__main__ import ConfigError, load_feeds
# importerar de funktioner vi vill testa

def write_config(tmp_path: Path, text: str) -> Path:
# Hjälpfunktion (ej test) som skapar tillfälliga filer med testdata
    path = tmp_path / "feeds.toml"
    #Bygger tillfällig fil-sökväg och lägger till filnamn "feeds.toml"

    path.write_text(text, encoding="utf-8")
    # Skapar filen och skriver in text. Anger textkodning UTF-8.

    return path
    # Returnerar sökvägen till filen

def test_load_feeds_returns_entries(tmp_path: Path) -> None:
# Verifiera att giltig fil returnerar förväntat resultat
    path = write_config(
        tmp_path,
        '[[feeds]]\nname = "A"\nurl = "https://a.example/feed"\n',
    )
    # Skapar tillfällig toml-fil med testdata

    assert load_feeds(path) == [{"name": "A", "url": "https://a.example/feed"}]
    # Kör funktionen load_feeds och jämför med förväntat resultat
    # om load_feeds returnerar ett fel -> testet rött


def test_missing_file_raises_config_error(tmp_path: Path) -> None:
# Verifiera att ConfigError kastas om fil saknas

    with pytest.raises(ConfigError, match="not found"):
    # Koden i detta block förväntas kasta ConfigError och matcha texten "not found"
    # Om annat svar -> testet rött
        load_feeds(tmp_path / "missing.toml")
        # Pekar mot en fil som inte existerar

def test_invalid_toml_raises_config_error(tmp_path: Path) -> None:
# Verifiera ConfigError vid ogiltig TOML-fil

    path = write_config(tmp_path, "this is not valid toml")
    # Skapar fil med rätt namn men utan giltig TOML
    with pytest.raises(ConfigError, match="invalid TOML"):
        load_feeds(path)
    # Förväntar att inläsning av fil misslyckas och kastar ConfigError
    # med text "invalid TOML". Om inte -> testet rött


def test_missing_feeds_key_raises_config_error(tmp_path: Path) -> None:
# Verifierar ConfigError vid fel nyckel

    path = write_config(tmp_path, 'other = "value"\n')
    # Skapar giltig fil med "other" istället för "feeds"

    with pytest.raises(ConfigError, match=r"no \[\[feeds\]\]"):
        load_feeds(path)
    # Förväntar ConfigError och "no [[feeds]]"
    # Annars test rött

def test_feed_without_url_raises_config_error(tmp_path: Path) -> None:
# Veriferar ConfigError vid saknad URL
    path = write_config(tmp_path, '[[feeds]]\nname = "A"\n')
    # Skapar giltig fil utan URL i feeds-blocket
    with pytest.raises(ConfigError, match="missing 'name' or 'url'"):
        load_feeds(path)
    # Förväntar ConfigError och "missing or "
    # Om inte -> testet rött
