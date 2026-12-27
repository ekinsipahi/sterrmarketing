"""For the tests: a shop that sells, with the services around it in memory. Nothing leaves the computer.

FakeStripe is a Stripe account that our other sites share with us. It also watches the rule of the house: a payment page
is made only for an account whose address is confirmed, and only for a press Cloudflare accepted (FakeWeb). Without a confirmed
address it is made only while the mail service refuses every email of ours, and it says so. What breaks the rule is noted in
`wrong`, and every test of a Shop fails when there is anything in it."""
import itertools
import re
import time
from types import SimpleNamespace
from unittest import mock
from urllib.parse import urlsplit

import requests
import stripe
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils.html import escape

from apps.core import resend_backend, turnstile
from apps.core.testing import Browser, pressed

from . import accounts, billing
from .models import AgencySubscription, Customer
from .ui import ui

User = get_user_model()
PASSWORD = "a-long-password-1"
BUYER = "buyer@example.com"


class Thing(SimpleNamespace):
    """An object of Stripe's: its fields are attributes, as in the library."""

    def to_dict(self):
        return {name: value.to_dict() if isinstance(value, Thing) else value for name, value in vars(self).items()}


class Found:
    """A page of a list at Stripe, newest first."""

    def __init__(self, things):
        self._all = list(things)
        self.data = self._all[:100]

    def auto_paging_iter(self):
        return iter(self._all)


class _Path:
    """client.v1.checkout.sessions.create(...) calls FakeStripe.checkout_sessions_create(...) and notes it."""

    def __init__(self, account, name=""):
        self._account, self._name = account, name

    def __getattr__(self, part):
        return _Path(self._account, f"{self._name}_{part}".strip("_"))

    def __call__(self, *args, **kwargs):
        self._account.calls.append(self._name)
        if self._account.down:
            raise stripe.APIConnectionError("no answer")
        return getattr(self._account, self._name)(*args, **kwargs)


