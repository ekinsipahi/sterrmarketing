"""From a buy button to Stripe's payment page: one way, for a package and for a website plan, from every page.

1. The press (views.order, pages.views.plan_checkout, accounts.pay). It passes the bot check, then keep() writes what
   was chosen into the visitor's session. Nothing is saved in the database and Stripe hears nothing.
2. The account (accounts.py). Whoever is signed out opens one or signs in; an account whose address nobody has
   confirmed yet gets the six-digit code first (codes.py; only while our mail service refuses to send it, the account goes
   on without, with lower limits). What was chosen waits in the session.
3. go_on(). Signed in and confirmed: the limits (limits.py), the refused cards at Stripe, the unpaid package, then the
   payment page. The choice is used up with it, so every payment page costs a press that passed the bot check.

Card testers want payment pages without an account, without a limit and without being noticed. This file and
billing.open_page(), which asks for the confirmed account once more, are the only way to one."""
import logging
import time
from datetime import datetime, timedelta
from urllib.parse import urlencode, urlsplit

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.shortcuts import redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac

from apps.core import guard
from apps.core.net import client_ip, visitor
from apps.pages import site

from . import billing, codes, limits, plan
from .backends import address_confirmed
from .constants import DEFAULT_PLATFORM, PLATFORM_NAMES, SITE_KEY, TERMS_VERSION
from .forms import ANYWHERE
from .models import AgencySubscription, Customer
from .notifications import alert_busy, alert_refused_cards
from .ui import ui

logger = logging.getLogger(__name__)

KEY = "choice"      # session: what was chosen and not paid for yet
LEFT = "left"       # session: where a website plan was chosen whose payment page is open (left_for)
SOURCE_FIELDS = ("source_page", "utm_source", "utm_medium", "utm_campaign", "gclid")
# Why no payment page opened: the end of an address (?error=...) and the words for it (ui). The second ones also show
# the way to WhatsApp: the buyer can do nothing about them here and now.
ERRORS = {"again": "err_again", "unpaid": "err_unpaid"}
ERRORS_TO_WHATSAPP = {"later": "err_later", "rate": "err_rate", "payment": "err_payment", "pages": "err_pages", "refused": "err_refused",
                      "cookies": "err_cookies"}


def see_other(url):
    response = redirect(url)
    response.status_code = 303
    return response


def start_path(code, platform=DEFAULT_PLATFORM, **query):
    """'Choose your package' for a platform (TikTok: ?for=tiktok), with more of the query if given."""
    if platform == "tiktok":
        query = {"for": "tiktok", **query}
    return site.START[code] + (f"?{urlencode(query)}" if query else "")


def account_path(name, code, **query):
    """A page of the account area in a language."""
    return f"{reverse(f'growth:{name}')}?{urlencode({'lang': code, **query})}"


def error_note(request, gu):
    """What a page says after a press that opened no payment page (?error=): the sentence, whether the way to WhatsApp
    follows it, and what a browser without JavaScript is told. None when there is nothing to say."""
    error = request.GET.get("error")
    key = ERRORS.get(error) or ERRORS_TO_WHATSAPP.get(error)
    return {"text": gu[key], "whatsapp": error in ERRORS_TO_WHATSAPP, "no_script": gu["err_no_script"]} if key else None


# --- 1. what was chosen ---------------------------------------------------------------------------------------------

def keep(request, kind, plan_key, lang, platform="", back="", sub=None):
    """Remember a press that passed the bot check. `kind`: "package" or "website". `back`: the page of a website plan's
    button. `sub`: the unpaid package it was pressed for in the dashboard. The press also accepts the terms (the sentence
    under every button): when, which version, from which address and browser."""
    source = {name: request.POST.get(name, "")[:300 if name == "source_page" else 150] for name in SOURCE_FIELDS}
    request.session[KEY] = {
        "kind": kind, "plan": plan_key, "platform": platform, "lang": lang, "back": back, "sub": sub and sub.pk,
        "at": timezone.now().isoformat(), "terms": TERMS_VERSION, "ip": client_ip(request),
        "browser": request.META.get("HTTP_USER_AGENT", "")[:300],
        **source, "source_page": source["source_page"] or _came_from(request)[:300]}


def _came_from(request):
    """The page the button was on, for the package's source (the script sends the landing page when it can)."""
    referer = urlsplit(request.META.get("HTTP_REFERER", ""))
    return referer.path if referer.netloc == request.get_host() else ""


