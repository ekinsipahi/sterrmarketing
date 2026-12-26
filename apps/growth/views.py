"""The purchase: a button, then Stripe, then the account.

There is no order form. A package button posts to order(); we save an unpaid package and open Stripe Checkout,
which asks for the Instagram or TikTok username, the email, the phone and the card, once. The button's form says
which platform (a hidden field: fixed on the Instagram and TikTok pages, set by the switch elsewhere). When the payment is confirmed
(the webhook, or the buyer's return to the success page, whichever comes first) claim() reads the username,
makes the account from that email and gives the package to it. Nobody fills in a form, creates an account,
confirms an email or chooses a password before paying: each of those is a reason people give up on a purchase.

Pressing the button is also how the terms are accepted: the sentence under every button says so, and the
moment, the terms version, the IP and the browser are kept with the package."""
import logging
from datetime import datetime, timedelta, timezone as dt_timezone
from urllib.parse import urlencode, urlsplit

from django.conf import settings
from django.contrib.auth import get_user_model, login
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.html import format_html
from django.utils.http import urlsafe_base64_encode
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from apps.core import guard
from apps.core.ga4 import hashed_user_data
from apps.core.net import client_ip
from apps.pages import site

from . import billing, evidence, linksterr, plan
from .backends import forget_unconfirmed_password
from .constants import DEFAULT_PLATFORM, LAST_DAY, SITE_KEY, TERMS_VERSION, platform_or_default
from .forms import ANYWHERE, HandleForm, usable_handle
from .models import AgencySubscription, Customer, Dispute, StripeEvent
from .notifications import confirm_cancel, confirm_payment, notify_team, payment_notice, remind_renewal
from .ui import UI, ui

logger = logging.getLogger(__name__)

# Package presses an hour from one address (each opens a Stripe page): with the page's script, and without it
# (a bot, or one of the few people without JavaScript). Then the whole site: past FLOOD new unpaid packages
# an hour, far above any real day, the buttons pause for an hour rather than fill the database.
RATE_LIMIT, NO_SCRIPT_LIMIT, FLOOD = 12, 4, 100
SOURCE_FIELDS = ("source_page", "utm_source", "utm_medium", "utm_campaign", "gclid")
ORDERS_KEY = "orders"   # session: the packages this browser started (who may be signed in after paying)


def google_enabled():
    return bool(settings.GOOGLE_OAUTH_CLIENT_ID and settings.GOOGLE_OAUTH_CLIENT_SECRET)


def see_other(url):
    response = redirect(url)
    response.status_code = 303
    return response


def agree_label(code):
    """'By continuing you agree to the terms and the privacy policy', with both linked (new tab)."""
    gu = ui(code)
    link = '<a href="{}" target="_blank" rel="noopener">{}</a>'
    return format_html(gu["agree"], terms=format_html(link, site.PATHS["terms"][code], gu["terms_word"]),
                       privacy=format_html(link, site.PATHS["privacy"][code], gu["privacy_word"]))


def start_path(code, platform=DEFAULT_PLATFORM, **query):
    """'Choose your package' for a platform (TikTok: ?for=tiktok), with more of the query if given."""
    if platform == "tiktok":
        query = {"for": "tiktok", **query}
    return site.START[code] + (f"?{urlencode(query)}" if query else "")


def order_context(request, code, platform=None, chosen=None):
    """What the package buttons need, wherever they are shown (a page's top, the package cards, /start/, the
    dashboard). `platform`: the page sells that platform's packages and its words name it. None: the page sells
    both, and the Instagram/TikTok switch above the buttons starts on `chosen` (Instagram unless said)."""
    gu = ui(code, platform)
    plans = plan.for_page(code, gu)
    for p in plans:
        p["start"] = gu["start_plan"].replace("{name}", p["name"])
    return {
        "gu": gu,
        "platform": platform or platform_or_default(chosen),
        "pick": platform is None,
        "pick_urls": {"instagram": start_path(code), "tiktok": start_path(code, "tiktok")},
        "plans": plans,
        "lowest_price": plan.money(plan.LOWEST),
        "payments": billing.enabled(),
        "order_url": reverse("growth:order"),
        "agree_label": agree_label(code),
        "signed_in": gu["signed_in_as"].replace("{email}", request.user.email) if request.user.is_authenticated else "",
    }


