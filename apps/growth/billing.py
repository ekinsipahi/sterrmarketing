"""Stripe for the monthly packages: Checkout in subscription mode and the customer portal (card, invoices,
cancel). Payments run only with GROWTH_PAYMENTS on and both STRIPE_SECRET_KEY and STRIPE_WEBHOOK_SECRET set:
without the second one a payment would reach Stripe and nobody here would hear of it. The live site also needs both
Turnstile keys (core/turnstile.py). Otherwise the buy buttons become "write to us" links.

open_page() is the only place that opens a payment page, for a package and for a website plan: it takes an account
whose address is confirmed, or whose code our mail service has just refused to send (backends.may_pay), and nothing less.
Which limits come before it: purchase.py.

The Stripe account is shared with our other sites: every lookup is by an id this site stored, and its
prices, customers and portal configuration carry their own names (lookup_key, metadata.site, PORTAL_TAG)."""
import hashlib
import json
import logging
import time
from datetime import datetime, timezone as dt_timezone
from decimal import Decimal
from functools import lru_cache
from itertools import islice
from typing import NamedTuple

import stripe
from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import PermissionDenied

from apps.core import turnstile

from . import limits, plan
from .backends import address_confirmed, may_pay
from .constants import SITE_KEY

logger = logging.getLogger(__name__)

# Checkout UI languages Stripe supports; others fall back to the browser language.
STRIPE_LOCALES = {"en": "en", "tr": "tr", "de": "de", "nl": "nl", "fr": "fr", "it": "it", "es": "es", "pl": "pl",
                  "ru": "ru", "sv": "sv", "da": "da", "no": "nb", "ro": "ro"}
PORTAL_TAG = "sterrmarketing"  # metadata.app of the portal configuration setup_stripe creates


def metadata(obj):
    """An API object's metadata as a plain dict (StripeObject isn't a dict in stripe-python 15)."""
    meta = getattr(obj, "metadata", None)
    return meta.to_dict() if hasattr(meta, "to_dict") else dict(meta or {})


def enabled():
    """New payments may be taken."""
    if not (settings.GROWTH_PAYMENTS and settings.STRIPE_SECRET_KEY and settings.STRIPE_WEBHOOK_SECRET):
        return False
    turnstile.log_what_is_missing()
    return turnstile.guards_payments()


def connected():
    """Running packages can be managed and canceled, also while GROWTH_PAYMENTS is off (no new orders)."""
    return bool(settings.STRIPE_SECRET_KEY)


ANSWER_WITHIN = 10      # seconds. The library alone would wait 80, three times over, and hold one of the few threads of the site


@lru_cache(maxsize=2)
def _connection(key):
    """One client for the whole worker: its connections stay open, and a payment page takes several calls."""
    return stripe.StripeClient(key, max_network_retries=1, http_client=stripe.RequestsClient(timeout=ANSWER_WITHIN))


def _client():
    return _connection(settings.STRIPE_SECRET_KEY)


def lookup_key(platform, plan_key):
    return f"sterrmarketing_{platform}_{plan_key}_monthly_usd"


# The Stripe account is shared: without these the payment page and the card statement show the account's own name,
# the usual cause of "I don't recognise this charge". The second one is stored on the products (setup_stripe).
BRANDING = {"display_name": "Sterr Marketing"}
STATEMENT = "STERRMARKETING"


def price_id(platform, plan_key):
    """The package's monthly Stripe price ("" when there is none for today's amount)."""
    return price_by_key(lookup_key(platform, plan_key), plan.cents(plan.PLAN_BY_KEY[plan_key]))


def price_by_key(key, cents):
    """The Stripe price created by `setup_stripe` under this lookup key, if its amount still is `cents`
    ("" otherwise). Cached for an hour."""
    found = cache.get(f"stripe-price:{key}")
    if found is None:
        found = ""
        try:
            prices = _client().v1.prices.list(params={"lookup_keys": [key], "active": True, "limit": 1}).data
            if prices and prices[0].unit_amount == cents:
                found = prices[0].id
        except stripe.StripeError:
            logger.exception("Stripe price lookup failed for %s", key)
        cache.set(f"stripe-price:{key}", found, 60 * 60)
    return found


HANDLE_FIELD = "instagram"   # key of the username field on Stripe's payment page (alphanumeric, Stripe's rule)
HANDLE_FIELDS = {"instagram": HANDLE_FIELD, "tiktok": "tiktok"}   # the field's key per platform


class Buyer(NamedTuple):
    """Who a payment page is for."""

    user: object        # the signed-in account
    customer: str       # its Stripe customer (customer_for): Stripe shows that email address and nobody can change it there
    visitor: str        # a mark of where the visitor comes from, for the limit per visitor (purchase._mark)
    ask_phone: bool     # False when an earlier payment told us the phone number


