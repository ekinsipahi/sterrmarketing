"""Customer accounts: the dashboard of a buyer's packages (numbers, billing, cancel) and website plans, the
buttons that add another service straight from it, sign-in by email and password or Google, and the password
link. Most accounts are made by a payment (views.claim), so nobody has to sign up first. Pages follow the
visitor's language (?lang=, then the session); emails are English."""
import logging
import secrets
from datetime import timedelta, timezone as dt_timezone
from urllib.parse import quote, urlencode

import requests

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import PermissionDenied
from django.core.cache import cache
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import formats, timezone, translation
from django.utils.encoding import force_bytes, force_str
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.core import guard
from apps.core.net import client_ip as _client_ip
from apps.pages import site

from . import activity, billing, linksterr
from .backends import forget_unconfirmed_password
from .ui import UI, ui as ui_for
from .forms import HandleForm, LoginForm, NewPasswordForm, ResetRequestForm
from .constants import PROFILE_URL
from .models import AgencySubscription, Customer
from .notifications import send_password_reset
from .plan import count
from .views import first_password, google_enabled, order_context, see_other, set_handle, start_checkout, sync

logger = logging.getLogger(__name__)
TRIES, TRIES_WINDOW = 10, 60 * 60
# The bot check on signing in and on the reset email (apps/core/guard.py): tries an hour for one email
# address, whatever address they come from, and reset emails an hour to one account.
EMAIL_TRIES, RESET_EMAILS = 10, 3
LOGIN_FAST = 0.5     # seconds: a password manager fills quickly, a script quicker still


def _lang(request):
    code = request.GET.get("lang") or request.POST.get("lang")
    if code not in UI:
        code = request.session.get("growth_lang")
    if code not in UI and request.user.is_authenticated and hasattr(request.user, "customer"):
        code = request.user.customer.lang
    code = code if code in UI else "en"
    request.session["growth_lang"] = code
    return code


def _limited(request, what):
    key = f"growth-{what}:{_client_ip(request)}"
    if cache.get(key, 0) >= TRIES:
        return True
    cache.set(key, cache.get(key, 0) + 1, TRIES_WINDOW)
    return False


def _ctx(request, code, mode, **extra):
    ctx = site.shell(code, "account")
    ctx.update({
        "mode": mode, "robots": "noindex, nofollow",
        "google": google_enabled(), "google_failed": request.GET.get("google") == "failed",
    })
    ctx.update(extra)
    return ctx


def _next(request, code):
    nxt = request.POST.get("next") or request.GET.get("next") or ""
    if nxt and url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        return nxt
    return f"{reverse('growth:account')}?lang={code}"


def _dashboard_page(request, code, status=200, **extra):
    customer, _ = Customer.objects.get_or_create(user=request.user, defaults={"lang": code})
    flags = {k: request.GET.get(k) for k in ("error", "reset", "resumed", "handle")}
    ctx = _ctx(request, code, "dashboard", **_dashboard(request.user, code), customer=customer, flags=flags,
               owner_email=request.user.email, signup_event=request.session.pop("growth_signup", None),
               needs_password=not request.user.has_usable_password(), password_url=reverse("growth:set_password"),
               **_add_a_service(request, code))
    ctx.update(extra)
    return render(request, "growth/account.html", ctx, status=status)


def _add_a_service(request, code):
    """The buttons that open the payment page for another package or a website plan, from the dashboard."""
    from apps.pages import webplans

    ctx = order_context(request, code)
    ctx.update(web_plans=webplans.for_page(code), web_pays_online=webplans.pays_online(code), web_vat=code == "tr",
               web_checkout=reverse("pages:plan_checkout"), account_path=f"{reverse('growth:account')}?lang={code}")
    return ctx


def account(request):
    code = _lang(request)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('growth:login')}?lang={code}")
    activity.record(request, request.user, "dashboard")
    return _dashboard_page(request, code)


