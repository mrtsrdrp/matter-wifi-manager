"""Write transport policy and history presentation."""
from ipaddress import ip_address
from urllib.parse import urlsplit


def trusted(data):
    try:
        url = urlsplit(data["url"])
        if not url.hostname or url.username is not None or url.fragment:
            return False
        if url.scheme == "wss":
            return True
        if url.scheme != "ws":
            return False
        if url.hostname == "core-matter-server":
            return data.get("use_addon") is True
        return ip_address(url.hostname).is_loopback
    except (ValueError, TypeError, KeyError):
        return False


def visible(row, mask):
    if not mask:
        return row
    return {k: "Hidden" if k in ("previous", "target", "observed") else v
            for k, v in row.items()}