def start(request, lang):
    """'Choose your package': the Instagram/TikTok switch, the three buttons with the notices and the chart beside
    them. Also where a buyer lands after leaving Stripe without paying (?for=tiktok keeps the switch on TikTok)."""
    gu = ui(lang)
    ctx = site.shell(lang, "start")
    ctx.update(order_context(request, lang, chosen=request.GET.get("for")))
    error = request.GET.get("error")
    ctx.update(robots="noindex, follow", canonical_url=settings.SITE_URL + site.START[lang], focused=True,
               canceled=request.GET.get("canceled") == "1",
               order_error={"rate": gu["err_rate"], "payment": gu["err_payment"], "again": gu["err_again"]}.get(error, ""))
    return render(request, "growth/start.html", ctx)


def _came_from(request):
    """The page the button was on, for the package's source (the script sends the landing page when it can)."""
    referer = urlsplit(request.META.get("HTTP_REFERER", ""))
    return referer.path if referer.netloc == request.get_host() else ""


@require_POST
def order(request):
    """A package button: save the unpaid package, then straight to Stripe Checkout."""
    code = request.POST.get("lang")
    if code not in UI:
        raise Http404
    platform = platform_or_default(request.POST.get("platform"))
    back = start_path(code, platform)
    verdict = guard.check(request)
    if verdict == guard.BOT:
        return redirect(back)                    # quietly: nothing saved, no payment page
    if verdict == guard.AGAIN:
        return redirect(start_path(code, platform, error="again"))
    package = plan.PLAN_BY_KEY.get(request.POST.get("plan"))
    if package is None:
        return redirect(back)
    if not billing.enabled():
        return redirect(site.PATHS["contact"][code])
    ip = client_ip(request)
    limit = RATE_LIMIT if guard.pressed(request) else NO_SCRIPT_LIMIT
    if guard.tally(f"order:{ip}") > limit or _flooded():
        return redirect(start_path(code, platform, error="rate"))

    user = request.user if request.user.is_authenticated else None
    fields = {
        "email": user.email if user else "", "location": ANYWHERE,
        "plan": package["key"], "amount": package["price"], "lang": code, "ip": ip,
        # Pressing the button accepts the terms (the sentence under it): when, which version, from which browser.
        "terms_accepted_at": timezone.now(), "terms_version": TERMS_VERSION,
        "user_agent": request.META.get("HTTP_USER_AGENT", "")[:300],
        **{f: request.POST.get(f, "")[:300 if f == "source_page" else 150] for f in SOURCE_FIELDS},
    }
    fields["source_page"] = fields["source_page"] or _came_from(request)[:300]
    # Pressing the same button again (after leaving Stripe without paying) reuses the unpaid package. A
    # different size makes a new one: every Checkout session stays tied to the package it was opened for.
    mine = request.session.get(ORDERS_KEY, [])
    unpaid = AgencySubscription.objects.filter(platform=platform, plan=package["key"], status="pending", started_at=None)
    sub = (unpaid.filter(user=user) if user else unpaid.filter(user=None, pk__in=mine)).first()
    if sub is None:
        # A customer adding a package: Stripe's username field starts with the account they already promote there.
        known = (AgencySubscription.objects.filter(user=user, platform=platform).exclude(handle="")
                 .values_list("handle", flat=True).first() if user else "") or ""
        sub = AgencySubscription.objects.create(user=user, platform=platform, handle=known, **fields)
    else:
        for name, value in fields.items():
            setattr(sub, name, value)
        sub.save()
    request.session[ORDERS_KEY] = ([pk for pk in mine if pk != sub.pk] + [sub.pk])[-10:]
    try:
        return see_other(start_checkout(sub, start_path(code, platform, canceled=1)))
    except Exception:
        logger.exception("Stripe checkout failed for subscription #%s", sub.pk)
        return redirect(start_path(code, platform, error="payment"))


def _flooded():
    """True when the whole site has made FLOOD unpaid packages in the last hour: bots, not buyers."""
    made = AgencySubscription.objects.filter(started_at=None, created_at__gte=timezone.now() - timedelta(hours=1)).count()
    if made >= FLOOD:
        logger.warning("Bot check: %s unpaid packages in the last hour; package buttons paused", made)
        return True
    return False


