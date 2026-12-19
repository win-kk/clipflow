import ipaddress
import os
import socket
from urllib.parse import urlparse

MAX_DOWNLOAD_MB = int(os.getenv("CLIPFLOW_MAX_DOWNLOAD_MB", "1024"))
WORKERS = max(1, int(os.getenv("CLIPFLOW_WORKERS", "2")))
DATA_DIR = os.getenv("CLIPFLOW_DATA_DIR", "/data")
ALLOWED_HOSTS = {h.strip().lower() for h in os.getenv("CLIPFLOW_ALLOWED_HOSTS", "").split(",") if h.strip()}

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