UNCONFIRMED = "unconfirmed"     # metadata.address of a payment page whose account went on without its code (codes.py)


def open_page(buyer, params):
    """A payment page (Stripe Checkout session) for an account: a package or a website plan, whatever `params` sells.
    Nobody else gets one: not a visitor, not an account the team switched off, and not one whose address nobody has confirmed,
    unless our mail service has just refused to send its code."""
    user = buyer.user
    if user is None or not user.is_authenticated or not user.is_active or not may_pay(user):
        raise PermissionDenied("a payment page needs an account with a confirmed address")
    params = {
        **params,
        "mode": "subscription",
        "customer": buyer.customer,
        # read by pages_this_hour() and purchase.page_paid()
        "metadata": {**params["metadata"], "site": SITE_KEY, "account": str(user.pk), "visitor": buyer.visitor,
                     **({} if address_confirmed(user) else {"address": UNCONFIRMED})},
        "expires_at": int(time.time()) + limits.PAGE_IS_OPEN_FOR,
        "branding_settings": BRANDING,
        # 3-D Secure: a fraud chargeback on a payment the bank confirmed is the bank's loss, and a stolen number
        # without its owner's phone gets no further.
        "payment_method_options": {"card": {"request_three_d_secure": settings.STRIPE_3DS}},
    }
    if buyer.ask_phone:
        params["phone_number_collection"] = {"enabled": True}
    return _client().v1.checkout.sessions.create(params=params)


def create_checkout(sub, buyer, success_url, cancel_url, note="", handle_label="Username"):
    """The payment page of a package. It is also the order form: Stripe asks for the Instagram or TikTok username (a
    required field of its own, filled in when we already know the account) and, the first time, for the phone number,
    so the site asks for neither. views.claim() reads them back from the paid session.

    `note`: the renewal and cancel terms, the public-account rule and the link to the terms, in the page's
    language, shown above the pay button (Markdown links work there)."""
    package = plan.PLAN_BY_KEY[sub.plan]
    name = f"{sub.get_plan_display()} · {sub.platform_name} · Sterr Marketing"
    metadata = {"subscription_id": str(sub.pk), "platform": sub.platform, "handle": sub.handle, "plan": sub.plan}
    price = price_id(sub.platform, sub.plan)
    # The platform's own Stripe price when it exists (reports per product), else an inline one.
    line = {"quantity": 1, "price": price} if price else {"quantity": 1, "price_data": {
        "currency": "usd", "unit_amount": plan.cents(package), "recurring": {"interval": "month"},
        "product_data": {"name": name}}}
    field = {"key": HANDLE_FIELDS.get(sub.platform, HANDLE_FIELD), "type": "text",
             "label": {"type": "custom", "custom": handle_label[:100]},
             "text": {"minimum_length": 1, "maximum_length": 120}}
    if sub.handle:
        field["text"]["default_value"] = sub.handle
    params = {
        "line_items": [line],
        "client_reference_id": str(sub.pk),
        "success_url": success_url,
        "cancel_url": cancel_url,
        "locale": STRIPE_LOCALES.get(sub.lang, "auto"),
        "metadata": metadata,
        "subscription_data": {"metadata": metadata, "description": name},
        "custom_fields": [field],
    }
    if note:
        params["custom_text"] = {"submit": {"message": note[:1200]}}
    return open_page(buyer, params)


def customer_for(user, known=()):
    """(id, made just now): the Stripe customer of an account. The one it has paid with (`known` ids) while it still
    stands, else the one this site made for it before, else a new one. It carries this site's name and the account's
    number, and always the account's own email address."""
    client, ours = _client(), {"site": SITE_KEY, "user_id": str(user.pk)}
    found, gone = None, ""
    for customer_id in known:
        try:
            customer = client.v1.customers.retrieve(customer_id)
        except stripe.InvalidRequestError:      # not in this Stripe account (a test key, or an account we left)
            continue
        if getattr(customer, "deleted", False):
            gone = customer_id
            continue
        found = customer
        break
    if found is None:
        same_email = client.v1.customers.list(params={"email": user.email, "limit": 100}).data
        found = next((c for c in same_email if ours.items() <= metadata(c).items()), None)
    if found is None:
        # The key makes two presses in the same second get the same customer, not one each.
        name = hashlib.sha256(f"{user.email} {gone}".encode()).hexdigest()[:16]
        made = client.v1.customers.create(params={"email": user.email, "metadata": ours},
                                          options={"idempotency_key": f"{PORTAL_TAG}-customer-{user.pk}-{name}"})
        return made.id, True
    if not ours.items() <= metadata(found).items() or (getattr(found, "email", None) or "").lower() != user.email.lower():
        client.v1.customers.update(found.id, params={"email": user.email, "metadata": ours})
    return found.id, False