def start_checkout(sub, cancel_path):
    """Create the Stripe Checkout session for an unpaid package and return its URL."""
    gu = ui(sub.lang, sub.platform)
    success_url = (f"{settings.SITE_URL}{reverse('growth:success')}?lang={sub.lang}&sub={sub.pk}"
                   "&session_id={CHECKOUT_SESSION_ID}")
    customer = (AgencySubscription.objects.filter(user_id=sub.user_id).exclude(stripe_customer_id="")
                .values_list("stripe_customer_id", flat=True).first()) if sub.user_id else ""
    note = (gu["stripe_note"].replace("{policy}", gu["policy"])
            .replace("{terms_url}", settings.SITE_URL + site.PATHS["terms"][sub.lang])
            .replace("{privacy_url}", settings.SITE_URL + site.PATHS["privacy"][sub.lang]))
    session = billing.create_checkout(sub, success_url, settings.SITE_URL + cancel_path, customer=customer or "",
                                      note=note, handle_label=gu["stripe_handle"])
    sub.stripe_checkout_session_id = session.id
    sub.save(update_fields=["stripe_checkout_session_id", "updated_at"])
    return session.url


def claim(sub_id, session):
    """Give a paid package its owner and its Instagram or TikTok account. `session`: the paid Checkout session as a dict.

    A package bought without signing in has no owner: the account is the one with the email typed at
    Stripe, made now if there is none. The username typed at Stripe becomes the package's account; when it
    cannot be one (spaces, a sentence, an emoji) the package stays without it, what was typed is kept in the
    note, and the dashboard asks for it. The phone number typed at Stripe is kept for the team. Runs from the
    webhook and from the success page; whichever comes second finds the work done."""
    details = session.get("customer_details") or {}
    email = (details.get("email") or "").strip().lower()[:150]
    phone = (details.get("phone") or "").replace(" ", "")[:20]
    typed = billing.typed_handle(session)
    handle = usable_handle(typed)
    User = get_user_model()
    with transaction.atomic():
        sub = AgencySubscription.objects.select_for_update().filter(pk=sub_id).first()
        if sub is None:
            return None
        if sub.user_id is None and email:
            user = User.objects.filter(username=email).first()
            # Somebody made that account by hand on the other site (no customer row): it is theirs, not this payment's.
            elsewhere = {"site": ""} if user is not None else {}
            if user is None:
                try:
                    with transaction.atomic():
                        user = User.objects.create_user(username=email, email=email, password=None)
                except IntegrityError:   # the other path made it a moment ago
                    user = User.objects.get(username=email)
            forget_unconfirmed_password(user)   # before the row below: that row says "made here"
            Customer.objects.get_or_create(user=user, defaults={"lang": sub.lang, **elsewhere})
            sub.user = user
        if not sub.email:
            sub.email = email or (sub.user.email if sub.user_id else "")
        if phone and not sub.phone:
            sub.phone = phone
        if handle and sub.started_at is None:
            sub.handle = handle          # what the buyer typed on the payment page wins over our suggestion
        elif typed and not handle and sub.started_at is None:
            sub.handle = ""
            unread = f"Stripe'ta yazılan kullanıcı adı okunamadı: {typed[:120]!r}"
            if unread not in sub.note:
                sub.note = f"{sub.note}\n{unread}".strip()
        sub.save(update_fields=["user", "email", "phone", "handle", "note", "updated_at"])
    return sub


def set_handle(sub, handle):
    """The username given in the dashboard for a paid package that had none: the campaign can open now."""
    sub.handle = handle
    sub.save(update_fields=["handle", "updated_at"])
    notify_team(sub, "handle_added")
    linksterr.ping_soon()
    return sub


class FirstPassword(PasswordResetTokenGenerator):
    """The link in the welcome email. Django's own reset link ends at the next sign-in, and the success page signs the
    buyer in within seconds: this one works until a password is chosen, 3 days at most."""
    key_salt = "apps.growth.views.FirstPassword"

    def _make_hash_value(self, user, timestamp):
        return f"{user.pk}{user.password}{timestamp}{user.email}"


first_password = FirstPassword()