@require_POST
def handle(request, sub_id):
    """The Instagram or TikTok username of a paid package that has none (what was typed at Stripe could not be read).
    It can be given once; after that the team changes it, so a running campaign is never moved by accident."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('growth:login')}?lang={code}")
    sub = AgencySubscription.objects.filter(pk=sub_id, user=request.user, handle="").exclude(started_at=None).first()
    if sub is None:
        return redirect(f"{reverse('growth:account')}?lang={code}")
    form = HandleForm(request.POST, ui=ui_for(code, sub.platform))
    if not form.is_valid():
        return _dashboard_page(request, code, status=400, handle_failed=sub.pk, handle_form=form)
    set_handle(sub, form.cleaned_data["handle"])
    return redirect(f"{reverse('growth:account')}?lang={code}&handle=1")


@never_cache
@staff_member_required
def view_as(request, user_id):
    """Staff: a customer's dashboard exactly as they see it, read-only. Nobody signs in as the
    customer: there are no buttons, and the visit is not recorded as the customer's activity."""
    if not request.user.has_perm("growth.view_agencysubscription"):
        raise PermissionDenied
    owner = get_object_or_404(get_user_model(), pk=user_id)
    customer = Customer.objects.filter(user=owner).first()
    code = request.GET.get("lang")
    if code not in UI:
        code = customer.lang if customer and customer.lang in UI else "en"
    return render(request, "growth/account.html", _ctx(request, code, "dashboard", **_dashboard(owner, code, readonly=True),
                                                       customer=customer, flags={}, payments=False, owner_email=owner.email,
                                                       readonly=True, plans=[], web_plans=[],
                                                       admin_back=reverse("admin:growth_customer_changelist")))


def _dashboard(owner, code, readonly=False):
    """The dashboard's subscriptions and totals for `owner`. readonly: no actions offered. Each package carries
    the words of its own platform ("ui"); the page's own words name both."""
    ui = ui_for(code)
    subs = []
    actions = billing.enabled() and not readonly
    manages = billing.connected() and not readonly
    with translation.override(code):
        def day(value):
            return formats.date_format(value, "DATE_FORMAT")

        mine = list(AgencySubscription.objects.filter(user=owner).exclude(status="canceled", started_at__isnull=True))
        linksterr.sync([s for s in mine if s.started_at])  # Linksterr's numbers, fetched at most every 10 minutes
        today = timezone.now().astimezone(dt_timezone.utc).date()  # Linksterr counts UTC days
        for s in AgencySubscription.objects.filter(pk__in=[s.pk for s in mine]).prefetch_related("stats"):
            sui = ui_for(code, s.platform)
            daily = s.daily()
            visits = any(d["visits"] is not None for d in daily)
            since = (s.current_period_end - timedelta(days=30)).date() if s.current_period_end else None
            month = [d for d in daily if since is None or d["date"] > since]
            renews = ""
            if s.current_period_end and s.status in ("active", "past_due"):
                renews = ui["acc_ends" if s.cancel_at_period_end else "acc_renews"].replace("{date}", day(s.current_period_end))
            days = [{"label": ui["acc_today"] if d["date"] == today else formats.date_format(d["date"], "j F"),
                     "gained": f"+{count(d['followers'], code)}" if d["followers"] is not None else "–",
                     "visits": count(d["visits"], code) if d["visits"] is not None else "–"} for d in reversed(daily)]
            now = next((d for d in daily if d["date"] == today), None)
            subs.append({
                "s": s, "ui": sui, "status": ui[f"st_{s.status}"], "amount": f"${s.amount:.2f}", "name": ui[f"plan_{s.plan}"],
                "started": ui["acc_ordered"].replace("{date}", day(s.started_at or s.created_at)),
                "renews": renews,
                # Only what Linksterr measured: new followers and profile visits (no likes or comments).
                "today": [(f"+{count(now['followers'] or 0, code)}" if now else "–", ui["acc_gained"])]
                         + ([(count(now["visits"] or 0, code) if now else "–", ui["acc_visits"])] if visits else []) if daily else [],
                "tiles": [(count(sum(d["followers"] or 0 for d in month), code), ui["acc_gained"])]
                         + ([(count(sum(d["visits"] or 0 for d in month), code), ui["acc_visits"])] if visits else []) if daily else [],
                "visits": visits,
                "countries": _countries(month, code),
                "projection": _projection(s, sui, code),
                "proof": _proof(s, sui, code),
                "days": days[:14], "more_days": days[14:],
                "now": ui["acc_now"].replace("{count}", count(s.current_followers, code)) if s.current_followers is not None else "",
                "updated": ui["acc_updated"].replace("{date}", formats.date_format(s.stats_at, "DATETIME_FORMAT")) if s.stats_at else "",
                "bars": _bars(daily),
                # Paid, but the username typed at Stripe could not be read: the dashboard asks for it.
                "needs_handle": not s.handle and s.started_at is not None and s.status != "canceled",
                "can_pay": actions and s.status == "pending",
                "can_manage": manages and bool(s.stripe_customer_id),
                "can_cancel": manages and _cancelable(s) and not s.cancel_at_period_end,
                "can_resume": manages and _cancelable(s) and s.cancel_at_period_end,
            })
    summary = []
    live = [item["s"] for item in subs if item["s"].started_at]
    if live:
        counted = [s for s in live if s.current_followers is not None]
        latest = max(counted, key=lambda s: s.stats_at, default=None)
        visits = sum(d["visits"] or 0 for s in live for d in s.daily())
        summary = [
            (count(sum(s.gained or 0 for s in live), code), ui["acc_sum_gained"]),
            (count(visits, code), ui["acc_sum_visits"]),
        ]
        # "Your followers now" is one account's count: with two accounts (an Instagram and a TikTok) each package
        # shows its own instead, and the top keeps the two numbers that do add up.
        if len({(s.platform, s.handle) for s in counted}) <= 1:
            summary.append((count(latest.current_followers, code) if latest else "–", ui["acc_sum_now"]))
    return {"subs": subs, "summary": summary, "web": _website_plans(owner, ui, code), "handle_form": HandleForm(ui=ui)}


