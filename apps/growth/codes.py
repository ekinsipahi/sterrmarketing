"""The six-digit code that confirms an email address: for a new account, and for one that was made at checkout before
accounts came first.

What waits for the code is in the visitor's session: the address, the password as a hash, the code as a keyed hash
(never the code itself). The session lives on the server, the browser only holds its key, and the hash covers the
address: a code is good for the browser that asked and the address it was sent to, and for nothing else.

A stranger must not find out here who is a customer. An address that has an account gets an email that says how to sign
in, instead of a code; the page, its answers and its limits are the same for both.

While the mail service refuses every email of ours (our domain is not verified there, our key is wrong, the quota is used up,
or it is out of order), no code can reach anybody and nobody new could buy. Then an address that has nothing here yet opens its
account without a code (NO_MAIL, open_without_code) and goes on to its payment page, with lower limits. Every sign-up and
every press tries to send the code first, so the code is back with the first email that goes out."""
import logging
import secrets
import time

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils.crypto import constant_time_compare, salted_hmac
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode

from apps.core import guard
from apps.core.net import visitor

from . import limits
from .backends import forget_unconfirmed_password, let_go_on_without_code, no_code
from .constants import SITE_KEY
from .models import Customer
from .notifications import alert_codes_stopped, send_code, send_known

logger = logging.getLogger(__name__)
KEY = "confirming"      # session: the address that waits for its code
NO_MAIL = "no_mail"     # why no code was sent: the mail service takes no email of ours now, whoever it is for


def waiting(request):
    """The address this browser is confirming, or None. One that was begun signed out does not follow into an account,
    and one of an account does not follow out of it."""
    item = request.session.get(KEY)
    return item if item and item["user"] == (request.user.pk if request.user.is_authenticated else None) else None


def forget(request):
    request.session.pop(KEY, None)


# --- sending --------------------------------------------------------------------------------------------------------

def start(request, email, password, lang):
    """A new account: send the code. `password`: already hashed. Returns "" or why nothing was sent: "rate", "codes", "mail"
    (the whole site has sent enough in this hour, or this one email was refused), NO_MAIL, or "address" (the mail service says
    that it is not one)."""
    before = waiting(request)
    item = {"email": email, "password": password, "user": None, "lang": lang}
    error = _send(request, item)
    if error == "codes" and before and before["email"] == email and _works(before):
        request.session[KEY] = {**before, "password": password}      # the code that is in their inbox still works
        return ""
    return error


def start_own(request, lang):
    """The signed-in owner of an account whose address nobody has confirmed: send the code, unless one that works is on
    its way. NO_MAIL: it is refused, and the account may go on without it. Whatever else goes wrong, the page of the code can
    ask for another."""
    if no_code(request.user):       # refused a moment ago, on this very way to the payment page
        return NO_MAIL
    before = waiting(request)
    if before and _works(before):
        return ""
    item = {"email": request.user.email, "password": "", "user": request.user.pk, "lang": lang}
    error = _send(request, item)
    if error == NO_MAIL:
        forget(request)
        let_go_on_without_code(request.user)
    elif error:
        request.session[KEY] = {**item, **NOTHING_SENT}
    return error


def again(request):
    """A new code for the address this browser is confirming; the one before it stops working. When none can be sent, the
    one before it goes on working."""
    return _send(request, waiting(request))


NOTHING_SENT = {"known": False, "nonce": "", "code": "", "until": 0, "tries": 0}