def customer_email(customer):
    """The email address of a Stripe customer this site made, or "" for anybody else's (the account is shared)."""
    try:
        found = _client().v1.customers.retrieve(customer)
    except stripe.InvalidRequestError:
        return ""
    return (getattr(found, "email", None) or "") if metadata(found).get("site") == SITE_KEY else ""


def pages_today(customer):
    """The payment pages a customer was given in the last day, newest first."""
    return _client().v1.checkout.sessions.list(
        params={"customer": customer, "created": {"gte": int(time.time()) - limits.DAY}, "limit": 100}).data


def was_paid(page):
    """A page that was paid is a sale. The limits count the others."""
    return getattr(page, "payment_status", "") == "paid"


def pages_this_hour():
    """What open_page() wrote on the payment pages this site opened in the last hour and nobody has paid, of both kinds (their
    metadata). Stripe is asked: this worker's memory ends with a restart, and a site nobody visits for a while is put to sleep."""
    pages = _client().v1.checkout.sessions.list(params={"created": {"gte": int(time.time()) - limits.HOUR}, "limit": 100})
    found = [metadata(page) for page in islice(pages.auto_paging_iter(), 500) if not was_paid(page)]    # shared: most are not ours
    return [meta for meta in found if meta.get("site") == SITE_KEY]


def refused_cards(customer, portal=False):
    """When the cards of a customer were refused in the last two days, oldest first (unix times).

    A card its bank or Stripe Radar refuses leaves a failed charge. One that fails at 3-D Secure leaves no charge,
    only the payment with its error; Stripe keeps the last error of a payment, so of several such tries on one page
    we see one here (the webhook sees each: purchase.card_refused). `portal`: also the cards that could not be added in
    Stripe's portal, where only an account that has paid can add one."""
    client, since = _client(), {"customer": customer, "limit": 100,
                                "created": {"gte": int(time.time()) - 2 * limits.REFUSED_CARDS_WINDOW}}
    refused = [charge.created for charge in client.v1.charges.list(params=since).data if charge.status == "failed"]
    for payment in client.v1.payment_intents.list(params=since).data:
        error = getattr(payment, "last_payment_error", None)
        if error and not getattr(error, "charge", None):
            refused.append(payment.created)
    if portal:
        refused += [setup.created for setup in client.v1.setup_intents.list(params=since).data if getattr(setup, "last_setup_error", None)]
    return sorted(refused)


def close_pages(customer):
    """Close the payment pages a customer has open; returns how many this call closed. A page that was paid, closed
    or ran out in the meantime is left alone."""
    return sum(close(page) for page in _client().v1.checkout.sessions.list(params={"customer": customer, "status": "open", "limit": 100}).data)


def close(page):
    """Close one payment page. False when it was open no longer."""
    try:
        _client().v1.checkout.sessions.expire(page.id)
        return True
    except stripe.InvalidRequestError:
        logger.info("Payment page %s was closed already", page.id)
        return False


def typed_handle(session):
    """What the buyer typed in the username field of a Checkout session (a dict), as typed. A session has one
    such field: the Instagram or the TikTok one."""
    keys = set(HANDLE_FIELDS.values())
    for field in session.get("custom_fields") or []:
        if field.get("key") in keys:
            return ((field.get("text") or {}).get("value") or "").strip()
    return ""


def retrieve_checkout(session_id):
    return _client().v1.checkout.sessions.retrieve(session_id)


def _plain(stripe_sub):
    """A Stripe subscription as a plain dict (the shape webhooks deliver). to_dict() keeps
    *_decimal fields as Decimal; webhooks send them as strings, so they become strings here too."""
    return json.loads(json.dumps(stripe_sub.to_dict(), default=str))


def retrieve_subscription(subscription_id):
    return _plain(_client().v1.subscriptions.retrieve(subscription_id))


def canceling(sub):
    """True when a subscription dict ends instead of renewing. Our own cancel button sets
    cancel_at_period_end. Stripe's portal sets cancel_at and leaves the other one False
    (flexible billing, what Checkout creates since API 2025-09-30). A cancel_at beyond this
    period means that it renews once more."""
    at, end = sub.get("cancel_at"), period_end(sub)
    return bool(sub.get("cancel_at_period_end") or (at and (end is None or at <= end.timestamp())))