def _website_plans(owner, ui, code):
    """The website plans paid with this account's email (bought from the dashboard, or on the websites page)."""
    from apps.pages.content import PAGES
    from apps.pages.models import Lead

    names = PAGES[code]["websites"]["plans"]
    with translation.override(code):
        return [{"name": names[lead.plan]["name"] if lead.plan in names else lead.plan, "amount": lead.amount.split(" /")[0],
                 "since": ui["acc_web_since"].replace("{date}", formats.date_format(lead.created_at, "DATE_FORMAT"))}
                for lead in Lead.objects.filter(paid=True, email=owner.email).order_by("created_at")] if owner.email else []


def _projection(s, ui, code):
    """'Next 30 days at today's pace: on average about N new followers (low–high)' from Linksterr."""
    p = s.projection
    if s.status != "active" or not p or not p.get("new_followers"):
        return ""
    return (ui["acc_projection"].replace("{count}", count(p["new_followers"], code))
            .replace("{low}", count(p["low"], code)).replace("{high}", count(p["high"], code)))


def _proof(s, ui, code):
    """Large accounts: visitors who typed their username after following, each account checked to exist."""
    names = [r for r in (s.shared_usernames or []) if r.get("status") == "exists"]
    if not names:
        return None
    url = PROFILE_URL.get(s.platform)
    return {"title": ui["acc_proof"], "note": ui["acc_proof_note"].replace("{count}", count(len(names), code)),
            "names": [{"handle": r["handle"], "url": url.format(r["handle"]) if url else "", "date": r["date"],
                       "country": r["country"]} for r in names]}


