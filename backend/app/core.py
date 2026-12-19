import ipaddress
import os
import socket
from urllib.parse import urlparse

MAX_DOWNLOAD_MB = int(os.getenv("CLIPFLOW_MAX_DOWNLOAD_MB", "1024"))
WORKERS = max(1, int(os.getenv("CLIPFLOW_WORKERS", "2")))
DATA_DIR = os.getenv("CLIPFLOW_DATA_DIR", "/data")
ALLOWED_HOSTS = {h.strip().lower() for h in os.getenv("CLIPFLOW_ALLOWED_HOSTS", "").split(",") if h.strip()}
COOKIES_FROM_BROWSER = os.getenv("CLIPFLOW_COOKIES_FROM_BROWSER", "").strip().lower()
SUPPORTED_COOKIE_BROWSERS = {"chrome", "edge", "firefox", "brave", "opera", "vivaldi", "chromium"}

def ytdlp_auth_options() -> dict:
    """Read browser cookies locally; never upload or persist cookie contents."""
    if not COOKIES_FROM_BROWSER:
        return {}
    if COOKIES_FROM_BROWSER not in SUPPORTED_COOKIE_BROWSERS:
        raise ValueError(
            "Unsupported browser for cookies. Use chrome, edge, firefox, brave, opera, vivaldi, or chromium."
        )
    return {"cookiesfrombrowser": (COOKIES_FROM_BROWSER, None, None, None)}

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