def set_password_link(user, code):
    """Where the owner of an account made at checkout chooses a password."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    return f"{settings.SITE_URL}{reverse('growth:reset_confirm', args=[uid, first_password.make_token(user)])}?lang={code}"


STRIPE_STATUS = {"active": "active", "trialing": "active", "past_due": "past_due", "unpaid": "past_due",
                 "canceled": "canceled", "incomplete_expired": "canceled"}


def sync(stripe_sub, sub_id=None, source="stripe"):
    """Bring our subscription in line with Stripe's. The first time it turns active the team note and the
    customer's welcome go out; a cancel at the period end (from our account page or Stripe's portal:
    `source`) and taking it back are told to the team, and a cancel is confirmed to the customer. A failed
    payment (the campaign pauses) and its recovery are told to both. Any change asks the delivery network to
    bring the campaign in line right away. Returns the subscription (or None)."""
    first_payment, change, payment = False, None, None
    with transaction.atomic():
        qs = AgencySubscription.objects.select_for_update()
        # sub_id comes only from a Checkout session we created; otherwise the Stripe id must already be
        # ours (events of the other sites on this Stripe account are skipped).
        sub = qs.filter(stripe_subscription_id=stripe_sub["id"]).first() or (qs.filter(pk=sub_id).first() if sub_id else None)
        if sub is None:
            return None
        status = STRIPE_STATUS.get(stripe_sub.get("status"))
        was_canceling, was_status, was_end = sub.cancel_at_period_end, sub.status, sub.current_period_end
        sub.stripe_subscription_id = stripe_sub["id"]
        sub.stripe_customer_id = stripe_sub.get("customer") or sub.stripe_customer_id
        sub.current_period_end = billing.period_end(stripe_sub) or sub.current_period_end
        sub.amount = billing.monthly_amount(stripe_sub) or sub.amount
        sub.cancel_at_period_end = billing.canceling(stripe_sub)
        if status:
            if status == "active" and sub.started_at is None:
                sub.started_at, first_payment = timezone.now(), True
            if status == "canceled" and sub.status != "canceled":
                sub.canceled_at = timezone.now()
            sub.status = status
        if sub.status != "canceled" and sub.cancel_at_period_end != was_canceling:
            change = "cancel_requested" if sub.cancel_at_period_end else "resumed"
            sub.cancel_requested_at, sub.cancel_source = None, ""
        if sub.cancel_at_period_end and not sub.cancel_requested_at:
            # Also when we hear of it only once the package has ended: the dispute text must not say "never canceled".
            sub.cancel_requested_at, sub.cancel_source = billing.canceled_on(stripe_sub) or timezone.now(), source
        if was_status == "active" and sub.status == "past_due":
            payment = "payment_failed"
        elif was_status == "past_due" and sub.status == "active":
            payment = "payment_recovered"
        sub.save()
        if first_payment or change or sub.status != was_status or sub.current_period_end != was_end:
            transaction.on_commit(linksterr.ping_soon)  # the campaign opens, renews, pauses or ends now
    if first_payment:
        owner = sub.user
        link = set_password_link(owner, sub.lang) if owner is not None and not owner.has_usable_password() else ""
        team, receipt = notify_team(sub, "paid"), confirm_payment(sub, set_password_link=link)
        sub.notified = bool(team)
        sub.mail_error = "\n".join(f"{who}: {r.error}" for who, r in (("Ekip", team), ("Müşteri", receipt)) if not r)
        sub.save(update_fields=["notified", "mail_error", "updated_at"])
    if change:
        notify_team(sub, change)
        if change == "cancel_requested":
            confirm_cancel(sub)
    if payment:
        notify_team(sub, payment)
        payment_notice(sub, payment)
    return sub


def paid(sub_id, session):
    """A paid Checkout session of ours: the package gets its owner, then follows Stripe's subscription."""
    if session.get("mode") != "subscription" or session.get("payment_status") != "paid" or not session.get("subscription"):
        return None
    claim(sub_id, session)
    return sync(billing.retrieve_subscription(session["subscription"]), sub_id)


def send_reminder(sub):
    """The renewal reminder, once per billing period. The last day has its own email (last_day.py)."""
    if sub.status != "active" or sub.cancel_at_period_end or not sub.current_period_end or sub.reminded_for == sub.current_period_end:
        return False
    if sub.current_period_end - timezone.now() <= LAST_DAY:
        return False
    # Marked before the email leaves: Stripe's notice and our own check can come at the same moment.
    before, mine = sub.reminded_for, AgencySubscription.objects.filter(pk=sub.pk)
    if not mine.exclude(reminded_for=sub.current_period_end).update(reminded_for=sub.current_period_end):
        return False
    if remind_renewal(sub):
        return True
    mine.update(reminded_for=before)
    return False