def _countries(month, code="en", top=5):
    """Where this month's profile visits came from: the top countries with their share.
    Turkish writes the sign first: %41, not 41%."""
    totals = {}
    for d in month:
        for cc, numbers in d["countries"].items():
            totals[cc] = totals.get(cc, 0) + (numbers.get("visits") or 0)
    total = sum(totals.values())
    ranked = sorted(((v, cc) for cc, v in totals.items() if v), reverse=True)[:top]
    def pct(n):
        return f"%{n}" if code == "tr" else f"{n}%"

    return [{"code": cc, "share": pct(round(v * 100 / total)) if v * 100 >= total / 2 else "<" + pct(1)}
            for v, cc in ranked] if total else []


def _bars(daily, days=30, width=320, height=72):
    """SVG bars for new followers per day, the last `days` days with a reading."""
    rows = [(d["date"], d["followers"] or 0) for d in daily][-days:]
    if not rows:
        return []
    top, slot = max(max(g for _, g in rows), 1), width / days
    return [{"x": f"{i * slot + 1:.1f}", "w": f"{max(slot - 2, 1):.1f}", "h": f"{max(g / top * (height - 2), 1 if g else 0):.1f}",
             "y": f"{height - max(g / top * (height - 2), 1 if g else 0):.1f}", "title": f"{d:%d.%m}: +{g}"}
            for i, (d, g) in enumerate(rows)]


def login_view(request):
    code = _lang(request)
    gu = ui_for(code)
    form = LoginForm(request.POST or None, ui=gu)
    if request.method == "POST" and form.is_valid():
        if guard.check(request, fast=LOGIN_FAST) != guard.OK:
            form.add_error(None, gu["err_again"])
        elif _limited(request, "login") or guard.tally(f"login:{form.cleaned_data['email']}") > EMAIL_TRIES:
            form.add_error(None, gu["err_rate"])
        else:
            user = authenticate(request, username=form.cleaned_data["email"], password=form.cleaned_data["password"])
            if user is None:
                form.add_error(None, gu["login_error"])
            else:
                login(request, user)
                request.session["growth_login"] = True
                return redirect(_next(request, code))
    return render(request, "growth/account.html", _ctx(request, code, "login", form=form, next=request.GET.get("next", "")),
                  status=400 if form.errors else 200)


@require_POST
def logout_view(request):
    code = _lang(request)
    logout(request)
    return redirect(site.PATHS["home"][code])


@require_POST
def pay(request, sub_id):
    """'Start now' for a subscription saved earlier (e.g. after a canceled checkout)."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('growth:login')}?lang={code}")
    sub = AgencySubscription.objects.filter(pk=sub_id, user=request.user, status="pending").first()
    if sub is None or not billing.enabled():
        return redirect(f"{reverse('growth:account')}?lang={code}")
    try:
        return see_other(start_checkout(sub, f"{reverse('growth:account')}?lang={code}"))
    except Exception:
        logger.exception("Stripe checkout failed for subscription #%s", sub.pk)
        return redirect(f"{reverse('growth:account')}?lang={code}&error=payment")


def _cancelable(sub):
    return bool(sub.stripe_subscription_id) and sub.status in ("active", "past_due") and billing.connected()


def cancel(request, sub_id):
    """Cancel the renewal from the dashboard: GET asks to confirm, POST cancels at the end
    of the paid period."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('growth:login')}?lang={code}&next={quote(request.get_full_path())}")
    sub = AgencySubscription.objects.filter(pk=sub_id, user=request.user).first()
    if sub is None:
        return render(request, "growth/account.html", _ctx(request, code, "cancel", invalid=True))
    gu = ui_for(code)
    if request.method == "GET":
        activity.record(request, request.user, "cancel_page")
    done, error = sub.cancel_at_period_end or sub.status == "canceled", False
    if not done and not _cancelable(sub):
        return redirect(f"{reverse('growth:account')}?lang={code}")
    if request.method == "POST" and not done:
        try:
            sub = sync(billing.set_cancel(sub.stripe_subscription_id, True), sub.pk, source="account") or sub
            done = True
        except Exception:
            logger.exception("Stripe cancel failed for subscription #%s", sub.pk)
            error = True
    with translation.override(code):
        date = formats.date_format(sub.current_period_end, "DATE_FORMAT") if sub.current_period_end else ""
    fill = {"{package}": gu[f"plan_{sub.plan}"], "{handle}": sub.handle, "{date}": date}
    text = gu["cancel_done" if done else "cancel_text"]
    for key, value in fill.items():
        text = text.replace(key, value)
    return render(request, "growth/account.html", _ctx(request, code, "cancel", sub=sub, done=done, error=error,
                                                       cancel_text=text, plan_name=gu[f"plan_{sub.plan}"]))


