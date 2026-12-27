"""Cloudflare Turnstile: the second half of the bot check, on when the site has both keys (settings.TURNSTILE_*).

The page's script runs one Turnstile widget (static/js/site.js) that usually finishes unseen, and a press puts
its token into the guarded form being sent (the cf-turnstile-response field of templates/partials/_guard.html).
Here the token is checked with Cloudflare, once. It passes only when Cloudflare says so and the token was made on
this site (hostname) for this kind of form (action: a token from the contact page opens no payment page).

When Cloudflare can't be asked (down, slow) or refuses our own request (a wrong secret), what happens depends on
the form (guard.check): on the way to a payment nothing goes through until it answers again; signing in, the
password link and the contact form go on under our own checks alone.

The live site takes no payment without both keys (guards_payments): card testers look for exactly that gap."""
import logging
from urllib.parse import urlsplit

import requests
from django.conf import settings
from django.core.cache import cache

from .net import client_ip

logger = logging.getLogger(__name__)

VERIFY_URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"
FIELD = "cf-turnstile-response"
TIMEOUT = 5            # seconds
MAX_TOKEN = 2048       # Cloudflare's own limit
SETTINGS = ("TURNSTILE_SITE_KEY", "TURNSTILE_SECRET_KEY")
# What a form is for, as the page tells Cloudflare and Cloudflare tells us back. One per page: a page has one widget.
BUY, SIGNUP, CODE, LOGIN, RESET, CONTACT = "buy", "signup", "code", "login", "reset", "contact"
# Error codes about our request or Cloudflare itself, not about the visitor's token.
OUR_SIDE = {"missing-input-secret", "invalid-input-secret", "bad-request", "internal-error"}

PASSED, REFUSED, UNREACHABLE = "passed", "refused", "unreachable"


def enabled():
    return bool(settings.TURNSTILE_SITE_KEY and settings.TURNSTILE_SECRET_KEY)


def _test_key(key):
    """One of Cloudflare's public test keys: they let everybody (or nobody) through."""
    return key.startswith(settings.TURNSTILE_TEST_KEYS)


def missing():
    """The names of the settings the live site still needs. A public test key counts as none."""
    return [name for name in SETTINGS if not getattr(settings, name) or _test_key(getattr(settings, name))]


def guards_payments():
    """True where a payment page may open: a computer, the tests, or the live site with both keys."""
    return settings.ON_A_COMPUTER or settings.TESTING or not missing()


def say_what_is_missing():
    """The line for the log and for the deploy, or "" when nothing is missing (or this is not the live site)."""
    if guards_payments():
        return ""
    names = missing()
    return (f"NO PAYMENTS: {' and '.join(names)} {'is' if len(names) == 1 else 'are'} missing under Environment. Until both keys "
            "are there the buy buttons lead to the contact page and nobody can open an account by email. Cloudflare → "
            "Turnstile → the widget of this site gives both.")


def log_what_is_missing():
    """The same line in the log, at most once an hour."""
    line = say_what_is_missing()
    if line and cache.add("turnstile-missing-said", 1, 60 * 60):
        logger.error(line)


def verify(request, action):
    """(outcome, reason) for the Turnstile token of a post: PASSED, REFUSED (no token, or one that isn't good for
    this form) or UNREACHABLE (Cloudflare couldn't be asked, or wouldn't answer us)."""
    token = request.POST.get(FIELD, "")
    if not token:
        return REFUSED, "no token"
    if len(token) > MAX_TOKEN:
        return REFUSED, "token too long"
    try:
        answer = requests.post(VERIFY_URL, data={"secret": settings.TURNSTILE_SECRET_KEY, "response": token,
                                                 "remoteip": client_ip(request) or ""}, timeout=TIMEOUT)
        result = answer.json()
        success, codes = result.get("success"), sorted(result.get("error-codes") or [])
    except (requests.RequestException, ValueError, AttributeError, TypeError):
        logger.warning("Turnstile could not be asked", exc_info=True)
        return UNREACHABLE, "cloudflare unreachable"
    if success is True:
        # The public test secret always answers for example.com and names no action.
        if not _test_key(settings.TURNSTILE_SECRET_KEY):
            if result.get("hostname") != urlsplit(settings.SITE_URL).hostname:
                return REFUSED, f"made on another site ({str(result.get('hostname'))[:80]})"
            if result.get("action") != action:
                return REFUSED, f"made for another form ({str(result.get('action'))[:40]})"
        return PASSED, "ok"
    if OUR_SIDE.intersection(codes):
        logger.error("Turnstile refused our request (%s): check TURNSTILE_SECRET_KEY", ", ".join(codes))
        return UNREACHABLE, f"cloudflare refused us: {', '.join(codes)}"
    return REFUSED, ", ".join(codes) or "refused"