def _may_sign_in(sub):
    """An account that exists only because of this payment: nobody has ever signed in to it, it has no password
    and nothing else was bought with its address. Only such an account is opened for the buyer on the success page.
    Anybody can type somebody else's address at Stripe: an account that already had an owner, that holds another
    package or a website plan, or that comes from our other site, opens with its password or the emailed link."""
    from apps.pages.models import Lead

    user = sub.user
    return (user is not None and user.is_active and not user.is_staff and user.last_login is None and not user.has_usable_password()
            and Customer.objects.filter(user=user, site=SITE_KEY).exists()
            and not AgencySubscription.every_site.filter(user=user).exclude(pk=sub.pk).exists()
            and not Lead.objects.filter(paid=True, email=user.email).exists())


def success(request):
    code = request.GET.get("lang")
    code = code if code in UI else "en"
    ctx = site.shell(code, "start")
    ctx.update(robots="noindex, nofollow", focused=True)
    sub, purchase = None, None
    sub_id = request.GET.get("sub", "")
    session_id = request.GET.get("session_id", "")
    mine = request.session.get(ORDERS_KEY, [])
    if sub_id.isdigit():
        found = AgencySubscription.objects.filter(pk=int(sub_id)).first()
        # Shown only to who ordered it: this browser, or the signed-in owner.
        if found is not None and (found.pk in mine or (request.user.is_authenticated and found.user_id == request.user.pk)):
            sub = found
    ours = sub is not None and bool(session_id) and session_id == sub.stripe_checkout_session_id
    if sub is not None and session_id and billing.enabled():
        try:
            session = billing.retrieve_checkout(session_id)
            session = session.to_dict() if hasattr(session, "to_dict") else dict(session)
            if not ours:                                    # paid an earlier session (see _earlier_session_sub)
                earlier = _earlier_session_sub(session)
                ours = earlier is not None and earlier.pk == sub.pk
            if ours and session.get("status") == "complete":
                sub = paid(sub.pk, session) or AgencySubscription.objects.get(pk=sub.pk)
        except Exception:
            logger.exception("Could not confirm checkout session")
    is_paid = sub is not None and sub.status == "active"
    gu = ctx["gu"] = ui(code, sub.platform if sub is not None else None)
    if ours and is_paid:
        # The buyer is taken into the account this payment made, on the device they paid from.
        if not request.user.is_authenticated and sub.pk in mine and _may_sign_in(sub):
            login(request, sub.user)
            request.session["growth_signup"] = {"method": "checkout", "language": code}
            request.session[ORDERS_KEY] = mine
        seen = request.session.get("growth_purchases", [])
        if session_id not in seen:
            purchase = {
                "transaction_id": session_id, "value": float(sub.amount), "currency": "USD", "language": code,
                "items": [{"item_id": f"{sub.platform}_{sub.plan}", "item_name": f"{sub.platform_name} {sub.get_plan_display()}",
                           "price": float(sub.amount), "quantity": 1}],
                "user_data": hashed_user_data(sub.email, ""),
            }
            request.session["growth_purchases"] = (seen + [session_id])[-10:]
    text = ""
    if sub is not None:
        words = "pending_text" if not is_paid else "success_text" if sub.handle else "success_text_nohandle"
        text = gu[words].replace("{handle}", sub.handle).replace("{package}", gu[f"plan_{sub.plan}"])
    owner = sub is not None and request.user.is_authenticated and sub.user_id == request.user.pk
    needs_handle = is_paid and not sub.handle
    ctx.update(sub=sub, paid=is_paid, success_text=text, purchase_event=purchase, owner=owner, needs_handle=needs_handle,
               handle_form=HandleForm(ui=gu) if needs_handle and owner else None,
               needs_password=owner and not request.user.has_usable_password(),
               sent_to=gu["success_email"].replace("{email}", sub.email) if is_paid and sub.email else "",
               login_url=f"{reverse('growth:login')}?lang={code}",
               signup_event=request.session.pop("growth_signup", None))
    return render(request, "growth/success.html", ctx)


# --- Stripe webhooks --------------------------------------------------------------