@require_POST
def resume(request, sub_id):
    """Take back a cancel before the period ends: the subscription renews again."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('growth:login')}?lang={code}")
    back = f"{reverse('growth:account')}?lang={code}"
    sub = AgencySubscription.objects.filter(pk=sub_id, user=request.user, cancel_at_period_end=True).first()
    if sub is None or not _cancelable(sub):
        return redirect(back)
    try:
        sync(billing.set_cancel(sub.stripe_subscription_id, False), sub.pk, source="account")
    except Exception:
        logger.exception("Stripe resume failed for subscription #%s", sub.pk)
        return redirect(f"{back}&error=payment")
    return redirect(f"{back}&resumed=1")


def stripe_customer(user):
    """The Stripe customer of an account: the one its packages were paid with, else its website plan's."""
    from apps.pages.models import Lead

    return (AgencySubscription.objects.filter(user=user).exclude(stripe_customer_id="").values_list("stripe_customer_id", flat=True).first()
            or Lead.objects.filter(paid=True, email=user.email).exclude(stripe_customer_id="")
            .values_list("stripe_customer_id", flat=True).first() or "")


@require_POST
def billing_portal(request):
    """Stripe's customer portal: card, invoices, cancel."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('growth:login')}?lang={code}")
    customer = stripe_customer(request.user)
    back = f"{settings.SITE_URL}{reverse('growth:account')}?lang={code}"
    if not customer or not billing.connected():
        return redirect(back)
    try:
        response = redirect(billing.portal_url(customer, back, code))
        response.status_code = 303
        return response
    except Exception:
        logger.exception("Stripe portal failed for %s", request.user.pk)
        return redirect(f"{back}&error=payment")


def reset_request(request):
    code = _lang(request)
    gu = ui_for(code)
    form = ResetRequestForm(request.POST or None, ui=gu)
    sent = False
    if request.method == "POST" and form.is_valid():
        verdict = guard.check(request)
        if verdict == guard.AGAIN:
            form.add_error(None, gu["err_again"])
        else:
            email = form.cleaned_data["email"]
            if (verdict == guard.OK and not _limited(request, "reset")
                    and guard.tally(f"reset:{email}") <= RESET_EMAILS):
                user = get_user_model().objects.filter(username=email, is_active=True).first()
                if user is not None:
                    uid = urlsafe_base64_encode(force_bytes(user.pk))
                    link = settings.SITE_URL + reverse("growth:reset_confirm", args=[uid, default_token_generator.make_token(user)])
                    send_password_reset(user.email, f"{link}?lang={code}")
            sent = True  # the same answer whether or not the email has an account, or a bot asked
    return render(request, "growth/account.html", _ctx(request, code, "reset", form=form, sent=sent))


def reset_confirm(request, uidb64, token):
    code = _lang(request)
    gu = ui_for(code)
    try:
        user = get_user_model().objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (ValueError, TypeError, OverflowError, get_user_model().DoesNotExist):
        user = None
    if user is None or not (default_token_generator.check_token(user, token) or first_password.check_token(user, token)):
        return render(request, "growth/account.html", _ctx(request, code, "reset", form=ResetRequestForm(ui=gu), invalid=True))
    form = NewPasswordForm(request.POST or None, ui=gu)
    if request.method == "POST" and form.is_valid():
        user.set_password(form.cleaned_data["password"])
        user.save()
        Customer.objects.update_or_create(user=user, defaults={"email_verified": True},   # the link came through their inbox
                                          create_defaults={"email_verified": True, "lang": code})
        login(request, user)
        return redirect(f"{reverse('growth:account')}?lang={code}&reset=1")
    return render(request, "growth/account.html", _ctx(request, code, "reset_confirm", form=form))


def set_password(request):
    """The owner of an account made at checkout chooses a password here, signed in from the success page.
    An account that already has a password changes it by the emailed link instead."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('growth:login')}?lang={code}")
    if request.user.has_usable_password():
        return redirect(f"{reverse('growth:reset')}?lang={code}")
    form = NewPasswordForm(request.POST or None, ui=ui_for(code))
    if request.method == "POST" and form.is_valid():
        request.user.set_password(form.cleaned_data["password"])
        request.user.save()
        login(request, request.user)  # keeps this session
        return redirect(f"{reverse('growth:account')}?lang={code}&reset=1")
    return render(request, "growth/account.html", _ctx(request, code, "set_password", form=form),
                  status=400 if form.errors else 200)