def kept(request):
    """What this visitor chose and has not paid for yet, or None."""
    choice = request.session.get(KEY)
    if choice is None:
        return None
    if timezone.now() - datetime.fromisoformat(choice["at"]) > timedelta(seconds=limits.CHOICE_IS_KEPT_FOR):
        del request.session[KEY]
        return None
    return choice


def shown(choice, code):
    """What was chosen, for the sign-up and sign-in pages: its name, what it is for, the monthly price, where to change it."""
    from apps.pages import webplans
    from apps.pages.content import PAGES

    gu = ui(code)
    if choice["kind"] == "website":
        return {"name": PAGES[code]["websites"]["plans"][choice["plan"]]["name"], "for": gu["acc_add_web"], "change": _where(choice),
                "amount": webplans.amount(choice["plan"], choice["lang"])}
    return {"name": gu[f"plan_{choice['plan']}"], "for": PLATFORM_NAMES[choice["platform"]], "change": _where(choice),
            "amount": plan.money(plan.PLAN_BY_KEY[choice["plan"]]["price"])}


def _where(choice, **query):
    """The page a choice was made on, with `query` (?error=..., ?canceled=1) behind its address."""
    if choice["sub"]:
        return account_path("account", choice["lang"], **query)
    if choice["kind"] == "website":
        join = "&" if "?" in choice["back"] else "?"
        return f"{choice['back']}{join + urlencode(query) if query else ''}#plans"
    return start_path(choice["lang"], choice["platform"], **query)


# --- 3. the payment page --------------------------------------------------------------------------------------------

def go_on(request, code):
    """The next step for what was chosen: the account, its address, or the payment page. `code`: the page's language."""
    choice = kept(request)
    if choice is None:
        return see_other(account_path("account", code))
    if not request.user.is_authenticated:
        return see_other(account_path("signup", code))
    without_code = not address_confirmed(request.user)
    if without_code:
        error = codes.start_own(request, code)
        if error != codes.NO_MAIL:
            return see_other(account_path("signup_code", code, **({"error": error} if error else {})))
    del request.session[KEY]
    if not billing.enabled():
        return see_other(site.PATHS["contact"][choice["lang"]])
    # Counted here before the page is made, so that presses in the same second can't slip through together, and given
    # back when none was made, or once it was paid (page_paid). What a restart forgets is asked from Stripe (_payment_page).
    counted, url, mark, paying = [], "", _mark(request), paying_customer(request.user)
    one_at_a_time = f"pages:opening:{request.user.pk}"
    if not cache.add(one_at_a_time, 1, limits.MINUTE):      # pressed in two tabs in the same second
        return see_other(_where(choice, error="again"))
    try:
        for name, limit, window, error in _limits(request.user.pk, mark, without_code):
            counted.append(name)
            if guard.tally(name, window) > limit and not (paying and name in (SITE_WIDE, NO_CODE)):
                error = _full(name, error)
                break
        else:
            url, error = _payment_page(request.user, choice, mark, paying, without_code)
    finally:
        cache.delete(one_at_a_time)
    if url:
        if choice["kind"] == "website":
            request.session[LEFT] = {"to": _where(choice, canceled=1), "at": timezone.now().isoformat()}
        return see_other(url)
    for name in counted:
        guard.untally(name)
    if error == "unpaid":
        return see_other(account_path("account", choice["lang"], error=error))     # the dashboard lists the three
    return see_other(_where(choice, **({"error": error} if error else {})))


def _limits(account, mark, without_code):
    """What a payment page is counted under: (name, how many, in how many seconds, what to say when it is full).
    `without_code`: for an account that goes on without its code, because our mail service refuses to send it."""
    per_account, per_visitor = _an_hour(without_code)
    return (
        (f"pages:account:{account}", per_account, limits.HOUR, "pages"),
        (f"pages:account-day:{account}", limits.PAGES_PER_ACCOUNT_A_DAY, limits.DAY, "pages"),
        (f"pages:visitor:{mark}", per_visitor, limits.HOUR, "rate"),
        *([(NO_CODE, limits.NO_CODE_PAGES_ON_THE_SITE_AN_HOUR, limits.HOUR, "payment")] if without_code else []),
        (SITE_WIDE, limits.PAGES_ON_THE_SITE_AN_HOUR, limits.HOUR, "payment"),
    )


