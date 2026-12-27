import ipaddress


def client_ip(request):
    """The visitor's own address, for the limits and the records.

    On Render a request comes through Cloudflare, which sets CF-Connecting-IP (and True-Client-IP) itself,
    so a visitor cannot fake them. X-Forwarded-For can be faked: Render keeps whatever the visitor sent and
    appends to it, so a bot could name a new address on every request and never meet a limit. It only counts
    where the Cloudflare headers are missing (another host, a local run)."""
    meta = request.META
    forwarded = (meta.get("HTTP_X_FORWARDED_FOR") or "").split(",")[0]
    for value in (meta.get("HTTP_CF_CONNECTING_IP"), meta.get("HTTP_TRUE_CLIENT_IP"), forwarded, meta.get("REMOTE_ADDR")):
        try:
            return str(ipaddress.ip_address((value or "").strip()))
        except ValueError:
            continue
    return None


def visitor(request):
    """Whom a limit counts: the visitor's address, and for IPv6 its /64, because one connection owns all of that and
    could show a new address at every press."""
    ip = ipaddress.ip_address(client_ip(request) or "0.0.0.0")
    if ip.version == 4:
        return str(ip)
    return str(ip.ipv4_mapped or ipaddress.ip_network((int(ip), 64), strict=False))