# --- Sign in with Google (OpenID Connect, authorization code flow) -----------------

GOOGLE_AUTH = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO = "https://openidconnect.googleapis.com/v1/userinfo"


def _google_redirect_uri(request):
    return request.build_absolute_uri(reverse("growth:google_complete"))


def google_start(request):
    code = _lang(request)
    if not google_enabled():
        return redirect(f"{reverse('growth:login')}?lang={code}")
    state = secrets.token_urlsafe(24)
    request.session["google_oauth"] = {"state": state, "next": _next(request, code), "lang": code}
    params = {"client_id": settings.GOOGLE_OAUTH_CLIENT_ID, "redirect_uri": _google_redirect_uri(request),
              "response_type": "code", "scope": "openid email profile", "state": state, "prompt": "select_account"}
    return redirect(f"{GOOGLE_AUTH}?{urlencode(params)}")


def google_complete(request):
    flow = request.session.pop("google_oauth", None) or {}
    code = flow.get("lang") if flow.get("lang") in UI else _lang(request)
    failed = f"{reverse('growth:login')}?lang={code}&google=failed"
    if request.GET.get("error") and flow.get("next"):  # canceled on Google's screen: back where they were
        return redirect(flow["next"])
    if not flow or request.GET.get("state") != flow.get("state") or not request.GET.get("code"):
        return redirect(failed)
    try:
        token = requests.post(GOOGLE_TOKEN, timeout=10, data={
            "code": request.GET["code"], "client_id": settings.GOOGLE_OAUTH_CLIENT_ID,
            "client_secret": settings.GOOGLE_OAUTH_CLIENT_SECRET, "redirect_uri": _google_redirect_uri(request),
            "grant_type": "authorization_code"}).json()
        info = requests.get(GOOGLE_USERINFO, timeout=10,
                            headers={"Authorization": f"Bearer {token['access_token']}"}).json()
    except (requests.RequestException, KeyError, ValueError):
        logger.exception("Google sign-in failed")
        return redirect(failed)
    email = (info.get("email") or "").strip().lower()
    if not email or not info.get("email_verified") or len(email) > 150:
        return redirect(failed)
    User = get_user_model()
    user = User.objects.filter(username=email).first()
    if user is None:
        user = User.objects.create_user(username=email, email=email, password=None,
                                        first_name=(info.get("given_name") or "")[:150], last_name=(info.get("family_name") or "")[:150])
        request.session["growth_signup"] = {"method": "google", "language": code}
    if not user.is_active:
        return redirect(failed)
    forget_unconfirmed_password(user)
    customer, _ = Customer.objects.get_or_create(user=user, defaults={"lang": code})
    if not customer.email_verified:  # Google has verified the address
        customer.email_verified = True
        customer.save(update_fields=["email_verified"])
    login(request, user)
    return redirect(flow.get("next") or f"{reverse('growth:account')}?lang={code}")