def set_cancel(subscription_id, cancel):
    """Cancel at the end of the paid period (True) or take that back (False), whichever way
    it was canceled."""
    params = {"cancel_at_period_end": cancel}
    if not cancel:
        now = retrieve_subscription(subscription_id)
        if now.get("cancel_at") and not now.get("cancel_at_period_end"):
            params = {"cancel_at": ""}   # canceled in Stripe's portal
    return _plain(_client().v1.subscriptions.update(subscription_id, params=params))


def portal_configuration():
    """Id of the portal configuration setup_stripe made ("" = the account default)."""
    found = cache.get("stripe-portal-config")
    if found is None:
        found = ""
        try:
            for conf in _client().v1.billing_portal.configurations.list(params={"active": True, "limit": 100}).data:
                if metadata(conf).get("app") == PORTAL_TAG:
                    found = conf.id
                    break
        except stripe.StripeError:
            logger.exception("Stripe portal configuration lookup failed")
        cache.set("stripe-portal-config", found, 60 * 60)
    return found


def portal_url(customer, return_url, lang="en"):
    params = {"customer": customer, "return_url": return_url, "locale": STRIPE_LOCALES.get(lang, "auto")}
    conf = portal_configuration()
    if conf:
        params["configuration"] = conf
    return _client().v1.billing_portal.sessions.create(params=params).url


def period_end(sub):
    """current_period_end of a subscription dict, as an aware datetime. Newer API versions
    keep it on the subscription items, older ones on the subscription."""
    ts = sub.get("current_period_end")
    if ts is None:
        items = (sub.get("items") or {}).get("data") or []
        ts = items[0].get("current_period_end") if items else None
    return datetime.fromtimestamp(ts, tz=dt_timezone.utc) if ts else None


def canceled_on(sub):
    """When the customer canceled, by Stripe's clock (canceled_at of a subscription dict), or None. The news can
    reach us days later, and the bank gets this date in a dispute."""
    ts = sub.get("canceled_at")
    return datetime.fromtimestamp(ts, tz=dt_timezone.utc) if ts else None


def monthly_amount(sub):
    """The price of a subscription dict in dollars, or None (no price in it, or another currency)."""
    price = (((sub.get("items") or {}).get("data") or [{}])[0]).get("price") or {}
    return Decimal(price["unit_amount"]) / 100 if price.get("unit_amount") and price.get("currency") == "usd" else None


def invoice_subscription(invoice):
    """The subscription id of an invoice dict, in old and new API shapes."""
    sub = invoice.get("subscription")
    if not sub:
        sub = (((invoice.get("parent") or {}).get("subscription_details") or {}).get("subscription"))
    return sub if isinstance(sub, str) else (sub or {}).get("id", "")


def parse_event(payload: bytes, signature: str):
    """Verify the Stripe-Signature header and return the event as a plain dict."""
    stripe.WebhookSignature.verify_header(payload.decode("utf-8"), signature, settings.STRIPE_WEBHOOK_SECRET,
                                          tolerance=300)
    return json.loads(payload)


def retrieve_event(event_id):
    """An event of our Stripe account as a plain dict, or None when Stripe doesn't know it."""
    try:
        return _plain(_client().v1.events.retrieve(event_id))
    except stripe.InvalidRequestError:
        return None


def dispute_subscription(dispute):
    """(Stripe subscription id, Stripe customer id) behind a dispute dict; either may be ""."""
    client, sub, customer = _client(), "", ""
    intent = dispute.get("payment_intent")
    try:
        if intent:  # charge → invoice payment → invoice → subscription (newer API versions)
            payments = client.v1.invoice_payments.list(
                params={"payment": {"type": "payment_intent", "payment_intent": intent}, "limit": 1}).data
            invoice = payments[0].invoice if payments else None
            if invoice:
                invoice = invoice if not isinstance(invoice, str) else client.v1.invoices.retrieve(invoice)
                sub = invoice_subscription(json.loads(json.dumps(invoice.to_dict(), default=str)))
        charge = dispute.get("charge")
        if charge:
            charge = client.v1.charges.retrieve(charge) if isinstance(charge, str) else charge
            customer = getattr(charge, "customer", None) or ""
            customer = customer if isinstance(customer, str) else getattr(customer, "id", "")
    except stripe.InvalidRequestError:   # nothing to follow there, and asking again would not change it
        logger.exception("Could not trace dispute %s", dispute.get("id"))
    # Any other error goes up: the webhook answers 500 and Stripe sends the dispute again.
    return sub, customer


def stage_evidence(dispute_id, evidence):
    """Save the evidence on the dispute without submitting it (the team checks and submits)."""
    _client().v1.disputes.update(dispute_id, params={"evidence": evidence, "submit": False})
