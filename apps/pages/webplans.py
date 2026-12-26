"""The website + customer acquisition plans: a site built start to finish, the work that brings customers to it,
and visibility in Google and in AI answers. Monthly.

English: "Start" opens Stripe Checkout (US dollars), from a page or from the customer's dashboard. Turkish:
prices are in lira + KDV and need an invoice, so the button leads to the contact page. A paid session arrives
through the growth webhook (apps.growth.views._on_checkout), which hands every session whose metadata.app is
APP to on_paid()."""
from datetime import datetime, timezone as dt_timezone

from django.conf import settings
from django.urls import reverse

from apps.growth import billing
from apps.growth.notifications import _send

from . import site

APP = "sterrmarketing-plan"
KEYS = ("spark", "momentum", "dominance")
# What a month costs. TRY is shown on the Turkish page (+ KDV), never charged by card here.
PRICES = {"spark": {"usd": 749, "try": 38499}, "momentum": {"usd": 1499, "try": 76999}, "dominance": {"usd": 2499, "try": 127999}}
POPULAR = "momentum"


def pays_online(code):
    return code == "en" and billing.enabled()


def amount(key, code):
    """'$749' / '38.499 ₺'."""
    if code == "tr":
        return f"{PRICES[key]['try']:,}".replace(",", ".") + " ₺"
    return f"${PRICES[key]['usd']:,}"


def for_page(code):
    """The three plans with their display strings, for any page that shows them."""
    from .content import CHROME, PAGES

    t, plans = CHROME[code], PAGES[code]["websites"]["plans"]
    return [{"key": k, "amount": amount(k, code), "value": str(PRICES[k]["try" if code == "tr" else "usd"]),
             "popular": k == POPULAR, **plans[k],
             "start": t["web_start"].replace("{name}", plans[k]["name"]),
             "ask": t["web_ask"].replace("{name}", plans[k]["name"]),
             "ask_url": site.contact_url(code, k)} for k in KEYS]


def product_name(key):
    return f"Sterr Marketing · {key.capitalize()} · website + customer acquisition"


def lookup_key(key):
    return f"sterrmarketing_website_{key}_monthly_usd"


def create_session(key, source="", back="", email="", customer=""):
    """A Stripe Checkout session for a monthly plan in US dollars; returns its URL. `back`: where a buyer who
    leaves without paying returns (a path of ours). `customer` / `email`: the signed-in buyer's Stripe customer,
    or their email, so a plan bought from the dashboard lands on the same account."""
    meta = {"app": APP, "plan": key, "currency": "usd", "lang": "en", "source_page": source[:300]}
    back = settings.SITE_URL + (back or site.PATHS["websites"]["en"])
    price = billing.price_by_key(lookup_key(key), PRICES[key]["usd"] * 100)
    params = {
        "mode": "subscription",
        # The price setup_stripe made (its product puts this site's name on the card statement), else an inline one.
        "line_items": [{"quantity": 1, "price": price} if price else {"quantity": 1, "price_data": {
            "currency": "usd", "unit_amount": PRICES[key]["usd"] * 100, "recurring": {"interval": "month"},
            "product_data": {"name": product_name(key)}}}],
        "branding_settings": billing.BRANDING,
        "billing_address_collection": "auto",
        "custom_fields": [{"key": "business", "type": "text", "label": {"type": "custom", "custom": "Business name"}}],
        "success_url": f"{settings.SITE_URL}{reverse('pages:done')}?paid=1",
        "cancel_url": f"{back}{'&' if '?' in back else '?'}canceled=1#plans",
        "metadata": meta,
        "subscription_data": {"metadata": meta},
    }
    if customer:
        params["customer"] = customer
    else:
        params["phone_number_collection"] = {"enabled": True}
        if email:
            params["customer_email"] = email
    return billing._client().v1.checkout.sessions.create(params=params).url


def notify(lead):
    """Tell the team about an enquiry or a paid plan, in Turkish. Never raises."""
    to = list(dict.fromkeys([*settings.LEAD_NOTIFY_EMAILS, *settings.GROWTH_NOTIFY_EMAILS]))
    title = "Web sitesi planı ÖDENDİ" if lead.paid else "Siteden yeni mesaj"
    body = (f"{title}\nSite: {settings.TEAM_MAIL_SITE} (Sterr Marketing sitesinden geldi)\n\nAd: {lead.name}\nİşletme: {lead.business or '-'}\nPlan: {lead.plan or '-'} {lead.amount}\n"
            f"Telefon: {lead.phone or '-'}\nE-posta: {lead.email or '-'}\nDil: {lead.lang}\n\n{lead.message}\n\n"
            f"Admin: {settings.SITE_URL}/admin/pages/lead/{lead.pk}/change/\n")
    if not _send(f"[{settings.TEAM_MAIL_SITE}] {title}: {lead.business or lead.name}", body, to, reply_to=[lead.email] if lead.email else None):
        return False
    type(lead).objects.filter(pk=lead.pk).update(notified=True)
    return True