class FakeStripe:
    def __init__(self, web=None):
        self.web, self.v1, self.down = web, _Path(self), False
        self.calls, self.wrong = [], []
        self.customers, self.keys, self.pages, self.charges, self.payments, self.setups, self.subscriptions = {}, {}, [], [], [], [], {}
        self.products, self.prices, self.portals, self.hooks = [], [], [], []
        self.events = {}
        self._numbers = itertools.count(1)

    def _made(self, shelf, prefix, params):
        shelf.append(Thing(id=f"{prefix}_{len(shelf) + 1}", **params))
        return shelf[-1]

    # --- customers ---------------------------------------------------------------------------------

    def customers_list(self, params):
        return Found(c for c in self.customers.values() if c.email == params["email"])

    def customers_retrieve(self, customer):
        if customer not in self.customers:
            raise stripe.InvalidRequestError("No such customer", "id")
        return self.customers[customer]

    def customers_create(self, params, options=None):
        key = (options or {}).get("idempotency_key")
        if key not in self.keys:
            made = Thing(id=f"cus_test_{next(self._numbers)}", **{"metadata": {}, **params})
            self.customers[made.id] = self.keys[key or made.id] = made
        return self.keys.get(key) or made

    def customers_update(self, customer, params):
        found = self.customers[customer]
        found.metadata = {**found.metadata, **params.get("metadata", {})}
        found.email = params.get("email", found.email)

    # --- payment pages -----------------------------------------------------------------------------

    def checkout_sessions_create(self, params):
        customer = self.customers.get(params.get("customer"))
        user = User.objects.filter(pk=customer.metadata.get("user_id")).first() if customer else None
        if user is None:
            self.wrong.append("a payment page for nobody")
        elif settings.VERIFY_EMAIL and not Customer.objects.filter(user=user, email_verified=True).exists():
            if self.web is None or self.web.takes_our_mail():
                self.wrong.append(f"a payment page for {user.email}, an address nobody has confirmed")
            elif params["metadata"].get("address") != billing.UNCONFIRMED:
                self.wrong.append(f"a payment page for {user.email} that does not say that nobody has confirmed the address")
        elif "address" in params["metadata"]:
            self.wrong.append(f"a payment page that calls {user.email} unconfirmed")
        elif customer.email != user.email:
            self.wrong.append(f"a payment page for {user.email} that shows {customer.email}")
        if self.web is not None and turnstile.enabled():
            if turnstile.BUY in self.web.accepted:
                self.web.accepted.remove(turnstile.BUY)         # one press, one page
            else:
                self.wrong.append("a payment page without a press Cloudflare accepted")
        number = next(self._numbers)
        page = Thing(**{**params, "id": f"cs_test_{number}", "url": f"https://checkout.stripe.test/{number}", "status": "open", "payment_status": "unpaid",
                        "created": int(time.time()), "subscription": None, "customer_details": None, "user": user})
        self.pages.append(page)
        return page

    def checkout_sessions_list(self, params):
        since, customer, status = params.get("created", {}).get("gte", 0), params.get("customer"), params.get("status")
        return Found(p for p in reversed(self.pages) if p.created >= since and customer in (None, p.customer) and status in (None, p.status))

    def checkout_sessions_retrieve(self, page):
        return next(p for p in self.pages if p.id == page)

    def checkout_sessions_expire(self, page):
        found = self.checkout_sessions_retrieve(page)
        if found.status != "open":
            raise stripe.InvalidRequestError("Only Checkout Sessions with a status in [\"open\"] can be expired", "id")
        found.status = "expired"
        return found

    def billing_portal_sessions_create(self, params):
        return Thing(url=f"https://billing.stripe.test/{params['customer']}", **params)

    # --- payments ----------------------------------------------------------------------------------

    def _of(self, shelf, params):
        since = params.get("created", {}).get("gte", 0)
        return Found(t for t in reversed(shelf) if t.customer == params["customer"] and t.created >= since)

    def charges_list(self, params):
        return self._of(self.charges, params)

    def payment_intents_list(self, params):
        return self._of(self.payments, params)

    def setup_intents_list(self, params):
        return self._of(self.setups, params)

    def subscriptions_retrieve(self, subscription):
        return self.subscriptions[subscription]

    def subscriptions_update(self, subscription, params):
        vars(self.subscriptions[subscription]).update(params)
        return self.subscriptions[subscription]

    def pay(self, page, typed="@Your.Brand ", phone="+44 7700 900123", email="", **over):
        """The buyer pays on a payment page; `email`: typed there, on a page without a customer."""
        number = f"{len(self.subscriptions) + 1}"
        customer = page.customer if getattr(page, "customer", None) else f"cus_guest_{number}"
        field = (page.custom_fields or [{}])[0]
        vars(page).update({
            "status": "complete", "payment_status": "paid", "subscription": f"sub_test_{number}", "customer": customer,
            "customer_details": {"email": email or self.customers[customer].email, "phone": phone, "name": "Ada Buyer"},
            "custom_fields": [{**field, "text": {"value": typed}}], **over})
        self.subscriptions[page.subscription] = Thing(
            id=page.subscription, status="active", customer=customer, current_period_end=1900000000, cancel_at_period_end=False)
        return page

    def refuse(self, customer, seconds_ago=0, step="charge", method=None):
        """A card is refused: by its bank (step="charge"), at 3-D Secure, or when it is added in the portal (step="portal").
        Returns the events Stripe sends, in its order."""
        number, created = next(self._numbers), int(time.time()) - seconds_ago
        error = {"code": "card_declined", "payment_method": {"id": method or f"pm_{number}"}}
        events = []
        if step == "portal":
            self.setups.append(Thing(id=f"seti_{number}", object="setup_intent", status="requires_payment_method", customer=customer,
                                     created=created, last_setup_error=Thing(**error)))
            return [("setup_intent.setup_failed", self.setups[-1].to_dict())]
        if step == "charge":
            self.charges.append(Thing(id=f"ch_{number}", object="charge", status="failed", customer=customer, created=created))
            error["charge"] = f"ch_{number}"
            events.append(("charge.failed", self.charges[-1].to_dict()))
        self.payments.append(Thing(id=f"pi_{number}", object="payment_intent", status="requires_payment_method", customer=customer,
                                   created=created, last_payment_error=Thing(**error)))
        return events + [("payment_intent.payment_failed", self.payments[-1].to_dict())]

    # --- what setup_stripe makes -------------------------------------------------------------------

    def products_create(self, params):
        return self._made(self.products, "prod", params)

    def prices_create(self, params):
        return self._made(self.prices, "price", params)

    def prices_list(self, params):
        return Found(p for p in self.prices if p.lookup_key in params["lookup_keys"])

    def billing_portal_configurations_create(self, params):
        return self._made(self.portals, "bpc", params)

    def billing_portal_configurations_list(self, params):
        return Found(self.portals)

    def billing_portal_configurations_update(self, configuration, params):
        pass

    def events_retrieve(self, event_id):
        if event_id not in self.events:
            raise stripe.InvalidRequestError("No such event", "id")
        return self.events[event_id]

    def webhook_endpoints_create(self, params):
        made = self._made(self.hooks, "we", params)
        made.secret = "whsec_new"
        return made

    def webhook_endpoints_list(self, params):
        return Found(self.hooks)

    def webhook_endpoints_update(self, endpoint, params):
        vars(next(h for h in self.hooks if h.id == endpoint)).update(params)


