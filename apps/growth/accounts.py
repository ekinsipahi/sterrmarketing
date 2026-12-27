"""Customer accounts: opening one (an address, a password, the code that confirms the address), signing in by email and
password or Google, the dashboard of a customer's packages (numbers, billing, cancel) and website plans with the buttons
that add another service, and the password link. Nobody gets to a payment page without an account (purchase.py): what a
visitor chose waits in the session, and whichever way they get into an account here goes on with it (_go_on). Pages
follow the visitor's language (?lang=, then the session); emails are English, except the two of the sign-up page."""
import logging
import secrets
from datetime import timedelta, timezone as dt_timezone
from urllib.parse import urlencode

import requests

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model, login, logout
from django.contrib.auth.hashers import make_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import PermissionDenied
from django.contrib.admin.views.decorators import staff_member_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import formats, timezone, translation
from django.utils.encoding import force_str
from django.utils.http import url_has_allowed_host_and_scheme, urlsafe_base64_decode
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from apps.core import guard, turnstile
from apps.core.net import visitor
from apps.pages import site

from . import activity, billing, codes, limits, linksterr, purchase
from .backends import forget_unconfirmed_password
from .ui import UI, ui as ui_for
from .forms import CodeForm, HandleForm, LoginForm, NewPasswordForm, ResetRequestForm, SignupForm
from .constants import PROFILE_URL
from .models import AgencySubscription, Customer
from .notifications import send_password_reset
from .plan import count
from .purchase import account_path, see_other
from .views import agree_label, first_password, google_enabled, order_context, pressed_too_often, set_handle, sync

logger = logging.getLogger(__name__)
FILL_FAST = 0.5     # seconds: a password manager fills quickly, a script quicker still


def _lang(request):
    code = request.GET.get("lang") or request.POST.get("lang")
    if code not in UI:
        code = request.session.get("growth_lang")
    if code not in UI and request.user.is_authenticated and hasattr(request.user, "customer"):
        code = request.user.customer.lang
    code = code if code in UI else "en"
    request.session["growth_lang"] = code
    return code


# The pages on the way into an account: title, lead and button (keys of ui).
ENTRANCE = {"signup": ("signup_title", "signup_lead", "signup_submit"), "code": ("code_title", "code_lead", "code_submit"),
            "login": ("login_title", "login_lead", "login_submit"), "reset": ("reset_title", "reset_lead", "reset_submit"),
            "reset_confirm": ("set_password_title", "set_password_lead", "reset_save"),
            "set_password": ("set_password_title", "set_password_lead", "reset_save")}


def _ctx(request, code, mode, **extra):
    ctx, gu = site.shell(code, "account"), ui_for(code)
    if mode in ENTRANCE:
        title, lead, button = ENTRANCE[mode]
        ctx.update(entrance_title=gu[title], entrance_lead=gu[lead], entrance_button=gu[button])
        # Changing the language keeps the visitor on the page.
        query = request.GET.copy()
        query["lang"] = ctx["switch"]["code"]
        ctx["switch"]["url"] = f"{request.path}?{query.urlencode()}"
    ctx.update({
        "mode": mode, "robots": "noindex, nofollow",
        "google": google_enabled(), "google_failed": request.GET.get("google") == "failed",
    })
    ctx.update(extra)
    return ctx


def _asked_next(request):
    """Where a page of ours sent the visitor to sign in and come back (?next=), or "" when nobody did."""
    nxt = request.POST.get("next") or request.GET.get("next") or ""
    safe = url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}, require_https=request.is_secure())
    return nxt if nxt and safe else ""


def _to_login(code, nxt=""):
    """Sign in first, then back to where they were going (the dashboard unless said), whatever was chosen earlier."""
    return redirect(account_path("login", code, next=nxt or account_path("account", code)))


def _sign_in(request, user):
    """Sign in without losing what was chosen: Django empties the session when somebody else was signed in."""
    choice = purchase.kept(request)
    login(request, user)
    codes.forget(request)
    if choice:
        request.session[purchase.KEY] = choice


def _go_on(request, code, nxt="", **query):
    """After getting into an account: where they were going, else on with what they chose, else the dashboard."""
    if nxt:
        return redirect(nxt)
    if purchase.kept(request):
        return purchase.go_on(request, code)
    return redirect(purchase.left_for(request) or account_path("account", code, **query))


