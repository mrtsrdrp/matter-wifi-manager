"""Write transport policy and history presentation."""
from ipaddress import ip_address
from urllib.parse import urlsplit


def server_url(data):
    """Pin plain localhost WS to IPv4 loopback without changing HA settings."""
    raw = data["url"]
    url = urlsplit(raw)
    if (url.scheme == "ws" and url.hostname == "localhost"
            and url.username is None and not url.fragment):
        port = "" if url.port is None else f":{url.port}"
        return url._replace(netloc="127.0.0.1" + port).geturl()
    return raw


def trusted(data):
    try:
        url = urlsplit(server_url(data))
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


def local_ip(value):
    """Accept literal RFC 1918, ULA and loopback addresses only."""
    from ipaddress import ip_network
    try:
        ip = ip_address(value)
    except ValueError:
        return False
    return ip.is_loopback or any(ip in ip_network(net) for net in (
        "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "fc00::/7"))


def direct_local(request):
    if any(k.lower().startswith(("forwarded", "x-forwarded-", "x-real-ip", "cf-"))
           for k in request.headers):
        return False
    try:
        peer = request.transport.get_extra_info("peername")[0]
        dest = request.transport.get_extra_info("sockname")[0]
        host = urlsplit("//" + request.host)
        return (local_ip(peer) and peer == request.remote and local_ip(dest)
                and host.username is None and ip_address(host.hostname) == ip_address(dest))
    except (AttributeError, ValueError, TypeError, IndexError):
        return False


def transport_policy(request, data, enabled):
    protected = trusted(data)
    if request.secure and protected:
        return True, False
    if enabled is not True:
        return False, False
    if (protected or local_server(data)) and (request.secure or direct_local(request)):
        return True, True
    return False, False


def local_server(data):
    try:
        url = urlsplit(server_url(data))
        return (url.scheme == "ws" and url.username is None and not url.fragment
                and local_ip(url.hostname))
    except (ValueError, KeyError, TypeError):
        return False
