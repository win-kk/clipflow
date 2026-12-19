import ipaddress
import json
import os
import socket
from pathlib import Path
from urllib.parse import urlparse

MAX_DOWNLOAD_MB = int(os.getenv("CLIPFLOW_MAX_DOWNLOAD_MB", "1024"))
WORKERS = max(1, int(os.getenv("CLIPFLOW_WORKERS", "2")))
DATA_DIR = os.getenv("CLIPFLOW_DATA_DIR", "/data")
ALLOWED_HOSTS = {h.strip().lower() for h in os.getenv("CLIPFLOW_ALLOWED_HOSTS", "").split(",") if h.strip()}
COOKIES_FROM_BROWSER = os.getenv("CLIPFLOW_COOKIES_FROM_BROWSER", "").strip().lower()
SUPPORTED_COOKIE_BROWSERS = {"chrome", "edge", "firefox", "brave", "opera", "vivaldi", "chromium"}
SETTINGS_PATH = Path(DATA_DIR) / "settings.json"

def get_download_dir() -> str:
    try:
        saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        value = str(saved.get("download_dir", "")).strip()
        if value:
            return value
    except (OSError, ValueError, TypeError):
        pass
    return str(Path(DATA_DIR) / "downloads")

def set_download_dir(directory: str) -> str:
    directory = directory.strip()
    if not directory:
        raise ValueError("Choose a download folder.")
    target = Path(directory).expanduser()
    if not target.is_absolute():
        raise ValueError("Download folder must be an absolute path.")
    target.mkdir(parents=True, exist_ok=True)
    settings = {}
    try:
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        pass
    settings["download_dir"] = str(target.resolve())
    Path(DATA_DIR).mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    return str(target.resolve())

def get_cookie_browser() -> str:
    global COOKIES_FROM_BROWSER
    try:
        saved = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        browser = str(saved.get("cookies_from_browser", "")).strip().lower()
        if browser in SUPPORTED_COOKIE_BROWSERS:
            COOKIES_FROM_BROWSER = browser
        elif browser == "":
            COOKIES_FROM_BROWSER = ""
    except (OSError, ValueError, TypeError):
        pass
    return COOKIES_FROM_BROWSER

def set_cookie_browser(browser: str) -> str:
    global COOKIES_FROM_BROWSER
    browser = browser.strip().lower()
    if browser and browser not in SUPPORTED_COOKIE_BROWSERS:
        raise ValueError("Unsupported browser selection.")
    Path(DATA_DIR).mkdir(parents=True, exist_ok=True)
    settings = {}
    try:
        settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        pass
    settings["cookies_from_browser"] = browser
    SETTINGS_PATH.write_text(json.dumps(settings, indent=2), encoding="utf-8")
    COOKIES_FROM_BROWSER = browser
    return browser

def ytdlp_auth_options() -> dict:
    """Read browser cookies locally; never upload or persist cookie contents."""
    browser = get_cookie_browser()
    if not browser:
        return {}
    if browser not in SUPPORTED_COOKIE_BROWSERS:
        raise ValueError(
            "Unsupported browser for cookies. Use chrome, edge, firefox, brave, opera, vivaldi, or chromium."
        )
    return {"cookiesfrombrowser": (browser, None, None, None)}

def validate_url(value: str) -> str:
    parsed = urlparse(value.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Enter a valid http or https URL.")
    host = parsed.hostname.lower().rstrip(".")
    if host in {"localhost", "localhost.localdomain"} or host.endswith(".localhost"):
        raise ValueError("Local addresses are not allowed.")
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(host, None)}
    except socket.gaierror as exc:
        raise ValueError("The hostname could not be resolved.") from exc
    for address in addresses:
        ip = ipaddress.ip_address(address)
        if not ip.is_global:
            raise ValueError("Private or local network addresses are not allowed.")
    if ALLOWED_HOSTS and host not in ALLOWED_HOSTS:
        raise ValueError("This hostname is not on the allowed-host list.")
    return value.strip()