def _dashboard_page(request, code, status=200, **extra):
    customer, _ = Customer.objects.get_or_create(user=request.user, defaults={"lang": code})
    flags = {k: request.GET.get(k) for k in ("reset", "resumed", "handle", "canceled")}
    ctx = _ctx(request, code, "dashboard", **_dashboard(request.user, code), customer=customer, flags=flags,
               buy_error=purchase.error_note(request, ui_for(code)),
               owner_email=request.user.email, signup_event=request.session.pop("growth_signup", None),
               needs_password=not request.user.has_usable_password(), password_url=reverse("growth:set_password"),
               **_add_a_service(request, code))
    ctx.update(extra)
    return render(request, "growth/account.html", ctx, status=status)


def _add_a_service(request, code):
    """The buttons that lead to the payment page for another package or a website plan, from the dashboard."""
    from apps.pages import webplans

    ctx = order_context(request, code)
    ctx.update(web_plans=webplans.for_page(code), web_pays_online=webplans.pays_online(code), web_vat=code == "tr",
               web_checkout=reverse("pages:plan_checkout"), account_path=f"{reverse('growth:account')}?lang={code}")
    return ctx


def account(request):
    code = _lang(request)
    if not request.user.is_authenticated:
        return _to_login(code)
    activity.record(request, request.user, "dashboard")
    return _dashboard_page(request, code)