def _send(request, item):
    email, lang = item["email"], item["lang"]
    if guard.tally(f"codes:visitor:{visitor(request)}") > limits.CODES_PER_VISITOR_AN_HOUR:
        return "rate"
    counted = (f"codes:address:{_inbox(email)}", "codes:site")
    if guard.tally(counted[0]) > limits.CODES_PER_ADDRESS_AN_HOUR:
        return "codes"
    if guard.tally(counted[1]) > limits.CODES_ON_THE_SITE_AN_HOUR:
        logger.warning("No code sent: the whole site has sent %s in the last hour", limits.CODES_ON_THE_SITE_AN_HOUR)
        if cache.add("codes:site-told", 1, limits.HOUR):
            alert_codes_stopped(limits.CODES_ON_THE_SITE_AN_HOUR)
        return "mail"
    owner = None if item["user"] else get_user_model().objects.filter(username=email).first()
    code, nonce = f"{secrets.randbelow(10 ** 6):06d}", secrets.token_urlsafe(16)
    if owner is None:
        sent = send_code(email, code, limits.CODE_WORKS_FOR // limits.MINUTE, lang)
    elif owner.is_active:
        sent = send_known(email, f"{settings.SITE_URL}{reverse('growth:login')}?lang={lang}", password_link(owner, lang), lang)
    else:
        sent = True         # the team switched this account off: no email, and the page doesn't tell
    if not sent and not (settings.ON_A_COMPUTER and "console" in settings.EMAIL_BACKEND):       # there it is printed
        for name in counted:
            guard.untally(name)
        if sent.for_all and cache.add("codes:refused-told", 1, limits.HOUR):       # the log is all there is: a note to the team is an email too
            logger.error("The mail service refuses our emails, so new accounts open and pay without a code until they go out again. "
                         "Its answer: %s", sent.error)
        return "address" if sent.bad_address else NO_MAIL if sent.for_all else "mail"
    request.session[KEY] = {**item, "known": owner is not None, "nonce": nonce, "code": _digest(email, nonce, code),
                            "until": time.time() + limits.CODE_WORKS_FOR, "tries": 0}
    return ""


def password_link(user, lang):
    """The emailed link that sets a password and signs in (accounts.reset_confirm); works for 3 days."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    return f"{settings.SITE_URL}{reverse('growth:reset_confirm', args=[uid, default_token_generator.make_token(user)])}?lang={lang}"


def _inbox(email):
    """The mailbox behind an address, for the limit: name+anything@ arrives at name@, and Gmail ignores the dots."""
    name, _, domain = email.lower().rpartition("@")
    name = name.split("+")[0]
    if domain in ("gmail.com", "googlemail.com"):
        name, domain = name.replace(".", ""), "gmail.com"
    return f"{name}@{domain}"


def _digest(email, nonce, code):
    return salted_hmac("apps.growth.codes", f"{SITE_KEY} {nonce} {email} {code}", algorithm="sha256").hexdigest()


def _works(item):
    return time.time() < item["until"] and item["tries"] < limits.CODE_TRIES


# --- checking -------------------------------------------------------------------------------------------------------

def check(request, typed):
    """"" when `typed` is the code sent to the address this browser is confirming; else "code" (wrong), "code_tries"
    (wrong too often, it stops working) or "code_old"."""
    item = waiting(request)
    if time.time() >= item["until"]:
        return "code_old"
    # Counted at once, so that many guesses in the same second are many; the session remembers it over a restart.
    tries = max(guard.tally(f"code:{item['nonce']}", limits.CODE_WORKS_FOR), item["tries"] + 1)
    request.session[KEY] = {**item, "tries": tries}
    if tries > limits.CODE_TRIES:
        return "code_tries"
    right = constant_time_compare(_digest(item["email"], item["nonce"], typed), item["code"])
    if right and not item["known"]:
        return ""
    return "code" if tries < limits.CODE_TRIES else "code_tries"


def confirm(request):
    """After the right code: the account of the address, confirmed. Made now if there is none. None: it is switched off."""
    item = waiting(request)
    user = request.user if item["user"] else open_account(item["email"], item["password"], item["lang"])
    if not user.is_active:
        return None
    Customer.objects.update_or_create(user=user, defaults={"email_verified": True},
                                      create_defaults={"email_verified": True, "lang": item["lang"]})
    forget(request)
    return user


def unclaimed(email):
    """No account and no paid website plan stands under this address: it can open an account without a code, because there is
    nothing in it that belongs to somebody."""
    from apps.pages.models import Lead

    return not get_user_model().objects.filter(username=email).exists() and not Lead.objects.filter(paid=True, email=email).exists()


def open_without_code(request, email, password, lang):
    """After NO_MAIL: a new account that may go on to a payment page without a code. Its address counts as confirmed nowhere,
    neither here nor on the other site. None: something of somebody's stands under the address, so it takes the code, or
    enough accounts were opened like this in the last hour."""
    if (not unclaimed(email) or guard.tally(f"no-code:visitor:{visitor(request)}") > limits.NO_CODE_ACCOUNTS_PER_VISITOR_AN_HOUR
            or guard.tally("no-code:site") > limits.NO_CODE_ACCOUNTS_ON_THE_SITE_AN_HOUR):
        return None
    user = new_account(email, password, lang)
    if user is not None:
        let_go_on_without_code(user)
    return user


def new_account(email, password, lang):
    """An account made now with this password (a hash), or None when there is one, made a moment ago perhaps."""
    try:
        with transaction.atomic():
            user = get_user_model().objects.create(username=email, email=email, password=password)
            Customer.objects.create(user=user, lang=lang)
        return user
    except IntegrityError:
        return None


def open_account(email, password, lang):
    """After the right code: the account of the address, made now with this password (a hash) unless there is one."""
    made = new_account(email, password, lang)
    if made is not None:
        return made
    user = get_user_model().objects.get(username=email)
    # Made while the code was on its way. The code went to the owner, so the account is theirs; a password chosen for it
    # before anybody had confirmed the address stops working, a later one stays.
    forget_unconfirmed_password(user)
    if not user.has_usable_password():
        user.password = password
        user.save(update_fields=["password"])
    return user
