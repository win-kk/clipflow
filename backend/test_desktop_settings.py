import json

from app import core


def test_cookie_and_download_settings_persist_together(tmp_path, monkeypatch):
    settings_path = tmp_path / "settings.json"
    monkeypatch.setattr(core, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(core, "SETTINGS_PATH", settings_path)
    monkeypatch.setattr(core, "COOKIES_FROM_BROWSER", "")

    assert core.set_cookie_browser("edge") == "edge"
    download_path = tmp_path / "my-media"
    assert core.set_download_dir(str(download_path)) == str(download_path.resolve())

    saved = json.loads(settings_path.read_text(encoding="utf-8"))
    assert saved == {
        "cookies_from_browser": "edge",
        "download_dir": str(download_path.resolve()),
    }
    assert core.get_cookie_browser() == "edge"
    assert core.get_download_dir() == str(download_path.resolve())


def test_download_folder_must_be_absolute(tmp_path, monkeypatch):
    monkeypatch.setattr(core, "DATA_DIR", str(tmp_path))
    monkeypatch.setattr(core, "SETTINGS_PATH", tmp_path / "settings.json")

    try:
        core.set_download_dir("relative-folder")
    except ValueError as exc:
        assert "absolute path" in str(exc)
    else:
        raise AssertionError("Relative download folder should be rejected.")