@require_POST
def handle(request, sub_id):
    """The Instagram or TikTok username of a paid package that has none (what was typed at Stripe could not be read).
    It can be given once; after that the team changes it, so a running campaign is never moved by accident."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return _to_login(code)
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
                "started": ui["acc_ordered"].replace("{date}", day(s.started_at)) if s.started_at else "",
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
                "can_manage": manages and s.started_at is not None and bool(s.stripe_customer_id),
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


# --- opening an account ---------------------------------------------------------------------------------------------

# What stops a sign-up, a code or a sign-in (guard.check, codes.py) → the words for it. An email of ours that can't be sent
# also shows the other ways.
ERRORS = {guard.BOT: "err_again", guard.AGAIN: "err_again", guard.LATER: "err_later", guard.COOKIES: "err_cookies", "rate": "err_rate", "codes": "err_codes",
          "mail": "err_mail", codes.NO_MAIL: "err_mail", "address": "err_address", "code": "err_code", "code_tries": "err_code_tries",
          "code_old": "err_code_old"}
AT_THE_FIELD = {"address": "email", "code": "code", "code_tries": "code", "code_old": "code"}


def _entrance(request, code, mode, form, error="", **extra):
    """A page on the way into an account: its form, what stopped it and what the visitor chose before."""
    if form.is_bound and AT_THE_FIELD.get(error) in form.fields:
        form.add_error(AT_THE_FIELD[error], ui_for(code)[ERRORS[error]])
        error = ""
    choice = purchase.kept(request) if mode in ("signup", "code", "login") and not _asked_next(request) else None
    if choice:
        extra["choice"] = purchase.shown(choice, code)
        if mode != "code":
            extra["entrance_lead"] = ui_for(code)["signup_lead_choice"]
    failed = request.method == "POST" and (form.errors or error)
    return render(request, "growth/account.html", _ctx(
        request, code, mode, form=form, next=_asked_next(request), agree_label=agree_label(code),
        entrance_error=ui_for(code)[ERRORS[error]] if error else "", other_ways=error in ("mail", codes.NO_MAIL),
        to_whatsapp=error in purchase.ERRORS_TO_WHATSAPP, **extra), status=400 if failed else 200)


@guard.asks_again
@never_cache
def signup(request):
    """Open an account: Google, or an address and a password. With what was chosen on the page before, or without."""
    code = _lang(request)
    if request.user.is_authenticated:
        return _go_on(request, code)
    form = SignupForm(request.POST or None, ui=ui_for(code))
    if request.method != "POST" or not form.is_valid():
        return _entrance(request, code, "signup", form)
    error = guard.check(request, turnstile.SIGNUP, fast=FILL_FAST, strict=True)
    if error == guard.OK:
        # Hashed for every address, known or not: the time it takes must not tell them apart either.
        email, password = form.cleaned_data["email"], make_password(form.cleaned_data["password"])
        user = codes.new_account(email, password, code) if not settings.VERIFY_EMAIL and codes.unclaimed(email) else None
        error = codes.start(request, email, password, code) if user is None else ""
        if error == codes.NO_MAIL:
            user = codes.open_without_code(request, email, password, code)
        if user is not None:
            _sign_in(request, user)
            return _signed_up(request, code)
    if error:
        return _entrance(request, code, "signup", form, error)
    return see_other(account_path("signup_code", code))


@guard.asks_again
@never_cache
def signup_code(request):
    """The six digits from the email. The second button sends new ones."""
    code = _lang(request)
    if codes.waiting(request) is None:
        return _go_on(request, code) if request.user.is_authenticated else redirect(account_path("signup", code))
    again = request.method == "POST" and "again" in request.POST
    form = CodeForm(request.POST if request.method == "POST" and not again else None, ui=ui_for(code))
    if request.method != "POST" or not (again or form.is_valid()):
        error = request.GET.get("error") if request.method == "GET" else ""
        return _code_page(request, code, form, error if error in ERRORS else "")
    error = guard.check(request, turnstile.CODE, fast=FILL_FAST, strict=True)
    if error != guard.OK:
        return _code_page(request, code, form, error)
    if again:
        error = codes.again(request)
        return _code_page(request, code, form, error) if error else see_other(account_path("signup_code", code, sent=1))
    error = codes.check(request, form.cleaned_data["code"])
    if error:
        return _code_page(request, code, form, error)
    new = not request.user.is_authenticated
    user = codes.confirm(request)
    if user is None:
        return redirect(account_path("signup", code))
    if new:
        _sign_in(request, user)
        return _signed_up(request, code)
    return _go_on(request, code)


def _code_page(request, code, form, error=""):
    item, own = codes.waiting(request), request.user.is_authenticated
    lead = ui_for(code)["code_lead_own" if own else "code_lead"].replace("{email}", item["email"])
    return _entrance(request, code, "code", form, error, own_address=own, entrance_lead=lead if item["code"] else "",   # "": nothing was sent
                     sent_again=request.method == "GET" and request.GET.get("sent") == "1")


def _signed_up(request, code):
    request.session["growth_signup"] = {"method": "email", "language": code}
    return _go_on(request, code)


# --- signing in -----------------------------------------------------------------------------------------------------

@guard.asks_again
@never_cache
def login_view(request):
    code = _lang(request)
    if request.method == "GET" and request.user.is_authenticated:       # back from Stripe, or an old link
        return _go_on(request, code, _asked_next(request))
    form = LoginForm(request.POST or None, ui=ui_for(code))
    error = ""
    if request.method == "POST" and form.is_valid():
        error = guard.check(request, turnstile.LOGIN, fast=FILL_FAST)
        if error == guard.OK:
            email = form.cleaned_data["email"]
            if (guard.tally(f"login:visitor:{visitor(request)}") > limits.SIGN_INS_PER_VISITOR_AN_HOUR
                    or guard.tally(f"login:{email}") > limits.SIGN_INS_PER_EMAIL_AN_HOUR):
                error = "rate"
            else:
                user = authenticate(request, username=email, password=form.cleaned_data["password"])
                if user is not None:
                    _sign_in(request, user)
                    request.session["growth_login"] = True
                    return _go_on(request, code, _asked_next(request))
                form.add_error(None, ui_for(code)["login_error"])
                error = ""
    return _entrance(request, code, "login", form, error)


@require_POST
def logout_view(request):
    code = _lang(request)
    logout(request)
    return redirect(site.PATHS["home"][code])


@guard.asks_again
@require_POST
def pay(request, sub_id):
    """'Start now' for a package that was saved and not paid (e.g. after leaving Stripe)."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return _to_login(code)
    sub = AgencySubscription.objects.filter(pk=sub_id, user=request.user, status="pending", started_at=None).first()
    if sub is None or not billing.enabled():
        return redirect(account_path("account", code))
    verdict = guard.check(request, turnstile.BUY, strict=True)
    if verdict != guard.OK:
        return redirect(account_path("account", code, error=guard.AGAIN if verdict == guard.BOT else verdict))
    if pressed_too_often(request):
        return redirect(account_path("account", code, error="rate"))
    purchase.keep(request, "package", sub.plan, code, platform=sub.platform, sub=sub)
    return purchase.go_on(request, code)


def _cancelable(sub):
    return bool(sub.stripe_subscription_id) and sub.status in ("active", "past_due") and billing.connected()


