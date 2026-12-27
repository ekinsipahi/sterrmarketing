"""Bot checks for the buy buttons and the forms. Invisible to people: no puzzle.

A person opens a page, reads it, then presses. A script posts at once, fills every field it finds, often
names no browser, and comes back again and again. So every guarded form carries three hidden things
(templates/partials/_guard.html):

  fax    a trap: a text field off-screen and hidden from screen readers. People never fill it; bots that
         fill every field do.
  stamp  when the page was made, signed with the site's secret. A forged stamp is a script. No stamp, an
         old one (a tab left open for days), or a press sooner than a person could make: the page is shown
         again and one more press goes through.
  touch  "1" when a real press sent the form (static/js/site.js sets it). Without it no script ran: a bot,
         or one of the few people browsing without JavaScript, who still get through under a lower limit.

With Cloudflare Turnstile keys set (apps/core/turnstile.py), a post that passes these also needs a Turnstile
token Cloudflare accepts for that kind of form; without one the page asks for one more press. On the way to a
payment (`strict`: the buy buttons, opening an account, its code) nothing goes through while Cloudflare can't be
asked: the page says to try again in a minute. Signing in, the password link and the contact form go on without it.

A form sent with an old CSRF token gets the same answer as a press that came too soon: once more (old_form).

The callers then apply the limits: per address (apps.core.net.client_ip, the one Cloudflare saw, which a
visitor cannot fake), per email where there is one, and a ceiling for the whole site as a circuit breaker.
"""
import logging
import time
from urllib.parse import parse_qsl, urlencode, urlsplit

from django.core import signing
from django.core.cache import cache
from django.middleware.csrf import REASON_NO_CSRF_COOKIE
from django.shortcuts import redirect
from django.views.csrf import csrf_failure

from . import turnstile

logger = logging.getLogger(__name__)

SALT = "sterr.guard.stamp"
MAX_AGE = 3 * 24 * 60 * 60      # seconds: older than this, the page asks for one more press
HOUR = 60 * 60

OK, BOT, AGAIN, LATER, COOKIES = "ok", "bot", "again", "later", "cookies"

# Programs that post without a browser. Every browser names itself, and so does every screen reader's browser.
TOOLS = ("curl/", "wget/", "python-requests", "python-urllib", "python-httpx", "aiohttp", "go-http-client", "java/",
         "okhttp", "libwww-perl", "scrapy", "node-fetch", "axios/", "postmanruntime", "insomnia", "apache-httpclient",
         "httpie")


def stamp():
    """The hidden stamp of a guarded form: now, in milliseconds, signed."""
    return signing.dumps(int(time.time() * 1000), salt=SALT)


def check(request, action, fast=1.0, strict=False):
    """What a post to a guarded form is: OK; BOT, to drop quietly (the trap was filled, no browser, a forged
    stamp); AGAIN, to show the page once more (no stamp, an old one, sent sooner than `fast` seconds after
    the page was made, or, with Turnstile on, without a token Cloudflare accepts); or LATER, only when `strict`:
    Cloudflare can't be asked right now. `action`: what the form is for (turnstile.BUY, SIGNUP, ...).
    COOKIES: the browser sent none (old_form)."""
    if getattr(request, "old_form", ""):
        return request.old_form
    post, agent = request.POST, request.META.get("HTTP_USER_AGENT", "").lower()
    reason = verdict = None
    if post.get("fax"):
        verdict, reason = BOT, "trap filled"
    elif not agent or any(tool in agent for tool in TOOLS):
        verdict, reason = BOT, f"no browser ({agent[:60] or 'none'})"
    elif not post.get("stamp"):
        verdict, reason = AGAIN, "no stamp"
    else:
        try:
            age = time.time() - signing.loads(post["stamp"], salt=SALT, max_age=MAX_AGE) / 1000
            if age < fast:
                verdict, reason = AGAIN, "too fast"
            elif age > MAX_AGE:
                verdict, reason = AGAIN, "old page"
        except signing.SignatureExpired:
            verdict, reason = AGAIN, "old page"
        except (signing.BadSignature, TypeError, ValueError):
            verdict, reason = BOT, "forged stamp"
    if verdict is None and strict and not turnstile.guards_payments():
        turnstile.log_what_is_missing()
        verdict, reason = LATER, "the live site has no turnstile keys"
    elif verdict is None and turnstile.enabled():
        outcome, why = turnstile.verify(request, action)
        if outcome == turnstile.REFUSED:
            verdict, reason = AGAIN, f"turnstile: {why}"
        elif outcome == turnstile.UNREACHABLE and strict:
            verdict, reason = LATER, f"turnstile: {why}"
            _tell_the_team(why)
    if verdict:
        logger.info("Bot check on %s: %s (%s)", request.path, verdict, reason)
        return verdict
    return OK


def _tell_the_team(why):
    """Nobody pays while Cloudflare can't be asked, so the team hears of it, once an hour: at the first press when it is our
    secret that is wrong, at the third when Cloudflare is slow or down."""
    from apps.growth.notifications import alert_no_bot_check

    ours = "secret" in why
    if tally(f"turnstile-down:{ours}") == (1 if ours else 3):
        alert_no_bot_check(ours)


def asks_again(view):
    """For a view whose first step with a post is check(): old_form() may run it with a post Django has refused, because
    check() stops it."""
    view.asks_again = True
    return view


def old_form(request, reason=""):
    """A post without the right CSRF token (settings.CSRF_FAILURE_VIEW). Signing in changes the token, and a page may be
    older than that: open in another tab, or kept by the browser and reached with Back from the payment page. The page's
    script takes the new token at the press (static/js/site.js), so this is for a browser without the script, and for one that
    blocks cookies. The post does nothing. Its page comes back with a new token, what was typed and the reason."""
    match, page = request.resolver_match, urlsplit(request.META.get("HTTP_REFERER", ""))
    if match and getattr(match.func, "asks_again", False):
        request.old_form = COOKIES if reason == REASON_NO_CSRF_COOKIE else AGAIN
        return match.func(request, *match.args, **match.kwargs)
    if match and match.namespace in ("growth", "pages") and page.netloc == request.get_host():
        response = redirect(f"/{page.path.lstrip('/')}?{urlencode({**dict(parse_qsl(page.query)), 'error': AGAIN})}")
        response.status_code = 303
        return response
    return csrf_failure(request, reason)


def pressed(request):
    """True when the page's script saw a real press send the form."""
    return request.POST.get("touch") == "1"


def count(key):
    """How many times `key` was counted in its window."""
    return cache.get("guard:" + key, 0)


def tally(key, window=HOUR):
    """Count `key` once more within `window` seconds and return the count."""
    key = "guard:" + key
    if cache.add(key, 1, window):
        return 1
    try:
        return cache.incr(key)
    except ValueError:      # it ran out between the two calls
        cache.set(key, 1, window)
        return 1


def untally(key):
    """Take one count of `key` back: what it stood for did not happen."""
    try:
        cache.decr("guard:" + key)
    except ValueError:      # its window is over
        pass