def _an_hour(without_code):
    """How many payment pages an account and a visitor get in an hour."""
    if without_code:
        return limits.NO_CODE_PAGES_PER_ACCOUNT_AN_HOUR, limits.NO_CODE_PAGES_PER_VISITOR_AN_HOUR
    return limits.PAGES_PER_ACCOUNT_AN_HOUR, limits.PAGES_PER_VISITOR_AN_HOUR


# The limits somebody else can use up for everybody. Whoever has paid here before is known and passes them.
SITE_WIDE, NO_CODE = "pages:site", "pages:no-code"


def page_paid(session):
    """A payment page that was paid is a sale, not a try, and counts no longer: an agency may buy for five accounts in one
    hour. `session`: the paid Checkout session as a dict. The webhook and the success page both say it; the first one counts."""
    meta = session.get("metadata") or {}
    if meta.get("site") == SITE_KEY and meta.get("account") and cache.add(f"page-paid:{session.get('id')}", 1, limits.DAY):
        for name, *_ in _limits(meta["account"], meta.get("visitor", ""), meta.get("address") == billing.UNCONFIRMED):
            guard.untally(name)


def left_for(request):
    """Where somebody goes who presses Back on the payment page of a website plan and lands on our sign-up: to the plans,
    with the note that nothing was charged. "" when they paid, or left long ago. Good once. (An unpaid package waits in
    the dashboard.)"""
    from apps.pages.models import Lead

    left = request.session.pop(LEFT, None)
    if left is None or timezone.now() - datetime.fromisoformat(left["at"]) > timedelta(seconds=limits.PAGE_IS_OPEN_FOR):
        return ""
    return "" if Lead.objects.filter(paid=True, email=request.user.email, created_at__gte=left["at"]).exists() else left["to"]


def _full(name, error):
    logger.warning("No payment page: %s is full", name)
    if name == SITE_WIDE and cache.add("pages:site-told", 1, limits.HOUR):
        alert_busy(limits.PAGES_ON_THE_SITE_AN_HOUR)
    return error


def _mark(request):
    """The visitor on the pages Stripe lists for us: it can be counted there, the address can't be read from it."""
    return salted_hmac("apps.growth.purchase.visitor", visitor(request), algorithm="sha256").hexdigest()[:24]


def _payment_page(user, choice, mark, paying, without_code):
    """(the address of a new payment page, "") or ("", why there is none). `mark`: who asks (_mark). `paying`: the
    account's paying_customer(). `without_code`: see _limits."""
    from apps.pages import webplans

    per_account, per_visitor = _an_hour(without_code)
    try:
        customer, made_now = billing.customer_for(user, [c for c in (paying, _asking_customer(user)) if c])
        earlier = []
        if not made_now:            # a customer made a moment ago has no past
            if refused_too_often(customer, limits.REFUSED_CARDS_STOP, portal=bool(paying)):
                return "", "refused"
            earlier = billing.pages_today(customer)
            tries = [page.created for page in earlier if not billing.was_paid(page)]
            if len(tries) >= limits.PAGES_PER_ACCOUNT_A_DAY or sum(at > time.time() - limits.HOUR for at in tries) >= per_account:
                return "", _full(f"account #{user.pk}", "pages")
        opened = billing.pages_this_hour()
        if sum(page.get("visitor") == mark for page in opened) >= per_visitor:
            return "", _full(f"visitor {mark}", "rate")
        if not paying:
            if without_code and sum(page.get("address") == billing.UNCONFIRMED for page in opened) >= limits.NO_CODE_PAGES_ON_THE_SITE_AN_HOUR:
                return "", _full(NO_CODE, "payment")
            if len(opened) >= limits.PAGES_ON_THE_SITE_AN_HOUR:
                return "", _full(SITE_WIDE, "payment")
        buyer = billing.Buyer(user, customer, mark, ask_phone=not _phone_known(user))
        if choice["kind"] == "website":
            _one_page_each(earlier, app=webplans.APP, plan=choice["plan"])
            return webplans.create_session(buyer, choice["plan"], back=choice["back"], source=choice["source_page"],
                                           terms=f"{choice['terms']}, {choice['at']}"), ""
        sub = _unpaid_package(user, choice)
        if sub is None:             # paid or closed in another tab, or there are too many
            return "", "" if choice["sub"] else "unpaid"
        paid_already = _one_page_each(earlier, subscription_id=str(sub.pk))
        if paid_already is not None:
            return paid_already.success_url.replace("{CHECKOUT_SESSION_ID}", paid_already.id), ""
        return _package_page(sub, buyer, _where(choice, canceled=1)), ""
    except Exception:
        logger.exception("The payment page for account #%s could not be opened", user.pk)
        return "", "payment"