def cancel(request, sub_id):
    """Cancel the renewal from the dashboard: GET asks to confirm, POST cancels at the end
    of the paid period."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return _to_login(code, request.get_full_path())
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
        return _to_login(code)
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


@require_POST
def billing_portal(request):
    """Stripe's customer portal: card, invoices, cancel. Only for an account that has paid (purchase.paying_customer): the
    portal takes a new card, and somebody who tests cards would like that page as much as the payment page."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return _to_login(code)
    customer = purchase.paying_customer(request.user)
    back = f"{settings.SITE_URL}{reverse('growth:account')}?lang={code}"
    if not customer or not billing.connected():
        return redirect(back)
    try:
        error = purchase.no_portal(request.user, customer)
        if not error:
            return see_other(billing.portal_url(customer, back, code))
    except Exception:
        logger.exception("Stripe portal failed for %s", request.user.pk)
        error = "payment"
    return redirect(f"{back}&error={error}")


@guard.asks_again
def reset_request(request):
    code = _lang(request)
    form = ResetRequestForm(request.POST or None, ui=ui_for(code))
    sent, error = False, ""
    if request.method == "POST" and form.is_valid():
        verdict = guard.check(request, turnstile.RESET)
        if verdict in (guard.AGAIN, guard.COOKIES):
            error = verdict
        else:
            email = form.cleaned_data["email"]
            if (verdict == guard.OK and guard.tally(f"reset:visitor:{visitor(request)}") <= limits.PASSWORD_LINKS_PER_VISITOR_AN_HOUR
                    and guard.tally(f"reset:{email}") <= limits.PASSWORD_LINKS_PER_EMAIL_AN_HOUR):
                user = get_user_model().objects.filter(username=email, is_active=True).first()
                if user is not None:
                    send_password_reset(user.email, codes.password_link(user, code))
            sent = True  # the same answer whether or not the email has an account, or a bot asked
    return _entrance(request, code, "reset", form, error, sent=sent)


def reset_confirm(request, uidb64, token):
    code = _lang(request)
    gu = ui_for(code)
    try:
        user = get_user_model().objects.get(pk=force_str(urlsafe_base64_decode(uidb64)))
    except (ValueError, TypeError, OverflowError, get_user_model().DoesNotExist):
        user = None
    # An account the team switched off stays shut, also for a link that was sent before.
    if user is None or not user.is_active or not (default_token_generator.check_token(user, token) or first_password.check_token(user, token)):
        return render(request, "growth/account.html", _ctx(request, code, "reset", form=ResetRequestForm(ui=gu), invalid=True))
    form = NewPasswordForm(request.POST or None, ui=gu)
    if request.method == "POST" and form.is_valid():
        user.set_password(form.cleaned_data["password"])
        user.save()
        Customer.objects.update_or_create(user=user, defaults={"email_verified": True},   # the link came through their inbox
                                          create_defaults={"email_verified": True, "lang": code})
        _sign_in(request, user)
        return _go_on(request, code, reset=1)
    return render(request, "growth/account.html", _ctx(request, code, "reset_confirm", form=form))


def set_password(request):
    """The owner of an account made at checkout chooses a password here, signed in from the success page.
    An account that already has a password changes it by the emailed link instead."""
    code = _lang(request)
    if not request.user.is_authenticated:
        return _to_login(code)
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
    came_from = "signup" if request.GET.get("from") == "signup" else "login"
    if not google_enabled():
        return redirect(account_path(came_from, code))
    state = secrets.token_urlsafe(24)
    request.session["google_oauth"] = {"state": state, "next": _asked_next(request), "from": came_from, "lang": code}
    params = {"client_id": settings.GOOGLE_OAUTH_CLIENT_ID, "redirect_uri": _google_redirect_uri(request),
              "response_type": "code", "scope": "openid email profile", "state": state, "prompt": "select_account"}
    return redirect(f"{GOOGLE_AUTH}?{urlencode(params)}")


def google_complete(request):
    flow = request.session.pop("google_oauth", None) or {}
    code = flow.get("lang") if flow.get("lang") in UI else _lang(request)
    # Back to the page the button was on, with where they were going from there.
    nxt, came_from = flow.get("next", ""), flow.get("from", "login")
    back = {"next": nxt} if nxt else {}
    failed = account_path(came_from, code, google="failed", **back)
    if request.GET.get("error") and flow:  # canceled on Google's screen
        return redirect(account_path(came_from, code, **back))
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
    _sign_in(request, user)
    return _go_on(request, code, nxt)