def _earlier_session_sub(obj):
    """The package an EARLIER Checkout session of ours was opened for, or None.

    Opening checkout again stores the new session's id, but the first session stays payable, and a buyer
    can pay it. Other sites share this Stripe account and code like this, so a matching number alone is not
    ours: the session must return to OUR success page and carry the same id, platform and plan (the username
    is typed at Stripe, so it identifies nothing beforehand). A package already tied to another Stripe
    subscription is not rebound (paid twice: the team refunds one)."""
    if not isinstance(obj, dict):
        return None
    meta = obj.get("metadata") or {}
    ref = str(meta.get("subscription_id") or "")
    if not ref.isdigit() or str(obj.get("client_reference_id") or "") != ref:
        return None
    if not str(obj.get("success_url") or "").startswith(f"{settings.SITE_URL}{reverse('growth:success')}?"):
        return None
    sub = AgencySubscription.objects.filter(pk=int(ref), platform=meta.get("platform") or "-",
                                            plan=meta.get("plan") or "-").first()
    if sub is not None and sub.stripe_subscription_id and sub.stripe_subscription_id != obj.get("subscription"):
        logger.error("Subscription #%s already has %s; a second paid session brought %s", sub.pk,
                     sub.stripe_subscription_id, obj.get("subscription"))
        return None
    return sub


def _on_checkout(obj):
    # A website + customer acquisition plan bought on the websites page.
    from apps.pages import webplans
    if (obj.get("metadata") or {}).get("app") == webplans.APP:
        webplans.on_paid(obj)
        return
    # Other sites share this Stripe account and their events arrive here too: only a Checkout session we
    # created is ours.
    sub = AgencySubscription.objects.filter(stripe_checkout_session_id=obj.get("id") or "-").first()
    if sub is None and obj.get("subscription"):
        sub = _earlier_session_sub(obj)
    if sub is not None:
        paid(sub.pk, obj)


def _on_invoice_paid(obj):
    """Every paid invoice moves the period on; a monthly renewal also tells the team."""
    stripe_id = billing.invoice_subscription(obj)
    if not stripe_id:
        return
    was_active = AgencySubscription.objects.filter(stripe_subscription_id=stripe_id, status="active").exists()
    if not AgencySubscription.objects.filter(stripe_subscription_id=stripe_id).exists():
        return   # another site's invoice, or ours before its checkout event: that event brings it in
    sub = sync(billing.retrieve_subscription(stripe_id))
    if sub is not None and was_active and obj.get("billing_reason") == "subscription_cycle":
        notify_team(sub, "renewed", amount=obj.get("amount_paid"))


def _on_invoice_failed(obj):
    stripe_id = billing.invoice_subscription(obj)
    if stripe_id and AgencySubscription.objects.filter(stripe_subscription_id=stripe_id).exists():
        sync(billing.retrieve_subscription(stripe_id))  # Stripe has it as past_due now
    else:
        from apps.pages import webplans
        webplans.on_change(stripe_id, "failed")


def _on_invoice_upcoming(obj):
    """Stripe's renewal notice (Settings → Billing → Subscriptions: upcoming renewal events, 3 days)."""
    stripe_id = billing.invoice_subscription(obj)
    sub = AgencySubscription.objects.filter(stripe_subscription_id=stripe_id).first() if stripe_id else None
    if sub is not None:
        send_reminder(sub)


def _on_subscription(obj):
    """Stripe promises no order for its events and repeats a failed one for days, so the state is asked for and
    not read from the event: an old event must not take a cancel back."""
    before = AgencySubscription.objects.filter(stripe_subscription_id=obj.get("id") or "-").values_list("status", flat=True).first()
    if before is None:
        # A website plan of ours, or another site's subscription on the same Stripe account (then nothing happens).
        from apps.pages import webplans
        webplans.on_change(obj.get("id"))
        return
    sub = sync(billing.retrieve_subscription(obj["id"]))
    if sub is not None and before != "canceled" and sub.status == "canceled":
        notify_team(sub, "canceled")


DISPUTE_RESULTS = {"won": "KAZANILDI (para geri geldi)", "lost": "KAYBEDİLDİ", "warning_closed": "uyarı kapandı",
                   "charge_refunded": "ödeme iade edildi"}