def _one_page_each(earlier, **what):
    """Before a new payment page: the ones still open for the same thing (`what`, in their metadata) are closed, so that
    nobody pays twice from two tabs. Returns one that was used already, or None: a package whose news has not reached us
    yet. Its buyer gets our success page, which asks Stripe and starts it, and no second payment page."""
    done = None
    for page in earlier:
        if what.items() <= billing.metadata(page).items():
            if page.status == "open" and not billing.close(page):
                page = billing.retrieve_checkout(page.id)       # paid, or closed, in this very second
            if page.status == "complete":
                done = done or page
    return done


def paying_customer(user):
    """The Stripe customer of an account that has paid: its newest package's, else its website plan's. "" when nothing
    was ever paid: Stripe's portal, where a card can be added, is not for an account that only looked."""
    from apps.pages.models import Lead

    return (AgencySubscription.objects.filter(user=user).exclude(stripe_customer_id="").exclude(started_at=None)
            .order_by("-started_at").values_list("stripe_customer_id", flat=True).first()
            or Lead.objects.filter(paid=True, email=user.email).exclude(stripe_customer_id="")
            .values_list("stripe_customer_id", flat=True).first() or "")


def _asking_customer(user):
    """The Stripe customer made for an account that has opened a payment page and not paid."""
    return (AgencySubscription.objects.filter(user=user, started_at=None).exclude(stripe_customer_id="")
            .values_list("stripe_customer_id", flat=True).first())


def _phone_known(user):
    from apps.pages.models import Lead

    return (AgencySubscription.objects.filter(user=user).exclude(phone="").exists()
            or Lead.objects.filter(paid=True, email=user.email).exclude(phone="").exists())


def _unpaid_package(user, choice):
    """The saved package a payment page is opened for, or None. Pressing the same button again (after leaving Stripe
    without paying) uses the unpaid package that is there. A different size makes a new one: every Checkout session
    stays tied to the package it was opened for. An account has three unpaid ones at most; one that was left alone for
    days, and whose payment page ran out long ago, makes room."""
    with transaction.atomic():
        Customer.objects.select_for_update().filter(user=user).first()      # one press of an account at a time
        unpaid = AgencySubscription.objects.filter(user=user, status="pending", started_at=None)
        if choice["sub"]:
            return unpaid.filter(pk=choice["sub"]).first()
        package = plan.PLAN_BY_KEY[choice["plan"]]
        fields = {
            "email": user.email, "location": ANYWHERE, "amount": package["price"], "lang": choice["lang"], "ip": choice["ip"],
            "terms_accepted_at": datetime.fromisoformat(choice["at"]), "terms_version": choice["terms"],
            "user_agent": choice["browser"], **{name: choice[name] for name in SOURCE_FIELDS}}
        sub = unpaid.filter(platform=choice["platform"], plan=choice["plan"]).first()
        if sub is not None:
            for name, value in fields.items():
                setattr(sub, name, value)
            sub.save()
            return sub
        waiting, now = list(unpaid.order_by("updated_at")), timezone.now()
        extra = waiting[:max(len(waiting) - limits.UNPAID_PACKAGES_PER_ACCOUNT + 1, 0)]
        if any(now - old.updated_at < timedelta(seconds=limits.UNPAID_PACKAGE_GIVES_WAY) for old in extra):
            return None
        for old in extra:
            old.status, old.canceled_at = "canceled", now       # it was never paid: the dashboard shows it no longer
            old.save(update_fields=["status", "canceled_at", "updated_at"])
        # A customer adding a package: Stripe's username field starts with the account they already promote there.
        handle = (AgencySubscription.objects.filter(user=user, platform=choice["platform"]).exclude(handle="")
                  .values_list("handle", flat=True).first())
        return AgencySubscription.objects.create(user=user, platform=choice["platform"], plan=choice["plan"], handle=handle or "", **fields)