class FakeWeb:
    """What the site asks over HTTP: Cloudflare whether a token is good, Google who has signed in, and Resend to take an
    email (only in the tests that set its backend; `resend` is its answer, None: no answer).

    A token reads "<action>-<number>" and is good once. `accepted`: the actions of the tokens Cloudflare said yes to on
    this site. `mails`: what Resend was asked to send. `down`: nobody answers."""

    def __init__(self):
        self.used, self.accepted, self.down, self.hostname = set(), [], False, urlsplit(settings.SITE_URL).hostname
        self.google, self.resend, self.mails = BUYER, (200, "{}"), []
        self._numbers = itertools.count(1)

    def token(self, action):
        return f"{action}-{next(self._numbers)}"

    def takes_our_mail(self):
        """False while Resend would refuse whatever we send (its answers: resend.com/docs/api-reference/errors)."""
        if "resend" not in settings.EMAIL_BACKEND:
            return True
        status, answer = self.resend or (503, "")
        return status in (200, 400, 422) and "`from`" not in answer or status == 429 and "quota" not in answer

    def post(self, url, data=None, **kwargs):
        if self.down:
            raise requests.ConnectionError("no answer")
        if url == accounts.GOOGLE_TOKEN:
            return mock.Mock(json=lambda: {"access_token": "at"})
        if url == resend_backend.RESEND_ENDPOINT:
            self.mails.append(kwargs["json"])
            if self.resend is None:
                raise requests.ConnectionError("no answer")
            return mock.Mock(status_code=self.resend[0], text=self.resend[1])
        assert url == turnstile.VERIFY_URL, url
        token = data["response"]
        good = re.fullmatch(r"[a-z]+-\d+", token) is not None and token not in self.used
        self.used.add(token)
        if not good:
            return mock.Mock(json=lambda: {"success": False, "error-codes": ["timeout-or-duplicate"]})
        action = token.split("-")[0]
        if self.hostname == urlsplit(settings.SITE_URL).hostname:
            self.accepted.append(action)
        return mock.Mock(json=lambda: {"success": True, "hostname": self.hostname, "action": action, "error-codes": []})

    def get(self, url, **kwargs):
        assert url == accounts.GOOGLE_USERINFO, url
        return mock.Mock(json=lambda: {"email": self.google, "email_verified": True, "given_name": "Ada", "family_name": "Buyer"})


@override_settings(
    GROWTH_PAYMENTS=True, STRIPE_SECRET_KEY="sk_test_shop", STRIPE_WEBHOOK_SECRET="whsec_shop",
    TURNSTILE_SITE_KEY="0x-site-key", TURNSTILE_SECRET_KEY="0x-secret-key", GOOGLE_OAUTH_CLIENT_ID="google-id", GOOGLE_OAUTH_CLIENT_SECRET="google-secret",
    PASSWORD_HASHERS=["django.contrib.auth.hashers.MD5PasswordHasher"])        # quick; the real one is slow on purpose