def on_paid(session):
    """A paid plan checkout: save the buyer and tell the team. Stripe may deliver the event twice."""
    from .models import Lead

    if session.get("payment_status") != "paid":
        return None
    known = Lead.objects.filter(stripe_checkout_session_id=session.get("id") or "-").first()
    if known is not None:
        return known
    meta = session.get("metadata") or {}
    details = session.get("customer_details") or {}
    business = next((f.get("text", {}).get("value") or "" for f in session.get("custom_fields") or [] if f.get("key") == "business"), "")
    key = meta.get("plan") if meta.get("plan") in PRICES else ""
    lead = Lead.objects.create(
        name=(details.get("name") or business or "?")[:100], email=(details.get("email") or "").strip().lower(), phone=(details.get("phone") or "")[:40],
        business=business[:120], plan=key, lang="en", paid=True, amount=f"${PRICES[key]['usd']:,} / ay" if key else "",
        stripe_subscription_id=(session.get("subscription") or "")[:64], stripe_checkout_session_id=(session.get("id") or "")[:128],
        stripe_customer_id=(session.get("customer") or "")[:64],
        source_page=(meta.get("source_page") or "")[:300], message="Stripe Checkout ile ödendi.")
    notify(lead)
    return lead


def _tell(lead, words, extra=""):
    """A dated line on the paid plan, and an email to the team."""
    from django.utils import timezone

    lead.note = f"{lead.note}\n{timezone.localtime():%d.%m.%Y} plan {words}".strip()
    lead.save(update_fields=["note"])
    _send(f"[{settings.TEAM_MAIL_SITE}] Web sitesi planı {words}: {lead.business or lead.name}",
          f"Plan: {lead.plan or '-'} {lead.amount}\nAd: {lead.name}\nTelefon: {lead.phone or '-'}\nE-posta: {lead.email or '-'}\n{extra}\n"
          f"Admin: {settings.SITE_URL}/admin/pages/lead/{lead.pk}/change/\n",
          list(dict.fromkeys([*settings.LEAD_NOTIFY_EMAILS, *settings.GROWTH_NOTIFY_EMAILS])))


CHANGES = {"failed": "ÖDEME ALINAMADI", "canceling": "iptal edildi, dönem sonunda biter",
           "resumed": "iptal geri alındı", "ended": "BİTTİ"}


def on_change(subscription_id, what=""):
    """The card of a paid plan failed (what="failed"), or its subscription changed at Stripe: a cancel, a cancel
    taken back and the end are told to the team once, and the lead keeps a dated line. A subscription that is not
    a website plan of ours is skipped."""
    from .models import Lead

    lead = Lead.objects.filter(paid=True, stripe_subscription_id=subscription_id or "-").first()
    if lead is None:
        return
    if not what:
        now = billing.retrieve_subscription(subscription_id)
        what = "ended" if now.get("status") == "canceled" else "canceling" if billing.canceling(now) else "resumed"
    last = lead.note.rsplit("\n", 1)[-1]
    if (what != "failed" and last.endswith(CHANGES[what])) or (what == "resumed" and not last.endswith(CHANGES["canceling"])):
        return
    _tell(lead, CHANGES[what])


def on_dispute(subscription_id, dispute, result=""):
    """The buyer's bank took back a payment of a website plan, or (`result`) that ended: the team is told what Stripe
    says and until when it takes an answer. True when the plan is ours."""
    from .models import Lead

    lead = Lead.objects.filter(paid=True, stripe_subscription_id=subscription_id or "-").first()
    if lead is None:
        return False
    due = (dispute.get("evidence_details") or {}).get("due_by")
    until = f"{datetime.fromtimestamp(due, tz=dt_timezone.utc):%d.%m.%Y %H:%M} UTC" if due else "-"
    _tell(lead, f"itirazı (dispute) sonuçlandı: {result}" if result else "ÖDEMESİNE İTİRAZ (dispute) açıldı",
          f"Tutar: ${(dispute.get('amount') or 0) / 100:.2f}\nSebep: {dispute.get('reason') or '-'}\n"
          + ("" if result else f"Son kanıt tarihi: {until}\nBu planlar için hazır kanıt paketi yok: yapılan işleri ve yazışmaları Stripe'taki itiraza elle ekle.\n")
          + f"Stripe: https://dashboard.stripe.com/disputes/{dispute.get('id')}\n")
    return True