def _dispute_sub(obj):
    """Our package behind a dispute, or None: a website plan (the team hears of it here; there is no evidence pack for
    those), or a dispute of another site on this Stripe account."""
    known = Dispute.objects.filter(dispute_id=obj.get("id"), subscription__site=SITE_KEY).select_related("subscription").first()
    if known is not None:
        return known.subscription
    stripe_sub, customer = billing.dispute_subscription(obj)
    qs = AgencySubscription.objects.exclude(started_at=None)
    sub = qs.filter(stripe_subscription_id=stripe_sub).first() if stripe_sub else None
    if sub is None and stripe_sub:
        from apps.pages import webplans
        if webplans.on_dispute(stripe_sub, obj, DISPUTE_RESULTS.get(obj.get("status"), "")):
            return None
    # The customer alone: a second payment for a package we hold once, or a charge without a subscription.
    return sub or (qs.filter(stripe_customer_id=customer).order_by("-started_at").first() if customer else None)


def _on_dispute(obj):
    sub = _dispute_sub(obj)
    if sub is None:
        return
    due = (obj.get("evidence_details") or {}).get("due_by")
    dispute, opened = Dispute.objects.update_or_create(dispute_id=obj["id"], defaults={
        "subscription": sub, "amount": (obj.get("amount") or 0) / 100, "reason": obj.get("reason") or "",
        "status": obj.get("status") or "", "due_by": datetime.fromtimestamp(due, tz=dt_timezone.utc) if due else None})
    stripe_link = f"https://dashboard.stripe.com/disputes/{dispute.dispute_id}"
    admin_link = f"{settings.SITE_URL}{reverse('admin:growth_agencysubscription_evidence', args=[sub.pk])}"
    if opened:
        linksterr.sync([sub], force=True)  # the latest delivery numbers go into the evidence
        try:
            billing.stage_evidence(dispute.dispute_id, evidence.build(sub))
            dispute.evidence_staged = True
        except Exception as exc:
            logger.exception("Could not stage evidence for %s", dispute.dispute_id)
            dispute.error = str(exc)[:500]
        dispute.save(update_fields=["evidence_staged", "error", "updated_at"])
        staged = ("Kanıtlar Stripe'a TASLAK olarak yüklendi (gönderilmedi). Kontrol et, varsa ekran görüntüsü ekle ve "
                  "Submit'e bas." if dispute.evidence_staged else f"Kanıt Stripe'a yüklenemedi: {dispute.error}")
        due_text = f"{dispute.due_by:%d.%m.%Y %H:%M} UTC" if dispute.due_by else "-"
        notify_team(sub, "dispute", amount=obj.get("amount"), extra=(
            f"Sebep: {dispute.reason or '-'}\nSon kanıt tarihi: {due_text}\n{staged}\n"
            f"Stripe: {stripe_link}\nKanıt paketi (yazdır / PDF): {admin_link}\n"))
    elif obj.get("status") in DISPUTE_RESULTS:
        notify_team(sub, "dispute_closed", amount=obj.get("amount"),
                    extra=f"Sonuç: {DISPUTE_RESULTS[obj['status']]}\nStripe: {stripe_link}\n")


HANDLERS = {
    "charge.dispute.created": _on_dispute,
    "charge.dispute.closed": _on_dispute,
    "checkout.session.completed": _on_checkout,
    "checkout.session.async_payment_succeeded": _on_checkout,
    "invoice.paid": _on_invoice_paid,
    "invoice.payment_failed": _on_invoice_failed,
    "invoice.upcoming": _on_invoice_upcoming,
    "customer.subscription.updated": _on_subscription,
    "customer.subscription.deleted": _on_subscription,
}


@csrf_exempt
@require_POST
def webhook(request):
    if not settings.STRIPE_WEBHOOK_SECRET:
        return HttpResponse("webhook secret not configured", status=503)
    try:
        event = billing.parse_event(request.body, request.headers.get("Stripe-Signature", ""))
    except Exception:
        return HttpResponseBadRequest("invalid signature")
    handler = HANDLERS.get(event.get("type"))
    # Recording the event and handling it commit together: if handling fails, whatever the error, Stripe's retry is
    # processed again instead of being skipped as a duplicate.
    with transaction.atomic():
        _, new = StripeEvent.objects.get_or_create(event_id=f"{SITE_KEY}:{event['id']}", defaults={"type": event["type"]})
        if new and handler:
            handler(event["data"]["object"])
    return HttpResponse("ok" if new else "duplicate")