def _package_page(sub, buyer, back):
    """The payment page of a saved package. `back`: where a buyer who leaves without paying returns."""
    gu, code = ui(sub.lang, sub.platform), sub.lang
    success_url = (f"{settings.SITE_URL}{reverse('growth:success')}?lang={code}&sub={sub.pk}"
                   "&session_id={CHECKOUT_SESSION_ID}")
    note = (gu["stripe_note"].replace("{policy}", gu["policy"])
            .replace("{terms_url}", settings.SITE_URL + site.PATHS["terms"][code])
            .replace("{privacy_url}", settings.SITE_URL + site.PATHS["privacy"][code]))
    session = billing.create_checkout(sub, buyer, success_url, settings.SITE_URL + back, note=note, handle_label=gu["stripe_handle"])
    sub.stripe_checkout_session_id, sub.stripe_customer_id = session.id, buyer.customer
    sub.save(update_fields=["stripe_checkout_session_id", "stripe_customer_id", "updated_at"])
    return session.url


# --- refused cards --------------------------------------------------------------------------------------------------

def refused_too_often(customer, cards, portal=False):
    """True for 24 hours from the last of so many `cards` refused within 24 hours. Stripe is asked, so a restart here
    forgets nothing; the note in the cache is for the tries Stripe doesn't list (billing.refused_cards)."""
    if cache.get(f"refused:{customer}", 0) >= cards:
        return True
    times, day, now = billing.refused_cards(customer, portal), limits.REFUSED_CARDS_WINDOW, time.time()
    return any(last - first <= day and now - last < day for first, last in zip(times, times[cards - 1:]))


def no_portal(user, customer):
    """Why Stripe's portal stays shut for an account that has paid (?error=), or "". A card can be added there, so it is a
    place to try cards too. It shuts at the fifth refused card and not at the third: a customer whose renewal failed comes
    here to put another card in."""
    if guard.tally(f"portal:{user.pk}", limits.DAY) > limits.PORTAL_VISITS_A_DAY:
        return "pages"
    return "refused" if refused_too_often(customer, limits.REFUSED_CARDS_CLOSE, portal=True) else ""


def card_refused(payment):
    """Stripe says that a card was refused (webhook: payment_intent.payment_failed, charge.failed, or setup_intent.setup_failed
    from the portal; `payment` is that object). At the third one within a day the account gets no new payment page; at the
    fifth the one that is open is closed, the portal opens no longer and the team hears of it, once. Without these events (an
    older webhook endpoint) the stop still works, because refused_too_often() asks Stripe itself."""
    customer = payment.get("customer")
    email = _account_of(customer) if isinstance(customer, str) and customer else ""
    if not email:
        return      # another site's customer: the Stripe account is shared, and their events arrive here too
    # A refusal by the bank sends both events, about one charge; a failed 3-D Secure sends only the first, without one.
    error = payment.get("last_payment_error") or payment.get("last_setup_error") or {}
    attempt = (payment["id"] if payment.get("object") == "charge" else
               error.get("charge") or f"{payment['id']}:{(error.get('payment_method') or {}).get('id', '')}")
    name, day = f"refused:{customer}", limits.REFUSED_CARDS_WINDOW
    told = guard.tally(name, day) if cache.add(f"refused-attempt:{attempt}", 1, day) else guard.count(name)
    listed = billing.refused_cards(customer, portal=payment.get("object") == "setup_intent")
    refused = max(told, sum(at > time.time() - day for at in listed))
    if refused >= limits.REFUSED_CARDS_STOP:
        cache.set(name, refused, day)
    if refused >= limits.REFUSED_CARDS_CLOSE:
        closed = billing.close_pages(customer)
        if cache.add(f"refused-told:{customer}", 1, day):
            logger.warning("%s refused cards of %s in a day; open payment pages closed: %s", refused, customer, closed)
            alert_refused_cards(email, refused, customer, closed)


def _account_of(customer):
    """The email address of our account behind a Stripe customer, or "" when it is not ours."""
    from apps.pages.models import Lead

    name = f"stripe-account:{customer}"
    email = cache.get(name)
    if email is None:
        email = (AgencySubscription.objects.filter(stripe_customer_id=customer).values_list("email", flat=True).first()
                 or Lead.objects.filter(paid=True, stripe_customer_id=customer).values_list("email", flat=True).first()
                 or billing.customer_email(customer))
        cache.set(name, email, limits.DAY)
    return email
