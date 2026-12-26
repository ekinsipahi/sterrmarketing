"""Cloudflare Turnstile: the second half of the bot check, on when the site has both keys (settings.TURNSTILE_*).

The page's script runs one Turnstile widget (static/js/site.js) that usually finishes unseen, and a press puts
its token into the guarded form being sent (the cf-turnstile-response field of templates/partials/_guard.html).
Here the token is checked with Cloudflare, once: a missing, wrong, spent or expired token sends the press back
(guard.AGAIN, "press once more"). When Cloudflare can't be asked (down, slow) or refuses our own request (a
wrong secret), the press goes through on our own checks alone and the problem is logged: a buyer is never
stopped by an outage that isn't theirs."""
import logging

import requests
from django.conf import settings

from .net import client_ip

logger = logging.getLogger(__name__)

VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
FIELD = "cf-turnstile-response"
TIMEOUT = 5            # seconds
MAX_TOKEN = 2048       # Cloudflare's own limit
# Error codes about our request or Cloudflare itself, not about the visitor's token.
OUR_SIDE = {"missing-input-secret", "invalid-input-secret", "bad-request", "internal-error"}


def enabled():
    return bool(settings.TURNSTILE_SITE_KEY and settings.TURNSTILE_SECRET_KEY)


def verify(request):
    """(passed, reason) for the Turnstile token of a post."""
    token = request.POST.get(FIELD, "")
    if not token:
        return False, "no token"
    if len(token) > MAX_TOKEN:
        return False, "token too long"
    try:
        answer = requests.post(VERIFY_URL, data={"secret": settings.TURNSTILE_SECRET_KEY, "response": token,
                                                 "remoteip": client_ip(request) or ""}, timeout=TIMEOUT)
        result = answer.json()
    except (requests.RequestException, ValueError):
        logger.warning("Turnstile could not be asked; the press goes through on our own checks", exc_info=True)
        return True, "cloudflare unreachable"
    if result.get("success") is True:
        return True, "ok"
    codes = sorted(result.get("error-codes") or [])
    if OUR_SIDE.intersection(codes):
        logger.error("Turnstile refused our request (%s); the press goes through on our own checks", ", ".join(codes))
        return True, "cloudflare refused us"
    return False, ", ".join(codes) or "refused"