class Shop(TestCase):
    """Payments and the bot check are on. Every step of a visitor has a helper; `client` is another browser than self.client."""

    client_class = Browser

    def setUp(self):
        cache.clear()
        self.web = FakeWeb()
        self.stripe = FakeStripe(self.web)
        for target, name, value in ((billing, "_client", lambda: self.stripe), (requests, "post", self.web.post), (requests, "get", self.web.get)):
            patcher = mock.patch.object(target, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.addCleanup(lambda: self.assertEqual(self.stripe.wrong, []))

    # --- the forms ---------------------------------------------------------------------------------

    def form(self, action):
        """The hidden fields of a guarded form, with a new token of Cloudflare's."""
        return {**pressed(), turnstile.FIELD: self.web.token(action)}

    def post(self, name, data, client=None, args=(), **headers):
        return (client or self.client).post(reverse(name, args=args), data, **headers)

    def order(self, client=None, **over):
        """A press of a package button."""
        headers = {k: over.pop(k) for k in list(over) if k.startswith("HTTP_")}
        return self.post("growth:order", {"lang": "en", "plan": "rising", **self.form("buy"), **over}, client, **headers)

    def order_plan(self, client=None, **over):
        """A press of a website plan's button."""
        headers = {k: over.pop(k) for k in list(over) if k.startswith("HTTP_")}
        return self.post("pages:plan_checkout", {"lang": "en", "plan": "spark", "back": "/websites/", **self.form("buy"), **over}, client, **headers)

    def sign_up(self, email=BUYER, client=None, **over):
        headers = {k: over.pop(k) for k in list(over) if k.startswith("HTTP_")}
        return self.post("growth:signup", {"lang": "en", "email": email, "password": PASSWORD, **self.form("signup"), **over}, client, **headers)

    def newest_code(self, email=BUYER):
        """The six digits in the newest email to an address."""
        return re.search(r"\b(\d{6})\b", next(m.body for m in reversed(mail.outbox) if m.to == [email]))[1]

    def type_code(self, code=None, client=None, **over):
        return self.post("growth:signup_code", {"lang": "en", "code": code or self.newest_code(), **self.form("code"), **over}, client)

    def another_code(self, client=None, **over):
        return self.post("growth:signup_code", {"lang": "en", "again": "1", **self.form("code"), **over}, client)

    def sign_in(self, email=BUYER, password=PASSWORD, client=None, **over):
        headers = {k: over.pop(k) for k in list(over) if k.startswith("HTTP_")}
        return self.post("growth:login", {"lang": "en", "email": email, "password": password, **self.form("login"), **over}, client, **headers)

    def with_google(self, email=BUYER, client=None, start="?lang=en&from=signup"):
        """Google's button on the sign-up page, and the way back from Google."""
        client, self.web.google = client or self.client, email
        client.get(reverse("growth:google") + start)
        return client.get(reverse("growth:google_complete"), {"state": client.session["google_oauth"]["state"], "code": "c"})

    # --- accounts ----------------------------------------------------------------------------------

    def account(self, email=BUYER, confirmed=True, **over):
        user = User.objects.create_user(email, email, PASSWORD)
        Customer.objects.create(user=user, email_verified=confirmed, **over)
        return user

    def member(self, email=BUYER, client=None, **over):
        """A customer with a confirmed address, signed in."""
        user = User.objects.filter(username=email).first() or self.account(email, **over)
        (client or self.client).force_login(user)
        return user

    def signed_in(self, client=None):
        """Whose account a browser is in, or None."""
        found = (client or self.client).session.get("_auth_user_id")
        return User.objects.get(pk=found) if found else None

    def assertSays(self, page, key, lang="en", whatsapp=True, status_code=200):
        """The red note of a page: a sentence of ui, and whether our WhatsApp number follows it."""
        self.assertEqual(page.status_code, status_code)
        note = re.search(r'<p class="note note--red".*?</p>', page.content.decode(), re.S)
        self.assertIsNotNone(note, "no red note on the page")
        self.assertIn(escape(ui(lang)[key]), note[0])
        self.assertIs("https://wa.me/" in re.sub(r"<noscript>.*?</noscript>", "", note[0]), whatsapp)

    # --- paying ------------------------------------------------------------------------------------

    def returns(self, page, client=None):
        """The buyer comes back from a payment page to ours."""
        return (client or self.client).get(page.success_url.replace("{CHECKOUT_SESSION_ID}", page.id).removeprefix(settings.SITE_URL))

    def pays(self, client=None, page=None, **paying):
        page = self.stripe.pay(page or self.stripe.pages[-1], **paying)
        return self.returns(page, client)

    def bought(self, platform="instagram", plan="rising", client=None, **paying):
        """A package bought by a customer: signed in, pressed, paid, back on our page."""
        self.member(client=client)
        self.order(client, platform=platform, plan=plan)
        page = self.stripe.pages[-1]
        self.pays(client, page, **paying)
        return AgencySubscription.objects.get(stripe_checkout_session_id=page.id)

    def event(self, kind, obj, number=None):
        """Stripe tells us something."""
        event = {"id": f"evt_{number or time.monotonic_ns()}", "type": kind, "data": {"object": obj}}
        with mock.patch.object(billing, "parse_event", return_value=event):
            return self.client.post(reverse("growth:webhook"), data=b"{}", content_type="application/json")


def fields(html):
    """The things a visitor would have to fill in: inputs that are not hidden, and text areas. The bot check's
    trap (name="fax") is off-screen and hidden from screen readers: no person ever meets it."""
    return [tag for tag in re.findall(r"<(?:input|textarea|select)\b[^>]*>", html)
            if 'type="hidden"' not in tag and 'name="fax"' not in tag]
