"""From a buy button to Stripe's payment page: only through an account with a confirmed address, only for a press Cloudflare
accepted, only within the limits. The shop and its services are in memory (testing.py); after every test the fake Stripe
says whether a payment page was made that should not have been."""
import itertools
import random
import re
import time
from datetime import datetime, timedelta, timezone as dt_timezone
from unittest import mock
from urllib.parse import parse_qs, urlsplit

import requests
import stripe
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core import mail
from django.core.cache import cache
from django.core.exceptions import PermissionDenied
from django.test import SimpleTestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape

from apps.core import turnstile
from apps.pages import site, validate
from apps.pages.content import CHROME, LEGAL, PAGES
from apps.pages.models import Lead

from . import backends, billing, codes, limits, notifications, purchase
from .constants import SITE_KEY, TERMS_VERSION
from .models import AgencySubscription, Customer
from .purchase import account_path, start_path
from .testing import BUYER, PASSWORD, Found, Shop, Thing, fields
from .ui import UI, ui

User = get_user_model()
RESEND = "apps.core.resend_backend.ResendEmailBackend"
# Everything with a button that takes money. The website plans are not paid online in Turkish (lira and an invoice).
BUTTONS = (("package", "en"), ("package", "tr"), ("website", "en"))


def in_a_while(seconds):
    """The clock of the limits, the codes and the cache `seconds` from now."""
    real = time.time
    return mock.patch("time.time", lambda: real() + seconds)


class Way(Shop):
    def press(self, kind="package", lang="en", client=None, **over):
        return (self.order if kind == "package" else self.order_plan)(client, lang=lang, **over)

    def assertNothingYet(self):
        """No row and no word to Stripe."""
        self.assertEqual((AgencySubscription.objects.count(), Lead.objects.count(), self.stripe.calls), (0, 0, []))


class ThroughTheAccount(Way):
    def test_a_visitor_opens_an_account_and_then_pays(self):
        for kind, code in BUTTONS:
            with self.subTest(kind=kind, lang=code):
                AgencySubscription.objects.all().delete()
                self.stripe.calls.clear()
                browser, email, gu, made = self.client_class(), f"{kind}-{code}@example.com", ui(code), len(self.stripe.pages)
                answer = self.press(kind, code, browser, source_page="/guides/", utm_source="ads", gclid="g-1")
                self.assertEqual((answer.status_code, answer["Location"]), (303, account_path("signup", code)))
                chosen = browser.session["choice"]
                self.assertEqual((chosen["plan"], chosen["lang"], chosen["terms"]), ("rising" if kind == "package" else "spark", code, TERMS_VERSION))
                self.assertNothingYet()

                # The page: what was chosen with its price, Google first, then an address and one password.
                html = browser.get(answer["Location"]).content.decode()
                name, price = (gu["plan_rising"], "$149.99") if kind == "package" else ("Spark", "$749")
                for words in (gu["signup_title"], gu["signup_lead_choice"], name, price, gu["google_btn"], gu["have_account"], gu["choice_change"]):
                    self.assertIn(escape(words), html)
                self.assertEqual([re.search(r'name="(\w+)"', field)[1] for field in fields(html)], ["email", "password"])
                self.assertLess(html.index(reverse("growth:google")), html.index('name="email"'))
                self.assertIn(site.PATHS["terms"][code], html)

                answer = self.sign_up(email, browser, lang=code)
                self.assertEqual((answer.status_code, answer["Location"]), (303, account_path("signup_code", code)))
                html = browser.get(answer["Location"]).content.decode()
                self.assertIn(escape(gu["code_lead"].replace("{email}", email)), html)
                self.assertEqual(len(fields(html)), 1)
                for attribute in ('autocomplete="one-time-code"', 'inputmode="numeric"', 'name="again"'):
                    self.assertIn(attribute, html)
                self.assertFalse(User.objects.filter(username=email).exists())       # not before the code
                self.assertIsNone(self.signed_in(browser))
                self.assertNothingYet()

                answer = self.type_code(self.newest_code(email), browser, lang=code)
                asked, user = self.stripe.pages[-1], self.signed_in(browser)
                self.assertEqual((answer.status_code, answer["Location"], len(self.stripe.pages)), (303, asked.url, made + 1))
                self.assertEqual((asked.user, user.email, user.customer.email_verified, user.customer.lang, user.customer.site),
                                 (user, email, True, code, SITE_KEY))
                self.assertTrue(user.check_password(PASSWORD))
                self.assertEqual((asked.metadata["plan"], self.stripe.customers[asked.customer].email), (chosen["plan"], email))
                if kind == "package":
                    sub = AgencySubscription.objects.get()
                    self.assertEqual((sub.user, sub.email, sub.lang, sub.source_page, sub.utm_source, sub.gclid, sub.terms_version),
                                     (user, email, code, "/guides/", "ads", "g-1", TERMS_VERSION))
                    self.assertEqual(sub.terms_accepted_at, datetime.fromisoformat(chosen["at"]))      # the press, not the page of today
                else:
                    self.assertEqual(asked.metadata["terms"], f"{TERMS_VERSION}, {chosen['at']}")
                    self.assertFalse(AgencySubscription.objects.exists())

    def test_a_press_is_good_for_one_payment_page(self):
        self.press()
        self.sign_up()
        self.type_code()
        self.assertNotIn("choice", self.client.session)
        dashboard = account_path("account", "en")
        for name in ("signup", "signup_code", "login"):
            self.assertEqual(self.client.get(account_path(name, "en"))["Location"], dashboard)
        self.assertEqual(self.client.get(account_path("login", "en", next="/account/cancel/1/"))["Location"], "/account/cancel/1/")
        self.assertEqual(self.client.get(account_path("login", "en", next="https://elsewhere.example/"))["Location"], dashboard)
        self.assertEqual(self.sign_in()["Location"], dashboard)
        self.assertEqual(self.with_google()["Location"], dashboard)
        self.assertEqual(self.sign_up()["Location"], dashboard)
        self.assertEqual(len(self.stripe.pages), 1)

    def test_back_from_the_payment_page_of_a_website_plan(self):
        """Back leads a browser to our last page, the sign-up, and by then its visitor is signed in. An unpaid package waits in
        the dashboard; nothing of a website plan does, so they get back to the plans."""
        local = site.PATHS["local"]["en"]
        self.press("website", back=local)
        self.sign_up()
        self.type_code()
        self.assertEqual(self.client.get(account_path("signup_code", "en"))["Location"], f"{local}?canceled=1#plans")
        note = re.escape(escape(CHROME["en"]["web_canceled"]))
        self.assertRegex(self.client.get(f"{local}?canceled=1").content.decode(),
                         re.compile(rf"<p [^>]*data-see[^>]*>(?:(?!</p>).)*{note}", re.S))      # the script brings it onto the screen
        self.assertEqual(self.client.get(account_path("signup_code", "en"))["Location"], account_path("account", "en"))        # once
        # The same for somebody who came through the sign-in page.
        self.client.logout()
        self.press("website", back=local)
        self.sign_in()
        self.assertEqual(self.client.get(account_path("login", "en"))["Location"], f"{local}?canceled=1#plans")
        # Never after they have paid, whether they came back from Stripe or closed the window there.
        for comes_back in (True, False):
            self.press("website", plan="momentum")
            page = self.stripe.pay(self.stripe.pages[-1])
            if comes_back:
                self.assertEqual(self.returns(page).status_code, 200)
            self.event("checkout.session.completed", page.to_dict())
            self.assertEqual(self.client.get(account_path("signup", "en"))["Location"], account_path("account", "en"))
        self.press("website", plan="dominance")
        with in_a_while(limits.PAGE_IS_OPEN_FOR + 5), mock.patch.object(timezone, "now", lambda: datetime.fromtimestamp(time.time(), tz=dt_timezone.utc)):
            self.assertEqual(self.client.get(account_path("login", "en"))["Location"], account_path("account", "en"))          # the page at Stripe is closed

    def test_somebody_who_has_an_account_signs_in_instead(self):
        for kind, code in BUTTONS:
            browser, user = self.client_class(), self.account(f"{kind}-{code}@example.com")
            self.press(kind, code, browser)
            page = browser.get(account_path("login", code))
            self.assertContains(page, "$149.99" if kind == "package" else "$749")
            self.assertEqual(self.sign_in(user.email, "wrong", browser, lang=code).status_code, 400)
            self.assertIn("choice", browser.session)
            answer = self.sign_in(user.email, client=browser, lang=code)
            self.assertEqual((answer.status_code, answer["Location"], self.stripe.pages[-1].user), (303, self.stripe.pages[-1].url, user))
        self.assertFalse(mail.outbox)           # a confirmed account never sees the code

    def test_google_goes_on_to_stripe_with_what_was_chosen(self):
        self.account("known@example.com", confirmed=False, site="elsewhere.example")
        for kind, code in BUTTONS:
            for email in (f"{kind}-{code}@example.com", "known@example.com"):
                browser = self.client_class()
                self.press(kind, code, browser)
                answer = self.with_google(email, browser, f"?lang={code}&from=signup")
                asked = self.stripe.pages[-1]
                self.assertEqual((answer.status_code, answer["Location"]), (303, asked.url))
                self.assertEqual((asked.user, asked.metadata["plan"]), (self.signed_in(browser), "rising" if kind == "package" else "spark"))
                self.assertEqual((asked.user.email, asked.user.customer.email_verified), (email, True))
                cache.clear()
        self.assertFalse(mail.outbox)

    def test_back_from_google_without_signing_in(self):
        self.press()
        for query, to in (({"error": "access_denied"}, account_path("signup", "en")), ({"state": "wrong", "code": "c"}, account_path("signup", "en", google="failed"))):
            self.client.get(reverse("growth:google") + "?lang=en&from=signup")
            self.assertEqual(self.client.get(reverse("growth:google_complete"), query)["Location"], to)
            self.assertContains(self.client.get(to), "$149.99")          # what was chosen still waits
        self.assertNothingYet()

    def test_the_password_link_goes_on_too(self):
        self.account(confirmed=False)
        self.press()
        page = self.client.get(account_path("reset", "en"))
        self.assertContains(page, escape(ui("en")["reset_lead"]))
        self.post("growth:reset", {"lang": "en", "email": BUYER, **self.form("reset")})
        link = re.search(r"https?://[^/]+(/\S+)", mail.outbox[0].body)[1]
        elsewhere = self.client_class()
        self.assertEqual(elsewhere.get(link).status_code, 200)
        answer = self.client.post(link, {"password": "another-password-2"})
        self.assertEqual((answer.status_code, answer["Location"]), (303, self.stripe.pages[-1].url))

    def test_without_a_choice_the_account_opens_its_dashboard(self):
        page = self.client.get(reverse("growth:login"))
        self.assertContains(page, reverse("growth:signup"))
        page = self.client.get(reverse("growth:signup"))
        self.assertContains(page, escape(ui("en")["signup_lead"]))
        self.assertNotContains(page, 'class="chosen"')
        self.sign_up()
        self.assertEqual(self.type_code()["Location"], account_path("account", "en"))
        self.assertEqual(self.client.get(account_path("account", "en")).status_code, 200)
        self.assertNothingYet()

    def test_another_press_replaces_what_was_chosen_and_change_leads_back(self):
        self.press("website", back=site.PATHS["local"]["en"])
        self.assertContains(self.client.get(account_path("signup", "en")), f'href="{site.PATHS["local"]["en"]}#plans"')
        self.press(platform="tiktok", plan="pro")
        page = self.client.get(account_path("signup", "tr"))             # read in the other language
        self.assertContains(page, "$279.99")
        self.assertContains(page, "TikTok")
        self.assertContains(page, f'href="{start_path("en", "tiktok")}"')
        self.sign_up()
        self.type_code()
        self.assertEqual([p.metadata["plan"] for p in self.stripe.pages], ["pro"])

    def test_a_choice_does_not_wait_for_ever(self):
        self.press()
        session = self.client.session
        session["choice"] = {**session["choice"], "at": (timezone.now() - timedelta(seconds=limits.CHOICE_IS_KEPT_FOR + 60)).isoformat()}
        session.save()
        self.assertNotContains(self.client.get(account_path("signup", "en")), 'class="chosen"')
        self.sign_up()
        self.assertEqual(self.type_code()["Location"], account_path("account", "en"))
        self.assertNothingYet()

    def test_payments_switched_off_in_the_meantime(self):
        self.press()
        self.sign_up()
        with override_settings(GROWTH_PAYMENTS=False):
            self.assertEqual(self.type_code()["Location"], site.PATHS["contact"]["en"])
        self.assertNothingYet()

    def test_a_page_that_asks_for_a_sign_in_gets_its_visitor_back(self):
        """Somebody on the way to cancel is not sent to a payment page because of what they chose before."""
        sub = self.bought()
        self.client.logout()
        self.press()
        cancel = reverse("growth:cancel", args=[sub.pk])
        login = self.client.get(cancel)["Location"]
        self.assertNotContains(self.client.get(login), 'class="chosen"')
        self.assertEqual(self.sign_in(next=cancel)["Location"], cancel)
        self.assertEqual(self.client.get(account_path("account", "en")).status_code, 200)
        self.assertEqual(len(self.stripe.pages), 1)

    @override_settings(VERIFY_EMAIL=False)
    def test_without_the_code_when_it_is_switched_off(self):
        self.press()
        self.assertEqual(self.sign_up()["Location"], self.stripe.pages[-1].url)
        self.assertFalse(mail.outbox)
        self.assertEqual((User.objects.get().email, Customer.objects.get().email_verified), (BUYER, False))
        # an address that has something already still needs it: otherwise anybody could walk in
        stranger = self.client_class()
        self.assertEqual(self.sign_up(client=stranger)["Location"], account_path("signup_code", "en"))
        Lead.objects.create(name="Dentist", email="clinic@example.com", plan="spark", paid=True, lang="en")
        self.assertEqual(self.sign_up("clinic@example.com", stranger)["Location"], account_path("signup_code", "en"))
        self.assertIsNone(self.signed_in(stranger))


class OldForms(Way):
    """Signing in changes the CSRF token. A page made before that (another tab, or kept by the browser and reached with Back
    from the payment page) sends the old one. The page's script puts the new one in; here is what a browser without it gets:
    never Django's bare 403 page."""

    def setUp(self):
        super().setUp()
        self.client = self.client_class(enforce_csrf_checks=True)

    def token(self, page):
        return re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', page.content.decode())[1]

    def fresh(self, path):
        return {"csrfmiddlewaretoken": self.token(self.client.get(path))}

    def comes_in(self):
        """An account opened by email, as on the way to a payment."""
        self.sign_up(**self.fresh(account_path("signup", "en")))
        return self.type_code(**self.fresh(account_path("signup_code", "en")))

    def test_the_button_on_a_page_from_before_the_sign_in(self):
        for kind, page, back in (("package", start_path("en"), start_path("en", error="again")),
                                 ("website", site.PATHS["local"]["en"], site.PATHS["local"]["en"] + "?error=again#plans")):
            old = self.fresh(page)
            self.comes_in()
            answer = self.press(kind, back=page, **old)
            self.assertEqual((answer.status_code, answer["Location"]), (302, back))
            self.assertSays(self.client.get(back), "err_again", whatsapp=False)
            self.assertEqual(self.stripe.calls, [])
            answer = self.press(kind, back=page, **self.fresh(back))                # once more, and it goes on
            self.assertEqual((answer.status_code, answer["Location"]), (303, self.stripe.pages[-1].url))
            self.stripe.calls.clear()
            User.objects.all().delete()
            cache.clear()
            self.client = self.client_class(enforce_csrf_checks=True)

    def test_the_forms_of_the_account_keep_what_was_typed_and_do_nothing(self):
        old = self.fresh(account_path("signup", "en"))
        self.comes_in()
        other, sent = self.client_class(enforce_csrf_checks=True), len(mail.outbox)
        other.get(account_path("signup", "en"))
        for answer in (self.sign_up("typed@example.com", other, **old), self.sign_in("typed@example.com", client=other, **old),
                       self.post("growth:reset", {"lang": "en", "email": "typed@example.com", **self.form("reset"), **old}, other)):
            self.assertSays(answer, "err_again", whatsapp=False, status_code=400)
            self.assertContains(answer, 'value="typed@example.com"', status_code=400)
        self.assertEqual(len(mail.outbox), sent)
        self.assertEqual(self.sign_up("typed@example.com", other, csrfmiddlewaretoken=self.token(answer))["Location"], account_path("signup_code", "en"))
        waits = other.session["confirming"]
        for data in ({"code": self.newest_code("typed@example.com")}, {"again": "1"}):
            answer = self.post("growth:signup_code", {"lang": "en", **data, **self.form("code"), **old}, other)
            self.assertSays(answer, "err_again", whatsapp=False, status_code=400)
        self.assertEqual((other.session["confirming"], len(mail.outbox)), (waits, sent + 1))
        self.assertIsNone(self.signed_in(other))

    def test_the_buttons_of_the_dashboard(self):
        """These have no bot check of their own: nothing is run, their page comes again."""
        self.comes_in()
        sub = AgencySubscription.objects.create(user=User.objects.get(), email=BUYER, plan="rising", amount="149.99", status="active",
                                                started_at=timezone.now(), stripe_customer_id="cus_1", stripe_subscription_id="sub_1")
        page = account_path("account", "en", handle=1)
        old = {"lang": "en", "csrfmiddlewaretoken": "x" * 64}
        for name, args in (("logout", []), ("billing", []), ("resume", [sub.pk]), ("cancel", [sub.pk]), ("handle", [sub.pk])):
            answer = self.post(f"growth:{name}", old, args=args, HTTP_REFERER=f"http://testserver{page}")
            self.assertEqual((answer.status_code, answer["Location"]), (303, page + "&error=again"), name)
            for elsewhere in ("", "https://elsewhere.example/account/", "http://testserver.elsewhere.example/"):
                self.assertEqual(self.post(f"growth:{name}", old, args=args, HTTP_REFERER=elsewhere).status_code, 403, name)
        self.assertEqual(self.post("growth:logout", old, HTTP_REFERER="http://testserver//elsewhere.example/x")["Location"], "/elsewhere.example/x?error=again")
        self.assertSays(self.client.get(page + "&error=again"), "err_again", whatsapp=False)
        self.assertEqual(self.signed_in().email, BUYER)
        self.assertFalse(AgencySubscription.objects.get().cancel_at_period_end)
        self.assertEqual(self.stripe.calls, [])

    def test_a_browser_without_cookies_is_told_so(self):
        for lang, page in (("en", start_path("en")), ("tr", start_path("tr"))):
            answer = self.press(client=self.client_class(enforce_csrf_checks=True), lang=lang)
            self.assertEqual(answer["Location"], start_path(lang, error="cookies"))
            self.assertSays(self.client.get(answer["Location"]), "err_cookies", lang)
        answer = self.sign_up(client=self.client_class(enforce_csrf_checks=True))
        self.assertSays(answer, "err_cookies", status_code=400)
        self.assertNothingYet()

    def test_a_form_on_another_site_does_nothing_here(self):
        """The visitor is signed in here; the page of a stranger posts in their name, with no token or a wrong one."""
        self.comes_in()
        forged = {"HTTP_ORIGIN": "https://elsewhere.example", "HTTP_REFERER": "https://elsewhere.example/"}
        for kind in ("package", "website"):
            self.press(kind, **forged)
        for name in ("growth:logout", "growth:billing"):
            self.assertEqual(self.post(name, {"lang": "en"}, **forged).status_code, 403)
        self.assertEqual(self.client.post(reverse("admin:login"), {"username": "a", "password": "b"}, **forged).status_code, 403)
        self.assertEqual(self.signed_in().email, BUYER)
        self.assertNotIn("choice", self.client.session)
        self.assertNothingYet()


class NoOtherWay(Way):
    """Whatever is posted or opened, in whatever order: no payment page without an account, its confirmed address and an
    accepted press."""

    def setUp(self):
        super().setUp()
        self.victim = self.account("victim@example.com")
        self.halfway = self.account("halfway@example.com", confirmed=False)          # made by a payment of before
        self.theirs = AgencySubscription.objects.create(user=self.victim, email=self.victim.email, plan="pro", amount="279.99", stripe_checkout_session_id="cs_victim")

    def steps(self):
        """What somebody without access to an inbox can do, each a function of the browser."""
        page = lambda name, **query: lambda b: b.get(account_path(name, "en", **query))                                 # noqa: E731
        send = lambda name, action="", args=(), **data: lambda b: self.post(name, {"lang": "en", **self.form(action or "buy"), **data}, b, args)     # noqa: E731
        return {
            "press": lambda b: self.press(client=b),
            "press in Turkish": lambda b: self.press(lang="tr", client=b),
            "press for a website plan": lambda b: self.press("website", client=b),
            "press without a token": lambda b: self.press(client=b, **{"cf-turnstile-response": ""}),
            "press with a token of the contact page": lambda b: self.press(client=b, **{"cf-turnstile-response": self.web.token("contact")}),
            "website press with a used token": lambda b: self.press("website", client=b, **{"cf-turnstile-response": "buy-1"}),
            "sign-up page": page("signup"), "code page": page("signup_code"), "login page": page("login"), "dashboard": page("account"),
            "sign up": lambda b: self.sign_up("new@example.com", b),
            "sign up with a customer's address": lambda b: self.sign_up("victim@example.com", b),
            "sign up without a token": lambda b: self.sign_up("new@example.com", b, **{"cf-turnstile-response": ""}),
            "wrong code": lambda b: self.type_code("000000", b),
            "new code": lambda b: self.another_code(b),
            "sign in to an account nobody has confirmed": lambda b: self.sign_in("halfway@example.com", client=b),
            "sign in with a wrong password": lambda b: self.sign_in("victim@example.com", "guess", b),
            "pay for somebody's package": send("growth:pay", args=[self.theirs.pk]),
            "choose a password": send("growth:set_password", password="a-new-password-3"),
            "Stripe's portal": send("growth:billing"),
            "Google, and back with a made-up state": lambda b: (b.get(reverse("growth:google")), b.get(reverse("growth:google_complete"), {"state": "x", "code": "c"}))[1],
            "back from somebody's payment page": lambda b: b.get(reverse("growth:success"), {"sub": self.theirs.pk, "session_id": "cs_victim"}),
            "sign out": send("growth:logout"),
        }

    def test_no_order_of_steps_leads_to_stripe_without_the_code(self):
        """Every pair of steps after a press that passed the bot check, and every pair without one."""
        steps = self.steps()
        for before in (None, "press", "press for a website plan"):
            for one, two in itertools.product(steps, repeat=2):
                cache.clear()           # the limits are not what stops them
                browser = self.client_class()
                for step in filter(None, (before, one, two)):
                    answer = steps[step](browser)
                    self.assertLess(answer.status_code, 500, (before, one, two))
                    self.assertNotIn("stripe.test", answer.get("Location", ""), (before, one, two))
                self.assertIn(self.signed_in(browser), (None, self.halfway), (before, one, two))
        self.assertEqual(self.stripe.calls, [])
        self.assertEqual(AgencySubscription.objects.get(), self.theirs)
        self.assertEqual(User.objects.count(), 2)
        self.assertFalse(Customer.objects.get(user=self.halfway).email_verified)

    @override_settings(EMAIL_BACKEND=RESEND, RESEND_API_KEY="re_test")
    def test_nor_into_somebodys_account_while_the_codes_are_refused(self):
        """Then an address with nothing in it needs no code (MailTrouble). The same pairs of steps: whoever gets to Stripe is
        signed in to an account of their own, and nobody is let into one that was there."""
        self.web.resend, steps, opened = (403, "{}"), self.steps(), 0
        for one, two in itertools.product(steps, repeat=2):
            cache.clear()
            self.stripe.pages.clear()
            User.objects.filter(username="new@example.com").delete()
            browser, path = self.client_class(), ("press", one, two)
            for step in path:
                before = len(self.stripe.pages)
                answer = steps[step](browser)
                self.assertLess(answer.status_code, 500, path)
                user = self.signed_in(browser)
                self.assertIn(user and user.email, (None, "halfway@example.com", "new@example.com"), path)
                if len(self.stripe.pages) > before:
                    opened += 1
                    self.assertEqual((self.stripe.pages[-1].user, answer["Location"]), (user, self.stripe.pages[-1].url), path)
        self.assertGreater(opened, 60)
        self.theirs.refresh_from_db()
        self.assertEqual((self.theirs.user, self.theirs.status), (self.victim, "pending"))
        self.assertFalse(Customer.objects.filter(email_verified=True).exclude(user=self.victim).exists())
        self.assertTrue(User.objects.get(pk=self.victim.pk).check_password(PASSWORD))

    def test_long_walks_of_two_browsers_with_the_right_steps_among_them(self):
        """Now somebody reads the inboxes too, so pages do open: each for the account that is signed in in that browser, whose
        address is confirmed, and each for a press of its own (the fake Stripe looks at both)."""
        dice, opened = random.Random(20261227), 0

        def right_code(browser):
            item = browser.session.get("confirming") or {}
            sent = [m for m in mail.outbox if m.to == [item.get("email")]]
            digits = re.search(r"\b(\d{6})\b", sent[-1].body) if sent else None
            return self.type_code(digits[1] if digits else "123456", browser)

        steps = {**self.steps(),
                 "right code": right_code,
                 "sign in": lambda b: self.sign_in("victim@example.com", client=b),
                 "Google": lambda b: self.with_google("google@example.com", b),
                 "Google with the address of an account nobody has confirmed": lambda b: self.with_google("halfway@example.com", b)}
        names = [*steps, "press", "press for a website plan", "right code", "right code", "sign up"]       # these a little more often
        for walk in range(60):
            cache.clear()
            self.stripe.pages.clear()                       # no limit of an account stops the walk either
            browsers, path = (self.client_class(), self.client_class()), []
            for _ in range(12):
                browser, step = dice.choice(browsers), dice.choice(names)
                before = len(self.stripe.pages)
                path.append((browsers.index(browser), step))
                answer = steps[step](browser)
                self.assertLess(answer.status_code, 500, path)
                if len(self.stripe.pages) > before:
                    opened += 1
                    asked = self.stripe.pages[-1]
                    self.assertEqual((answer["Location"], len(self.stripe.pages)), (asked.url, before + 1), path)
                    self.assertEqual(asked.user, self.signed_in(browser), path)
                self.assertEqual(self.stripe.wrong, [], path)
        self.assertGreater(opened, 25)          # the walks did get there

    def test_the_last_door_looks_once_more(self):
        """billing.open_page is the only place that asks Stripe for a payment page, and it takes nobody else."""
        gone = self.account("gone@example.com")
        gone.is_active = False
        for user in (None, AnonymousUser(), self.halfway, gone):
            with self.assertRaises(PermissionDenied):
                billing.open_page(billing.Buyer(user, "cus_1", "mark", True), {"metadata": {}})
        self.assertEqual(self.stripe.calls, [])
        found = {}
        for file in (settings.BASE_DIR / "apps").rglob("*.py"):
            text = file.read_text(encoding="utf-8")
            if not file.name.startswith("test"):
                for words in ("sessions.create(", "payment_links", "payment_intents.create", "setup_intents.create", "subscriptions.create"):
                    for _ in range(text.count(words)):
                        found.setdefault(words, []).append(file.name)
        self.assertEqual(found, {"sessions.create(": ["billing.py", "billing.py"]})       # the payment page and the portal
        source = (settings.BASE_DIR / "apps/growth/billing.py").read_text(encoding="utf-8")
        self.assertEqual((source.count("checkout.sessions.create("), source.count("billing_portal.sessions.create(")), (1, 1))

    def test_an_account_whose_address_is_not_confirmed_gets_the_code_first(self):
        """From every button there is: the pages', the dashboard's and "Start now" of a saved package."""
        sub = AgencySubscription.objects.create(user=self.halfway, email=self.halfway.email, plan="starter", amount="79.99")
        for press in (lambda: self.press(), lambda: self.press("website", back=account_path("account", "en")),
                      lambda: self.post("growth:pay", {"lang": "en", **self.form("buy")}, args=[sub.pk])):
            Customer.objects.filter(user=self.halfway).update(email_verified=False)
            cache.clear()
            self.client.logout()
            self.client.force_login(self.halfway)
            made = len(self.stripe.pages)
            self.assertEqual(press()["Location"], account_path("signup_code", "en"))
            self.assertEqual(len(self.stripe.pages), made)
            self.assertEqual(press()["Location"], account_path("signup_code", "en"))       # the code on its way still works: no second email
            self.assertEqual(self.type_code(self.newest_code(self.halfway.email))["Location"], self.stripe.pages[-1].url)
            self.assertEqual((len(self.stripe.pages), self.stripe.pages[-1].user), (made + 1, self.halfway))
        self.assertEqual(len(mail.outbox), 3)
        self.assertEqual(self.stripe.pages[-1].client_reference_id, str(sub.pk))

    def test_an_account_the_team_switched_off_gets_no_further(self):
        """Not with its password, not with Google, not with a link it was sent before, whatever it chose."""
        self.client.force_login(self.victim)
        self.post("growth:reset", {"lang": "en", "email": self.victim.email, **self.form("reset")})       # after it: a sign-in ends such a link
        link = re.search(r"https?://[^/]+(/\S+)", mail.outbox[0].body)[1]
        self.assertNotContains(self.client.get(link), escape(ui("en")["reset_invalid"]))
        User.objects.filter(pk=self.victim.pk).update(is_active=False)
        for kind in ("package", "website"):         # the browser that was signed in is signed out
            self.assertEqual(self.press(kind)["Location"], account_path("signup", "en"))
        self.assertEqual(self.sign_in(self.victim.email).status_code, 400)
        self.assertEqual(self.with_google(self.victim.email)["Location"], account_path("signup", "en", google="failed"))
        self.assertContains(self.client.get(link), escape(ui("en")["reset_invalid"]))
        self.assertContains(self.client.post(link, {"password": "another-password-2"}), escape(ui("en")["reset_invalid"]))
        self.assertIn(reverse("growth:login"), self.client.get(account_path("account", "en"))["Location"])
        self.assertEqual(self.stripe.calls, [])

    def test_start_now_needs_the_check_and_the_owner(self):
        self.client.force_login(self.victim)
        for data, error in (({"cf-turnstile-response": ""}, "again"), ({"stamp": ""}, "again"), ({"fax": "1"}, "again"),
                            ({"cf-turnstile-response": self.web.token("login")}, "again")):
            answer = self.post("growth:pay", {"lang": "en", **self.form("buy"), **data}, args=[self.theirs.pk])
            self.assertEqual(answer["Location"], account_path("account", "en", error=error))
        self.assertContains(self.client.get(answer["Location"]), escape(ui("en")["err_again"]))
        self.web.down = True
        with self.assertLogs("apps.core.turnstile", "WARNING"):
            self.assertEqual(self.post("growth:pay", {"lang": "en", **self.form("buy")}, args=[self.theirs.pk])["Location"], account_path("account", "en", error="later"))
        self.web.down = False
        self.assertEqual(self.stripe.calls, [])
        self.assertEqual(self.post("growth:pay", {"lang": "tr", **self.form("buy")}, args=[self.theirs.pk])["Location"], self.stripe.pages[-1].url)
        self.assertEqual(self.stripe.pages[-1].cancel_url, settings.SITE_URL + account_path("account", "tr", canceled=1))
        self.member("x@example.com", self.client)
        self.assertEqual(self.post("growth:pay", {"lang": "en", **self.form("buy")}, args=[self.theirs.pk])["Location"], account_path("account", "en"))
        self.assertEqual(len(self.stripe.pages), 1)

    def test_while_cloudflare_cannot_be_asked_nobody_opens_an_account_on_the_way_to_a_payment(self):
        self.press()
        self.sign_up()
        self.web.down = True
        with self.assertLogs("apps.core.turnstile", "WARNING"):
            for answer in (self.type_code(), self.another_code(), self.sign_up("other@example.com", self.client_class())):
                self.assertSays(answer, "err_later", status_code=400)
        self.web.down = False
        self.assertEqual(([m.to for m in mail.outbox if "DİKKAT" not in m.subject], self.stripe.calls), ([[BUYER]], []))
        self.assertEqual(self.type_code()["Location"], self.stripe.pages[-1].url)          # the code was not used up by that

    def test_each_form_needs_a_token_of_its_own_kind(self):
        self.press()
        for wrong in ("", self.web.token("contact"), self.web.token("buy")):
            self.assertContains(self.sign_up(**{"cf-turnstile-response": wrong}), escape(ui("en")["err_again"]), status_code=400)
        self.assertFalse(mail.outbox)
        self.sign_up()
        for wrong in ("", self.web.token("signup"), self.web.token("buy")):
            self.assertContains(self.type_code(**{"cf-turnstile-response": wrong}), escape(ui("en")["err_again"]), status_code=400)
            self.assertContains(self.another_code(**{"cf-turnstile-response": wrong}), escape(ui("en")["err_again"]), status_code=400)
        here, self.web.hostname = self.web.hostname, "elsewhere.example"           # a page of the attacker's own makes the token
        self.assertEqual(self.type_code().status_code, 400)
        self.web.hostname = here
        self.assertEqual((len(mail.outbox), self.stripe.calls), (1, []))
        self.assertEqual(self.type_code()["Location"], self.stripe.pages[-1].url)


class Code(Way):
    """The six digits that confirm an address."""

    def answer(self, response, error, **fill):
        self.assertContains(response, escape(ui("en")[error]), status_code=400)
        self.assertIsNone(self.signed_in())

    def test_a_wrong_code_and_five_of_them(self):
        self.sign_up()
        right = self.newest_code()
        wrong = "111111" if right != "111111" else "222222"
        for _ in range(limits.CODE_TRIES - 1):
            self.answer(self.type_code(wrong), "err_code")
        self.answer(self.type_code(wrong), "err_code_tries")
        self.answer(self.type_code(right), "err_code_tries")            # too late: the sixth try, although it is the right one
        cache.clear()                                                   # a restart gives no new tries
        self.answer(self.type_code(right), "err_code_tries")
        self.assertFalse(User.objects.exists())
        self.assertEqual(self.another_code()["Location"], account_path("signup_code", "en", sent=1))
        self.assertContains(self.client.get(account_path("signup_code", "en", sent=1)), escape(ui("en")["code_sent"]))
        self.assertEqual(self.type_code()["Location"], account_path("account", "en"))

    def test_the_fifth_try_may_be_the_right_one(self):
        self.sign_up()
        for _ in range(limits.CODE_TRIES - 1):
            self.type_code("000000" if self.newest_code() != "000000" else "000001")
        self.assertEqual(self.type_code().status_code, 303 if purchase.KEY in self.client.session else 302)
        self.assertEqual(self.signed_in().email, BUYER)

    def test_many_tries_in_the_same_second_are_many(self):
        """Two answers can be on their way with the same session: the count is not only in there."""
        self.sign_up()
        before = dict(self.client.session["confirming"])
        for _ in range(limits.CODE_TRIES):
            session = self.client.session
            session["confirming"] = before
            session.save()
            self.type_code("000000" if self.newest_code() != "000000" else "000001")
        session["confirming"] = before
        session.save()
        self.answer(self.type_code(), "err_code_tries")

    def test_an_old_code(self):
        self.sign_up()
        code = self.newest_code()
        with in_a_while(limits.CODE_WORKS_FOR + 5):
            self.answer(self.type_code(code), "err_code_old")
            self.another_code()
            self.answer(self.type_code(code), "err_code")               # the one before the new one
            self.assertEqual(self.type_code().status_code, 302)
        self.assertEqual(self.signed_in().email, BUYER)

    def test_a_code_works_until_its_time_is_over(self):
        self.sign_up()
        with in_a_while(limits.CODE_WORKS_FOR - 30):
            self.assertEqual(self.type_code().status_code, 302)

    def test_a_code_used_twice(self):
        self.press()
        self.sign_up()
        code = self.newest_code()
        self.assertEqual(self.type_code(code)["Location"], self.stripe.pages[-1].url)
        self.assertEqual(self.type_code(code)["Location"], account_path("account", "en"))       # nothing waits for a code any more
        self.client.logout()
        self.assertEqual(self.type_code(code)["Location"], account_path("signup", "en"))
        self.assertIsNone(self.signed_in())
        self.assertEqual((User.objects.count(), len(self.stripe.pages)), (1, 1))

    def test_what_is_no_code_costs_no_try(self):
        self.sign_up()
        for typed in ("", "12345", "1234567", "abcdef"):
            page = self.type_code(typed or " ")
            self.assertEqual(page.status_code, 400)
        self.assertContains(self.type_code("12345"), escape(ui("en")["err_code_digits"]), status_code=400)
        self.assertEqual(self.client.session["confirming"]["tries"], 0)
        code = self.newest_code()
        self.assertEqual(self.type_code(f" {code[:3]} {code[3:]} ").status_code, 302)           # as some mail programs show it

    def test_three_codes_an_hour_for_one_mailbox(self):
        self.sign_up()
        self.another_code()
        self.another_code()
        code = self.newest_code()
        self.assertEqual(len(mail.outbox), limits.CODES_PER_ADDRESS_AN_HOUR)
        self.answer(self.another_code(), "err_codes")
        self.assertEqual(self.sign_up()["Location"], account_path("signup_code", "en"))         # typed again: the newest email still counts
        stranger = self.client_class()
        for same in (BUYER, "Buyer@Example.com", "buyer+offers@example.com"):
            self.assertContains(self.sign_up(same, stranger), escape(ui("en")["err_codes"]), status_code=400)
        self.assertEqual(len(mail.outbox), limits.CODES_PER_ADDRESS_AN_HOUR)
        self.assertEqual(self.type_code(code).status_code, 302)
        self.assertEqual({codes._inbox(a) for a in ("a.b.c@gmail.com", "abc+1@gmail.com", "ABC@googlemail.com")}, {"abc@gmail.com"})
        self.assertNotEqual(codes._inbox("a.b@example.com"), codes._inbox("ab@example.com"))
        with in_a_while(limits.HOUR + 5):
            self.assertEqual(self.sign_up("buyer+later@example.com", self.client_class()).status_code, 303)

    @override_settings(LEAD_NOTIFY_EMAILS=["team@example.com"], GROWTH_NOTIFY_EMAILS=[])
    def test_codes_for_one_visitor_and_for_the_whole_site(self):
        for n in range(limits.CODES_PER_VISITOR_AN_HOUR):
            self.assertEqual(self.sign_up(f"a{n}@example.com", self.client_class()).status_code, 303)
        self.assertSays(self.sign_up("more@example.com"), "err_rate", status_code=400)
        for n in range(limits.CODES_PER_VISITOR_AN_HOUR, limits.CODES_ON_THE_SITE_AN_HOUR):
            self.assertEqual(self.sign_up(f"a{n}@example.com", self.client_class(), HTTP_CF_CONNECTING_IP=f"198.51.100.{n}").status_code, 303)
        self.assertEqual(len(mail.outbox), limits.CODES_ON_THE_SITE_AN_HOUR)
        with self.assertLogs("apps.growth.codes", "WARNING"):
            for n in range(3):
                page = self.sign_up("more@example.com", HTTP_CF_CONNECTING_IP=f"203.0.113.{n}")
        self.assertSays(page, "err_mail", status_code=400)              # Google and WhatsApp are still open
        self.assertEqual([m.to for m in mail.outbox[limits.CODES_ON_THE_SITE_AN_HOUR:]], [["team@example.com"]])       # told once

    def test_only_a_hash_of_the_code_and_of_the_password_is_kept(self):
        self.sign_up()
        code, kept = self.newest_code(), self.client.session["confirming"]
        self.assertNotIn(code, str(kept))
        self.assertNotIn(PASSWORD, str(kept))
        self.assertRegex(kept["code"], r"^[0-9a-f]{64}$")
        with mock.patch.object(codes, "constant_time_compare", wraps=codes.constant_time_compare) as compared:
            self.type_code()
        compared.assert_called_once()
        self.assertTrue(User.objects.get().check_password(PASSWORD))

    def test_a_code_belongs_to_one_browser_and_one_address(self):
        """An attacker has a browser of their own, their own inbox, and here even both sessions to write in."""
        self.sign_up("victim@example.com")                       # the victim opens an account
        victims_code = self.newest_code("victim@example.com")
        attacker = self.client_class()
        self.sign_up("attacker@example.com", attacker)
        own_code = self.newest_code("attacker@example.com")
        # the victim's code is nothing in the attacker's browser
        self.assertContains(self.type_code(victims_code, attacker), escape(ui("en")["err_code"]), status_code=400)
        # the attacker's session says "victim" now, and the attacker knows the code of that session
        session = attacker.session
        session["confirming"] = {**session["confirming"], "email": "victim@example.com"}
        session.save()
        self.assertContains(self.type_code(own_code, attacker), escape(ui("en")["err_code"]), status_code=400)
        # the victim's session is written to: the attacker's address, or the attacker's whole sign-up under the victim's name
        whole = {**attacker.session["confirming"], "tries": 0}
        for planted in ({**self.client.session["confirming"], "email": "attacker@example.com"}, whole):
            session = self.client.session
            session["confirming"] = planted
            session.save()
            self.assertContains(self.type_code(victims_code), escape(ui("en")["err_code"]), status_code=400)
        self.assertFalse(User.objects.exists())

    def test_a_sign_up_does_not_follow_into_another_account(self):
        self.sign_up("other@example.com")
        code = self.newest_code("other@example.com")
        user = self.account(confirmed=False)
        session = self.client.session
        waiting = dict(session["confirming"])
        self.client.force_login(user)
        session = self.client.session
        session["confirming"] = waiting
        session.save()
        self.assertEqual(self.type_code(code)["Location"], account_path("account", "en"))
        self.assertFalse(Customer.objects.get(user=user).email_verified)
        self.assertFalse(User.objects.filter(username="other@example.com").exists())
        # and the code of an account is nothing after signing out
        self.press()
        self.assertEqual(self.client.session["confirming"]["user"], user.pk)
        own, waiting = self.newest_code(), dict(self.client.session["confirming"])
        self.client.logout()
        session = self.client.session
        session["confirming"] = waiting
        session.save()
        self.assertEqual(self.type_code(own)["Location"], account_path("signup", "en"))
        self.assertIsNone(self.signed_in())

    def test_an_account_that_appears_while_the_code_is_on_its_way(self):
        """Somebody makes one with that address on our other site, with a password of their own: the code went to the owner."""
        self.sign_up(password="the-owners-password-1")
        made = User.objects.create_user(BUYER, BUYER, "a-strangers-password-1")
        Customer.objects.create(user=made, site="elsewhere.example")
        self.type_code()
        made.refresh_from_db()
        self.assertEqual(self.signed_in(), made)
        self.assertTrue(made.check_password("the-owners-password-1"))
        self.assertTrue(Customer.objects.get().email_verified)

    def test_the_code_page_in_both_languages_and_without_a_sign_up(self):
        for code in UI:
            browser = self.client_class()
            self.assertEqual(browser.get(account_path("signup_code", code))["Location"], account_path("signup", code))
            self.assertEqual(self.type_code("123456", browser, lang=code)["Location"], account_path("signup", code))
            self.sign_up(f"{code}@example.com", browser, lang=code)
            sent = mail.outbox[-1]
            self.assertIn(self.newest_code(f"{code}@example.com"), sent.subject)
            self.assertIn(settings.SITE_URL, sent.body)
            self.assertNotIn("{", sent.subject + sent.body)
            page = browser.get(account_path("signup_code", code)).content.decode()
            for key in ("code_title", "f_code", "code_submit", "code_again", "code_other", "code_help"):
                self.assertIn(escape(ui(code)[key]), page, (code, key))


class KnownAddress(Way):
    """Nobody finds out on the sign-up page who is a customer."""

    def page_after(self, email, browser):
        """The sign-up page's answer and the page after it, without the address and what changes at every visit."""
        answer = self.sign_up(email, browser)
        page = browser.get(answer["Location"]).content.decode()
        page = re.sub(r'(name="(?:stamp|csrfmiddlewaretoken)" value=")[^"]*', r"\1", page.replace(email, "ADDRESS"))
        return answer.status_code, answer["Location"], page

    def test_the_page_is_the_same_and_the_mailbox_gets_the_way_in(self):
        user = self.account()
        new, known = self.client_class(), self.client_class()
        self.assertEqual(self.page_after("somebody@example.com", new), self.page_after(BUYER, known))
        self.assertEqual([m.to for m in mail.outbox], [["somebody@example.com"], [BUYER]])
        sent = mail.outbox[-1]
        self.assertEqual(sent.subject, notifications.KNOWN_SUBJECT["en"])
        self.assertNotRegex(sent.body.replace(settings.SITE_URL, ""), r"\b\d{6}\b")
        self.assertIn(settings.SITE_URL + reverse("growth:login"), sent.body)
        # wrong codes read the same, and there is no right one
        for browser, email in ((new, "somebody@example.com"), (known, BUYER)):
            code = "111111" if email == BUYER or self.newest_code(email) != "111111" else "222222"
            for n in range(limits.CODE_TRIES + 1):
                error = "err_code" if n < limits.CODE_TRIES - 1 else "err_code_tries"
                self.assertContains(self.type_code(code, browser), escape(ui("en")[error]), status_code=400)
        self.assertIsNone(self.signed_in(known))
        # the link in the email signs its reader in and sets the password
        link = re.search(r"https?://[^/\s]+(/account/password/\S+)", sent.body)[1]
        reader = self.client_class()
        self.assertEqual(reader.post(link, {"password": "chosen-again-1"}).status_code, 302)
        self.assertEqual(self.signed_in(reader), user)

    def test_not_even_with_every_code_there_is(self):
        """The digits for a known address are never right: they were not sent to anybody."""
        self.account()
        with mock.patch.object(codes.secrets, "randbelow", return_value=123456):
            self.sign_up()
        self.assertContains(self.type_code("123456"), escape(ui("en")["err_code"]), status_code=400)
        self.assertIsNone(self.signed_in())

    def test_the_limits_are_the_same_too(self):
        self.account()
        for email in ("somebody@example.com", BUYER):
            browser = self.client_class()
            answers = [self.sign_up(email, self.client_class() if n else browser, HTTP_CF_CONNECTING_IP=f"198.51.100.{n}").status_code for n in range(4)]
            self.assertEqual(answers, [303, 303, 303, 400], email)

    def test_an_account_the_team_switched_off_gets_no_email_and_the_page_does_not_tell(self):
        User.objects.filter(pk=self.account().pk).update(is_active=False)
        self.assertEqual(self.page_after("somebody@example.com", self.client_class()), self.page_after(BUYER, self.client_class()))
        self.assertEqual([m.to for m in mail.outbox], [["somebody@example.com"]])
        self.assertEqual(self.with_google()["Location"], account_path("signup", "en", google="failed"))


@override_settings(EMAIL_BACKEND=RESEND, RESEND_API_KEY="re_test", LEAD_NOTIFY_EMAILS=["team@example.com"], GROWTH_NOTIFY_EMAILS=[])
class MailTrouble(Way):
    """The mail service does not take an email of ours, and that says why."""

    NOT_VERIFIED = (403, '{"name": "validation_error", "message": "The domain is not verified. Please, add and verify your domain"}')
    # Whoever the email is for: our key, our domain, our own address, the quota, an outage, no answer at all.
    FOR_ALL = ((401, '{"message": "API key is invalid"}'), NOT_VERIFIED, (422, '{"message": "Invalid `from` field."}'),
               (429, '{"name": "daily_quota_exceeded"}'), (429, '{"name": "monthly_quota_exceeded"}'), (500, ""), None)
    # Only this email: a busy second, or something about it that we don't know.
    THIS_ONE = ((429, '{"name": "rate_limit_exceeded"}'), (400, "{}"), (451, '{"name": "security_error"}'))

    def refuses(self, answer=NOT_VERIFIED):
        self.web.resend = answer
        return self.assertLogs("apps", "ERROR")

    def assertOtherWays(self, page, lang="en"):
        """The note says that the fault is ours, and the page leads to Google and to WhatsApp. No account, no payment page."""
        self.assertContains(page, escape(ui(lang)["err_mail"]), status_code=400)
        self.assertContains(page, "https://wa.me/", status_code=400)
        self.assertContains(page, escape(reverse("growth:google") + f"?lang={lang}&from=signup"), status_code=400)

    def new_codes(self):
        """Emails go out again, to the outbox of the tests."""
        return override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")

    # --- refused, whoever it is for: a new address goes on without the code ------------------------

    def test_a_new_address_goes_straight_to_the_payment_page(self):
        for n, (answer, (kind, code)) in enumerate(zip(self.FOR_ALL, itertools.cycle(BUTTONS))):
            with self.subTest(answer=answer, kind=kind, code=code):
                browser, email, ip = self.client_class(), f"new{n}@example.com", {"HTTP_CF_CONNECTING_IP": f"198.51.100.{n}"}
                self.assertEqual(self.press(kind, code, browser, plan="pro" if kind == "package" else "spark", **ip)["Location"], account_path("signup", code))
                with self.refuses(answer):
                    arrived = self.sign_up(email, browser, lang=code, **ip)
                page, user = self.stripe.pages[-1], User.objects.get(username=email)
                self.assertEqual((arrived.status_code, arrived["Location"], len(self.stripe.pages)), (303, page.url, n + 1))
                self.assertEqual((page.user, self.stripe.customers[page.customer].email, page.metadata["address"]), (user, email, "unconfirmed"))
                self.assertEqual(page.metadata["plan"], "pro" if kind == "package" else "spark")
                self.assertEqual(self.signed_in(browser), user)
                self.assertTrue(user.check_password(PASSWORD))
                customer = Customer.objects.get(user=user)
                self.assertEqual((customer.site, customer.email_verified, customer.lang), (SITE_KEY, False, code))      # honest: the other site reads it
                self.assertNotIn("confirming", browser.session)

    def test_without_a_key_on_the_live_site_too(self):
        """No RESEND_API_KEY: emails are printed, and on the live site that is no way to get a code."""
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.console.EmailBackend", ON_A_COMPUTER=False), \
                mock.patch("sys.stdout"), self.assertLogs("apps", "ERROR"):
            self.press()
            self.web.takes_our_mail = lambda: False
            self.assertEqual(self.sign_up()["Location"], self.stripe.pages[-1].url)

    def test_an_address_with_something_in_it_does_not(self):
        """An account, here or on the other site, or a paid website plan: only its owner gets to that, with a password, Google or a
        code. What was chosen waits."""
        here, there = self.account("here@example.com"), User.objects.create_user("there@example.com", "there@example.com", PASSWORD)
        Customer.objects.create(user=there, site="elsewhere.example")
        self.account("halfway@example.com", confirmed=False)
        Lead.objects.create(name="Dentist", email="clinic@example.com", plan="spark", paid=True, lang="en")
        for n, email in enumerate((here.email, there.email, "halfway@example.com", "clinic@example.com", "Clinic@Example.com")):
            for code in UI:
                browser = self.client_class()
                self.press(lang=code, client=browser)
                with self.refuses(self.FOR_ALL[n]):
                    page = self.sign_up(email, browser, lang=code, password="a-guess-12345", HTTP_CF_CONNECTING_IP=f"198.51.100.{n}")
                self.assertOtherWays(page, code)
                self.assertContains(page, "$149.99", status_code=400)
                self.assertIsNone(self.signed_in(browser))
        self.assertEqual((self.stripe.calls, User.objects.count()), ([], 3))
        self.assertTrue(User.objects.get(pk=here.pk).check_password(PASSWORD))
        self.assertEqual(self.with_google("clinic@example.com", browser)["Location"], self.stripe.pages[-1].url)     # and Google does lead on

    def test_somebody_was_quicker_with_the_same_address(self):
        """The account appears between our look and our hand: it is somebody else's, and nobody is signed in to it."""
        self.press()
        self.account()
        with mock.patch.object(codes, "unclaimed", return_value=True), self.refuses():
            self.assertOtherWays(self.sign_up(password="another-password-1"))
        self.assertIsNone(self.signed_in())
        self.assertEqual(self.stripe.calls, [])

    def test_the_hourly_limits_are_no_way_around_the_code(self):
        """What we stop ourselves stays stopped, whatever the mail service says at the moment."""
        full = {"codes:visitor:127.0.0.1": limits.CODES_PER_VISITOR_AN_HOUR, f"codes:address:{BUYER}": limits.CODES_PER_ADDRESS_AN_HOUR,
                "codes:site": limits.CODES_ON_THE_SITE_AN_HOUR}
        self.press()
        for name, says in zip(full, ("err_rate", "err_codes", "err_mail")):
            for answer in ((200, "{}"), *self.FOR_ALL):
                cache.clear()
                cache.set(f"guard:{name}", full[name], limits.HOUR)
                self.web.resend = answer
                page = self.sign_up()
                self.assertContains(page, escape(ui("en")[says]), status_code=400)
                self.assertNotIn("confirming", self.client.session)
        self.assertEqual((User.objects.count(), self.stripe.calls), (0, []))
        # the same for the owner of an account whose address nobody has confirmed
        self.client.force_login(self.account(confirmed=False))
        for name, error in zip(full, ("rate", "codes", "mail")):
            cache.clear()
            cache.set(f"guard:{name}", full[name], limits.HOUR)
            self.assertEqual(self.press()["Location"], account_path("signup_code", "en", error=error))
        self.assertEqual(self.stripe.calls, [])

    def test_this_one_email_refused_is_no_way_around_it_either(self):
        self.press()
        for answer in self.THIS_ONE:
            with self.refuses(answer):
                page = self.sign_up()
            self.assertOtherWays(page)
            self.assertContains(page, "$149.99", status_code=400)
            self.assertNotIn("confirming", self.client.session)
        self.assertEqual((User.objects.count(), self.stripe.calls), (0, []))
        self.web.resend = (200, "{}")
        self.assertEqual(self.sign_up().status_code, 303)                         # none of those counted as a code for this address
        self.assertEqual(self.with_google()["Location"], self.stripe.pages[-1].url)

    def test_the_code_comes_back_by_itself(self):
        """With the first email that goes out: for the next visitor at once, and for an account opened without one at its next press."""
        self.press()
        with self.refuses():
            self.sign_up()
        with self.new_codes():
            other = self.client_class()
            self.press(client=other)
            self.assertEqual(self.sign_up("other@example.com", other)["Location"], account_path("signup_code", "en"))
            self.assertIsNone(self.signed_in(other))
            with in_a_while(limits.NO_CODE_IS_GOOD_FOR + 1):
                self.assertEqual(self.press("website")["Location"], account_path("signup_code", "en"))
                self.assertEqual(len(self.stripe.pages), 1)
                self.assertEqual(self.type_code()["Location"], self.stripe.pages[-1].url)
        self.assertEqual((len(self.stripe.pages), "address" in self.stripe.pages[-1].metadata), (2, False))
        self.assertTrue(Customer.objects.get(user=self.signed_in()).email_verified)

    def test_an_account_nobody_has_confirmed_goes_on_too(self):
        """Signed in again later, with the password: the press tries to send the code first, and the account goes on when it is refused."""
        user = self.account(confirmed=False)
        self.sign_in()
        for kind, code in BUTTONS:
            with in_a_while(len(self.stripe.pages) * (limits.NO_CODE_IS_GOOD_FOR + 1)):
                asked = len(self.web.mails)
                with self.refuses():
                    self.assertEqual(self.press(kind, code)["Location"], self.stripe.pages[-1].url)
                self.assertEqual(self.web.mails[asked]["to"], [BUYER])
        self.assertEqual((len(self.stripe.pages), {page.user for page in self.stripe.pages}), (3, {user}))
        self.assertNotIn("confirming", self.client.session)
        self.assertFalse(Customer.objects.get(user=user).email_verified)

    def test_the_last_door_shuts_again(self):
        user = self.account(confirmed=False)
        buyer = billing.Buyer(user, self.stripe.customers_create({"email": BUYER, "metadata": {"user_id": str(user.pk)}}).id, "mark", True)
        self.web.resend = self.NOT_VERIFIED
        with self.assertRaises(PermissionDenied):
            billing.open_page(buyer, {"metadata": {}})
        backends.let_go_on_without_code(user)
        self.web.accepted.append("buy")
        billing.open_page(buyer, {"metadata": {}})
        with in_a_while(limits.NO_CODE_IS_GOOD_FOR + 1), self.assertRaises(PermissionDenied):
            billing.open_page(buyer, {"metadata": {}})
        backends.let_go_on_without_code(user)
        user.is_active = False
        with self.assertRaises(PermissionDenied):
            billing.open_page(buyer, {"metadata": {}})

    def test_lower_limits_for_these_accounts(self):
        opens = lambda client, **over: (parse_qs(urlsplit(self.press("website", client=client, **over)["Location"]).query).get("error") or [True])[0]      # noqa: E731
        self.web.resend, everybody = self.NOT_VERIFIED, []

        def somebody(ip):
            browser = self.client_class(HTTP_CF_CONNECTING_IP=ip)
            self.press("website", client=browser)
            answer = self.sign_up(f"a{len(everybody)}@example.com", browser)
            everybody.append(browser)
            return browser, "stripe.test" in answer.get("Location", "")

        first, on_stripe = somebody("198.51.100.1")
        self.assertTrue(on_stripe)
        self.assertEqual([opens(first) for _ in range(3)], [True, True, "pages"])                       # 3 for an account
        self.assertEqual([somebody("198.51.100.1")[1] for _ in range(3)], [True, False, False])        # 4 for a visitor, and 3 accounts
        self.assertEqual((User.objects.count(), len(self.stripe.pages)), (3, 4))
        for n in range(2, 8):
            self.assertTrue(somebody(f"198.51.100.{n}")[1])
        late, on_stripe = somebody("198.51.100.8")                                                       # 10 for all of them together
        self.assertEqual((on_stripe, len(self.stripe.pages)), (False, 10))
        self.assertSays(late.get("/websites/?error=payment"), "err_payment")
        member = self.client_class(HTTP_CF_CONNECTING_IP="203.0.113.5")
        self.member("member@example.com", member)
        self.assertIs(opens(member), True)                                                               # a confirmed account has the limits of every day
        cache.clear()                                                                                    # a restart forgets our counts: Stripe has them
        self.assertEqual([opens(first), opens(late)], ["pages", "payment"])
        for page in self.stripe.pages[4:6]:                                                              # a sale is no try
            self.event("checkout.session.completed", self.stripe.pay(page).to_dict())
        self.assertIs(opens(late), True)

    def test_twenty_accounts_an_hour_for_the_whole_site(self):
        self.web.resend = self.NOT_VERIFIED
        for n in range(limits.NO_CODE_ACCOUNTS_ON_THE_SITE_AN_HOUR):
            self.assertEqual(self.sign_up(f"a{n}@example.com", self.client_class(), HTTP_CF_CONNECTING_IP=f"198.51.100.{n}")["Location"], account_path("account", "en"))
        self.assertOtherWays(self.sign_up(HTTP_CF_CONNECTING_IP="203.0.113.1"))
        self.assertEqual(User.objects.count(), 20)

    def test_the_bot_check_stays_in_front(self):
        self.web.resend = self.NOT_VERIFIED
        self.press()
        self.assertEqual(self.sign_up(**{"cf-turnstile-response": ""}).status_code, 400)
        self.assertEqual(self.sign_up(**{"cf-turnstile-response": self.web.token("contact")}).status_code, 400)
        with mock.patch.object(turnstile, "verify", return_value=(turnstile.UNREACHABLE, "cloudflare unreachable")):
            self.assertEqual(self.sign_up().status_code, 400)
        self.assertEqual((User.objects.count(), self.stripe.calls, self.web.mails), (0, [], []))

    def test_the_log_says_it_once_an_hour_and_why(self):
        """No email can say it: a note to the team would be refused too, and a visitor would wait for that."""
        with self.refuses() as said:
            for n in range(3):
                self.sign_up(f"a{n}@example.com", self.client_class())
        lines = [line for line in said.output if "without a code until they go out again" in line]
        self.assertEqual(len(lines), 1)
        self.assertIn("Resend error 403", lines[0])
        self.assertIn("The domain is not verified", lines[0])
        self.assertEqual([m["to"] for m in self.web.mails], [[f"a{n}@example.com"] for n in range(3)])

    def test_a_strangers_password_ends_when_the_owner_comes(self):
        """Without a code anybody can open an account with somebody's address. Whoever owns the address gets it: by Google, by the
        emailed link, or with a code that was on its way. The stranger is signed out and their password is good for nothing."""
        google = lambda browser: self.with_google(client=browser)                                                       # noqa: E731

        def link(browser):
            self.post("growth:reset", {"lang": "en", "email": BUYER, **self.form("reset")}, browser)
            return browser.post(re.search(r"https?://[^/]+(/\S+)", mail.outbox[-1].body)[1], {"password": "the-owners-password-1"})

        for way in (google, link):
            User.objects.all().delete()
            cache.clear()
            stranger, owner = self.client_class(), self.client_class()
            self.press(client=stranger)
            with self.refuses():
                self.sign_up(client=stranger, password="a-strangers-password-1")
            self.assertEqual(stranger.get(account_path("account", "en")).status_code, 200)
            with self.new_codes():
                self.assertEqual(way(owner).status_code, 302)
            self.assertEqual(owner.get(account_path("account", "en")).status_code, 200)
            self.assertEqual(stranger.get(account_path("account", "en")).status_code, 302)
            self.assertFalse(User.objects.get().check_password("a-strangers-password-1"))
            self.assertTrue(Customer.objects.get().email_verified)
        User.objects.all().delete()
        cache.clear()
        stranger, owner = self.client_class(), self.client_class()
        with self.new_codes():
            self.sign_up(client=owner, password="the-owners-password-1")
        with self.refuses():
            self.sign_up(client=stranger, password="a-strangers-password-1")
        self.type_code(client=owner)
        self.assertEqual((self.signed_in(owner), Customer.objects.get().email_verified), (User.objects.get(), True))
        self.assertTrue(User.objects.get().check_password("the-owners-password-1"))
        self.assertEqual(stranger.get(account_path("account", "en")).status_code, 302)

    def test_a_buyer_without_a_code_gets_in_again_and_hears_of_no_receipt(self):
        """Paid, and none of our emails went out: the page after the payment doesn't promise one, the admin says why, and the
        password still opens the account."""
        promise = escape(ui("en")["success_email"].split("{")[0])
        self.press()
        with self.refuses():
            self.sign_up()
            page = self.pays()
        self.assertContains(page, "@your.brand")
        self.assertNotContains(page, promise)
        self.assertIn("Müşteri: Resend error 403", AgencySubscription.objects.get().mail_error)
        self.client.logout()
        self.assertEqual(self.sign_in()["Location"], account_path("account", "en"))
        self.assertContains(self.client.get(account_path("account", "en")), "@your.brand")
        self.web.resend = (200, "{}")
        other = self.client_class()
        self.member("other@example.com", other)
        self.press(client=other)
        self.assertContains(self.pays(other), promise)

    # --- the rest ----------------------------------------------------------------------------------

    def test_an_address_the_mail_service_calls_invalid(self):
        with self.refuses((422, '{"name": "validation_error", "message": "Invalid `to` field. The email address needs to follow the `email@example.com` format."}')):
            page = self.sign_up()
        self.assertContains(page, escape(ui("en")["err_address"]), status_code=400)
        self.assertContains(page, "data-form-errors", status_code=400)
        self.assertNotContains(page, escape(ui("en")["err_mail"]), status_code=400)
        self.assertFalse(User.objects.exists())

    def test_a_new_code_that_cannot_be_sent_leaves_the_old_one_working(self):
        with self.new_codes():
            self.press()
            self.sign_up()
        with self.refuses():
            page = self.another_code()
        self.assertOtherWays(page)
        self.assertEqual(self.type_code()["Location"], self.stripe.pages[-1].url)

    def test_an_account_whose_code_cannot_be_sent_sees_why(self):
        self.client.force_login(self.account(confirmed=False))
        with self.refuses(self.THIS_ONE[0]):
            answer = self.press()
        self.assertEqual(answer["Location"], account_path("signup_code", "en", error="mail"))
        self.assertContains(self.client.get(answer["Location"]), escape(ui("en")["err_mail"]))
        self.assertEqual(self.stripe.calls, [])
        self.web.resend = (200, "{}")
        self.assertEqual(self.another_code()["Location"], account_path("signup_code", "en", sent=1))


class Wording(SimpleTestCase):
    def test_the_two_emails_of_the_sign_up_page_follow_the_house_rules(self):
        """They are the only emails in Turkish, and check_copy reads only what stands on the pages."""
        for texts in (notifications.CODE_SUBJECT, notifications.CODE_BODY, notifications.KNOWN_SUBJECT, notifications.KNOWN_BODY):
            self.assertEqual(set(texts), set(UI))
            for text in texts.values():
                for what, pattern in validate.FORBIDDEN:
                    self.assertNotRegex(text, re.compile(pattern, re.I), what)
                self.assertNotRegex(text, "[!—–]")
        for kind in ("BODY", "SUBJECT"):
            en, tr = getattr(notifications, f"KNOWN_{kind}")["en"], getattr(notifications, f"KNOWN_{kind}")["tr"]
            self.assertEqual(sorted(re.findall(r"\{\w+\}", en)), sorted(re.findall(r"\{\w+\}", tr)))

    def test_the_site_no_longer_says_that_the_account_comes_after_the_payment(self):
        """Everything a visitor can read, in both languages: the account comes first."""
        old = re.compile(r"(no account (is )?(needed|required)|without an account|account (is )?(opened|made|created) (for you )?after|"
                         r"hesap (gerekmez|gerekmiyor|istemez)|hesap açmadan (öde|satın|sipariş|başla)|hesabınız ödemeden sonra|ödemeden sonra hesab)", re.I)
        for code in UI:
            for tree in (PAGES[code], LEGAL[code], CHROME[code], UI[code]):
                for path, text in validate._strings(tree):
                    self.assertNotRegex(text, old, f"{code} {path}")


@override_settings(LEAD_NOTIFY_EMAILS=["team@example.com"], GROWTH_NOTIFY_EMAILS=[])
class Limits(Way):
    """How many payment pages there are. This worker's memory counts them, and Stripe counts them again: cache.clear() is
    what a restart does to the first count."""

    def opens(self, client=None, kind="package", **over):
        """One more press: True when a payment page opened, else what the page says (?error=)."""
        made = len(self.stripe.pages)
        answer = self.press(kind, client=client, **over)
        self.last = answer["Location"]
        return True if len(self.stripe.pages) > made else parse_qs(urlsplit(self.last).query).get("error", [""])[0]

    def somebody(self, name):
        browser = self.client_class()
        self.member(f"{name}@example.com", browser)
        return browser

    def test_four_pages_an_hour_for_an_account(self):
        user = self.member()
        self.assertEqual([self.opens(kind=kind) for kind in ("package", "website", "package", "website", "package")], [True] * 4 + ["pages"])
        self.assertEqual(self.last, start_path("en", error="pages"))
        self.assertSays(self.client.get(self.last), "err_pages")
        for forgets in (False, True):       # another browser and another address change nothing, and neither does a restart
            if forgets:
                cache.clear()
            browser = self.client_class()
            browser.force_login(user)
            self.assertEqual(self.opens(browser, "website", HTTP_CF_CONNECTING_IP="198.51.100.7"), "pages")
        self.assertIs(self.opens(self.somebody("else")), True)
        with in_a_while(limits.HOUR + 5):
            self.assertIs(self.opens(), True)

    def test_eight_pages_a_day_for_an_account(self):
        self.member()
        for hour in (0, 2):
            with in_a_while(hour * limits.HOUR):
                self.assertEqual([self.opens() for _ in range(4)], [True] * 4)
        with in_a_while(4 * limits.HOUR):
            self.assertEqual(self.opens(), "pages")
            cache.clear()
            self.assertEqual(self.opens(), "pages")
        with in_a_while(limits.DAY + 5):
            self.assertIs(self.opens(), True)

    def test_six_pages_an_hour_for_one_visitor_whatever_account_they_use(self):
        self.assertEqual([self.opens(self.somebody(f"a{n}")) for n in range(7)], [True] * 6 + ["rate"])
        self.assertSays(self.client.get(self.last), "err_rate")
        cache.clear()
        self.assertEqual(self.opens(self.somebody("b")), "rate")
        self.assertIs(self.opens(self.somebody("c"), HTTP_CF_CONNECTING_IP="198.51.100.7"), True)

    def test_an_ipv6_connection_is_one_visitor(self):
        addresses = [f"2001:db8:1:2:{n}::1" for n in range(7)]
        self.assertEqual([self.opens(self.somebody(f"a{n}"), HTTP_CF_CONNECTING_IP=ip) for n, ip in enumerate(addresses)], [True] * 6 + ["rate"])
        self.assertIs(self.opens(self.somebody("neighbour"), HTTP_CF_CONNECTING_IP="2001:db8:1:3::1"), True)

    def test_a_page_that_was_paid_counts_no_longer(self):
        """An agency buys for one customer after another: a sale is no try, neither here nor at Stripe."""
        self.member()
        for n in range(max(limits.PAGES_PER_ACCOUNT_A_DAY, limits.PAGES_PER_VISITOR_AN_HOUR) + 1):
            kind = "website" if n % 3 == 2 else "package"
            self.assertIs(self.opens(kind=kind), True, n)
            page = self.stripe.pay(self.stripe.pages[-1], typed=f"brand.{n}")
            if n % 2:
                self.returns(page)
            for _ in range(2):                  # Stripe may tell it twice, before or after they came back
                self.event("checkout.session.completed", page.to_dict())
            if n == 4:
                cache.clear()
        self.assertEqual((AgencySubscription.objects.filter(status="active").count(), Lead.objects.filter(paid=True).count()), (6, 3))
        self.assertEqual([self.opens(plan=size) for size in ("starter", "rising", "pro", "starter", "rising")], [True] * 4 + ["pages"])

    def test_one_open_page_for_one_thing(self):
        """Nobody pays twice from two tabs: a new payment page closes the earlier one for the same package or plan."""
        self.member()
        for kind in ("package", "website", "package", "website"):
            self.assertIs(self.opens(kind=kind), True)
        self.assertEqual([page.status for page in self.stripe.pages], ["expired", "expired", "open", "open"])
        with in_a_while(limits.HOUR + 5):
            self.opens(platform="tiktok")
            self.opens(kind="website", plan="momentum")
        self.assertEqual([page.status for page in self.stripe.pages], ["expired", "expired"] + ["open"] * 4)

    def test_two_tabs_in_the_same_second(self):
        """One press of an account is answered at a time: otherwise each would miss the page the other one opens."""
        user = self.member()
        cache.add(f"pages:opening:{user.pk}", 1, 60)            # the other tab's press is on its way to Stripe
        for kind in ("package", "website"):
            self.assertEqual(self.opens(kind=kind), "again")
        self.assertEqual((self.stripe.calls, AgencySubscription.objects.count()), ([], 0))
        self.assertIs(self.opens(self.somebody("else")), True)
        cache.delete(f"pages:opening:{user.pk}")
        self.assertEqual([self.opens() for _ in range(2)], [True] * 2)

    def test_paid_while_the_earlier_page_was_being_closed(self):
        self.member()
        self.opens()
        page, expire = self.stripe.pages[-1], self.stripe.checkout_sessions_expire

        def paid_first(number):
            self.stripe.pay(page)
            return expire(number)

        with mock.patch.object(self.stripe, "checkout_sessions_expire", paid_first):
            self.opens()
        self.assertEqual((len(self.stripe.pages), self.last), (1, page.success_url.replace("{CHECKOUT_SESSION_ID}", page.id)))

    def test_paid_in_another_tab_a_moment_ago(self):
        """Stripe has the money and its event has not arrived: no second payment page, but the page that says thank you."""
        self.member()
        self.opens()
        page = self.stripe.pay(self.stripe.pages[-1])
        self.assertEqual(AgencySubscription.objects.get().status, "pending")
        self.opens()
        self.assertEqual((len(self.stripe.pages), self.last), (1, page.success_url.replace("{CHECKOUT_SESSION_ID}", page.id)))
        self.assertContains(self.client.get(self.last.removeprefix(settings.SITE_URL)), "@your.brand")
        self.assertEqual(AgencySubscription.objects.get().status, "active")
        self.assertIs(self.opens(), True)           # one more of the same is a package of its own
        self.assertEqual(AgencySubscription.objects.count(), 2)

    def test_forty_pages_an_hour_for_the_whole_site(self):
        customer = self.client_class()
        self.bought(client=customer)
        for n in range(90):         # another site on the same Stripe account is busy: not our pages
            self.stripe.pages.append(Thing(id=f"cs_other_{n}", created=int(time.time()), customer="cus_other", status="open", metadata={"site": "elsewhere.example"}))
        mail.outbox.clear()
        found = [self.opens(self.somebody(f"a{n}"), HTTP_CF_CONNECTING_IP=f"198.51.100.{n}") for n in range(limits.PAGES_ON_THE_SITE_AN_HOUR)]
        self.assertEqual(found, [True] * limits.PAGES_ON_THE_SITE_AN_HOUR)
        self.assertFalse(mail.outbox)
        for n in range(3):
            self.assertEqual(self.opens(self.somebody(f"b{n}"), HTTP_CF_CONNECTING_IP=f"203.0.113.{n}"), "payment")
        self.assertSays(self.client.get(self.last), "err_payment")
        self.assertEqual([m.to for m in mail.outbox], [["team@example.com"]])       # the team hears of it once
        self.assertIn("PAYMENT_PAGES_AN_HOUR", mail.outbox[0].body)
        self.assertIs(self.opens(customer, platform="tiktok"), True)                # whoever has paid here before is let through
        cache.clear()
        self.assertEqual(self.opens(self.somebody("c"), HTTP_CF_CONNECTING_IP="203.0.113.99"), "payment")
        self.assertIs(self.opens(customer, kind="website"), True)
        with in_a_while(limits.HOUR + 5):
            self.assertIs(self.opens(self.somebody("d")), True)

    def test_three_unpaid_packages_for_an_account(self):
        user, dashboard = self.member(), account_path("account", "en", error="unpaid")
        for platform, size in (("instagram", "starter"), ("instagram", "rising"), ("tiktok", "rising")):
            self.assertIs(self.opens(platform=platform, plan=size), True)
        self.assertEqual((self.opens(platform="tiktok", plan="pro"), self.last), ("unpaid", dashboard))
        self.assertContains(self.client.get(dashboard), escape(ui("en")["err_unpaid"]))
        self.assertIs(self.opens(platform="tiktok", plan="rising"), True)                    # one of the three again is no fourth
        unpaid = AgencySubscription.objects.filter(user=user, status="pending")
        self.assertEqual(unpaid.count(), 3)
        with in_a_while(limits.HOUR + 5):
            self.assertIs(self.opens(kind="website"), True)                                  # a website plan leaves no row before it is paid
            self.pays(page=next(p for p in self.stripe.pages if p.metadata["plan"] == "starter"))
            self.assertIs(self.opens(platform="tiktok", plan="pro"), True)                   # one is paid: there is room
        self.assertEqual(unpaid.count(), 3)

    def test_an_unpaid_package_left_alone_for_days_makes_room(self):
        user = self.member()
        sizes = ("starter", "rising", "pro")
        for size in sizes:
            AgencySubscription.objects.create(user=user, email=user.email, plan=size, amount="79.99")
        old = AgencySubscription.objects.get(plan="rising")
        AgencySubscription.objects.filter(pk=old.pk).update(updated_at=timezone.now() - timedelta(seconds=limits.UNPAID_PACKAGE_GIVES_WAY + 60))
        self.assertIs(self.opens(platform="tiktok", plan="pro"), True)
        old.refresh_from_db()
        self.assertEqual((old.status, bool(old.canceled_at)), ("canceled", True))
        self.assertEqual(self.opens(platform="tiktok", plan="starter"), "unpaid")            # the others are of today
        self.assertNotContains(self.client.get(account_path("account", "en")), reverse("growth:pay", args=[old.pk]))

    def test_a_page_that_did_not_open_counts_for_nothing(self):
        self.member()
        self.stripe.down = True
        with self.assertLogs("apps.growth.purchase", "ERROR"):
            self.assertEqual([self.opens() for _ in range(5)], ["payment"] * 5)
        self.stripe.down = False
        self.assertEqual([self.opens() for _ in range(5)], [True] * 4 + ["pages"])

    def test_every_number_stands_in_one_place(self):
        """The owner reads and changes them in limits.py; nobody hides a second set in the code."""
        self.assertEqual((limits.PAGES_PER_ACCOUNT_AN_HOUR, limits.PAGES_PER_ACCOUNT_A_DAY, limits.PAGES_PER_VISITOR_AN_HOUR, limits.PAGES_ON_THE_SITE_AN_HOUR,
                          limits.UNPAID_PACKAGES_PER_ACCOUNT, limits.REFUSED_CARDS_STOP, limits.REFUSED_CARDS_CLOSE), (4, 8, 6, 40, 3, 3, 5))
        self.assertEqual((limits.CODE_WORKS_FOR, limits.CODE_TRIES, limits.CODES_PER_ADDRESS_AN_HOUR, limits.PAGE_IS_OPEN_FOR), (900, 5, 3, 2700))
        self.assertEqual((limits.NO_CODE_PAGES_PER_ACCOUNT_AN_HOUR, limits.NO_CODE_PAGES_PER_VISITOR_AN_HOUR, limits.NO_CODE_PAGES_ON_THE_SITE_AN_HOUR,
                          limits.NO_CODE_ACCOUNTS_PER_VISITOR_AN_HOUR, limits.NO_CODE_ACCOUNTS_ON_THE_SITE_AN_HOUR), (3, 4, 10, 3, 20))


@override_settings(LEAD_NOTIFY_EMAILS=["team@example.com"], GROWTH_NOTIFY_EMAILS=[])
class RefusedCards(Way):
    def setUp(self):
        super().setUp()
        self.member()
        self.press()
        self.page = self.stripe.pages[-1]
        self.customer = self.page.customer

    def refused(self, *seconds_ago, **how):
        for seconds in seconds_ago:
            self.stripe.refuse(self.customer, seconds, **how)

    def stopped(self, kind="package"):
        """A press of a customer whose cards were refused: True when no payment page opens and the page says why."""
        made = len(self.stripe.pages)
        answer = self.press(kind)
        if len(self.stripe.pages) > made:
            return False
        self.assertIn("error=refused", answer["Location"])
        page = self.client.get(answer["Location"])
        self.assertContains(page, escape(ui("en")["err_refused"]))
        self.assertContains(page, "https://wa.me/")
        return True

    def test_three_in_a_day_stop_both_kinds_of_payment_page(self):
        """Without any event of a webhook: Stripe is asked before each page."""
        self.refused(23 * limits.HOUR, 60)
        self.assertFalse(self.stopped())
        self.refused(30)
        for kind in ("package", "website", "package"):
            self.assertTrue(self.stopped(kind))
            cache.clear()
        # somebody else is not concerned
        browser = self.client_class()
        self.member("else@example.com", browser)
        self.press(client=browser)
        self.assertEqual(self.stripe.pages[-1].user.email, "else@example.com")
        with in_a_while(limits.DAY - 60):
            self.assertTrue(self.stopped())
        with in_a_while(limits.DAY + 5):            # a day after the third
            self.assertFalse(self.stopped())

    def test_three_spread_over_more_than_a_day_stop_nothing(self):
        self.refused(26 * limits.HOUR, 25 * limits.HOUR, 60)
        self.assertFalse(self.stopped())

    def test_a_failed_3_d_secure_is_a_refused_card(self):
        self.refused(300, 200, 100, step="3-D Secure")
        self.assertTrue(self.stopped())

    def test_the_webhook_counts_a_refusal_once_and_closes_the_page_at_the_fifth(self):
        for n in range(1, 8):
            events = self.stripe.refuse(self.customer, step="charge" if n % 2 else "3-D Secure")
            self.assertEqual(len(events), 2 if n % 2 else 1)        # a bank's refusal is told in two events
            for kind, obj in events:
                self.assertEqual(self.event(kind, obj).status_code, 200)
            self.assertEqual((n, self.page.status, len(mail.outbox)), (n, "open", 0) if n < 5 else (n, "expired", 1))
        told = mail.outbox[0]
        self.assertEqual(told.to, ["team@example.com"])
        for words in (BUYER, "5 kart denemesi", "ödeme sayfası kapatıldı", self.customer):
            self.assertIn(words, told.subject + told.body)
        self.assertTrue(self.stopped())

    def test_several_failed_tries_on_one_page_count_one_by_one(self):
        """Stripe keeps only the last error of a payment, so three 3-D Secure failures on one page look like one there."""
        [(kind, payment)] = self.stripe.refuse(self.customer, step="3-D Secure")
        for card in ("pm_a", "pm_b", "pm_b", "pm_c"):
            payment["last_payment_error"]["payment_method"] = {"id": card}
            self.event(kind, payment)
        self.assertEqual(len(billing.refused_cards(self.customer)), 1)
        self.assertTrue(self.stopped())

    def test_the_portal_shuts_at_the_fifth(self):
        """Stripe's portal is for an account that has paid, and a card can be added there. A customer whose renewal failed
        needs it, so it stays open longer than the payment page."""
        def visits():
            return self.client.post(reverse("growth:billing"), {"lang": "en"})["Location"].split("?")[-1]

        self.pays()
        opened, shut = visits(), "lang=en&error=refused"
        self.assertNotIn("error=", opened)
        for n in range(1, 6):
            for kind, obj in self.stripe.refuse(self.customer, step="portal"):
                self.event(kind, obj)
            self.assertEqual(visits(), shut if n == 5 else opened, n)
            self.assertEqual(self.stopped(), n >= 3)
        self.assertEqual([m.to for m in mail.outbox if "kart denemesi" in m.subject], [["team@example.com"]])
        cache.clear()                                       # a restart: Stripe still knows them
        self.assertEqual(visits(), shut)
        self.assertTrue(self.stopped())
        self.assertSays(self.client.get(account_path("account", "en", error="refused")), "err_refused")
        with in_a_while(limits.DAY + 5):
            self.assertEqual([visits() for _ in range(limits.PORTAL_VISITS_A_DAY + 1)], [opened] * limits.PORTAL_VISITS_A_DAY + ["lang=en&error=pages"])
        self.stripe.down = True
        with in_a_while(3 * limits.DAY), self.assertLogs("apps.growth.accounts", "ERROR"):
            self.assertEqual(visits(), "lang=en&error=payment")

    def test_the_team_hears_of_it_also_when_no_page_was_open(self):
        self.page.status = "expired"
        for _ in range(5):
            for kind, obj in self.stripe.refuse(self.customer):
                self.event(kind, obj)
        self.assertEqual(len(mail.outbox), 1)
        self.assertNotIn("kapatıldı", mail.outbox[0].subject + mail.outbox[0].body)

    def test_when_stripe_does_not_answer_the_event_is_tried_again(self):
        for _ in range(4):
            for kind, obj in self.stripe.refuse(self.customer):
                self.event(kind, obj)
        kind, obj = self.stripe.refuse(self.customer)[0]
        self.stripe.down = True
        with self.assertRaises(stripe.APIConnectionError):      # the live site answers 500, and Stripe sends the event again
            self.event(kind, obj, "again")
        self.stripe.down = False
        self.event(kind, obj, "again")
        self.assertEqual((self.page.status, len(mail.outbox)), ("expired", 1))

    def test_another_sites_customer_is_not_ours(self):
        other = Thing(id="cus_other", email="other@example.com", metadata={"site": "elsewhere.example"})
        self.stripe.customers[other.id] = other
        self.stripe.pages.append(Thing(id="cs_other", customer=other.id, status="open", created=int(time.time()), metadata={}))
        self.stripe.calls.clear()
        for _ in range(6):
            for kind, obj in self.stripe.refuse(other.id):
                self.event(kind, obj)
        for obj in ({"id": "ch_guest", "object": "charge", "customer": None}, {"id": "pi_guest", "object": "payment_intent", "last_payment_error": None}):
            self.assertEqual(self.event("charge.failed", obj).status_code, 200)
        self.assertEqual(self.stripe.calls, ["customers_retrieve"])         # asked once whose it is, and left alone
        self.assertEqual((self.stripe.pages[-1].status, len(mail.outbox)), ("open", 0))


class PaymentPage(Way):
    """What Stripe is asked for, and for whom."""

    def test_every_page_is_for_a_customer_of_the_account(self):
        for n, (kind, code) in enumerate(BUTTONS):
            user = self.member(f"{kind}-{code}@example.com")
            self.press(kind, code, HTTP_CF_CONNECTING_IP="203.0.113.9")
            asked = self.stripe.pages[-1]
            customer = self.stripe.customers[asked.customer]
            self.assertEqual((customer.email, customer.metadata), (user.email, {"site": SITE_KEY, "user_id": str(user.pk)}))
            self.assertEqual((asked.mode, asked.phone_number_collection, asked.metadata["site"]), ("subscription", {"enabled": True}, SITE_KEY))
            for name in ("customer_email", "customer_creation", "customer_update"):         # Stripe would take none of them beside a customer, or let the email go
                self.assertFalse(hasattr(asked, name), name)
            self.assertAlmostEqual(asked.expires_at, time.time() + 45 * 60, delta=30)
            self.assertEqual(asked.payment_method_options, {"card": {"request_three_d_secure": "any"}})
            self.assertEqual(asked.branding_settings["display_name"], "Sterr Marketing")
            self.assertRegex(asked.metadata["visitor"], r"^[0-9a-f]{24}$")
            self.assertEqual(asked.metadata["account"], str(user.pk))
            self.assertNotIn("203.0.113.9", str(asked.metadata))                            # a mark, not the address
            self.assertEqual(len(self.stripe.customers), n + 1)

    @override_settings(STRIPE_3DS="automatic")
    def test_3_d_secure_can_be_left_to_stripe(self):
        self.member()
        for kind in ("package", "website"):
            self.press(kind)
            self.assertEqual(self.stripe.pages[-1].payment_method_options, {"card": {"request_three_d_secure": "automatic"}})

    def test_an_account_keeps_its_customer(self):
        self.member()
        for kind in ("package", "website", "package"):
            self.press(kind)
        self.pays()
        cache.clear()
        with in_a_while(limits.HOUR + 5):
            self.press("website")
            self.press(platform="tiktok")
        self.assertEqual({page.customer for page in self.stripe.pages}, {"cus_test_1"})
        self.assertEqual(self.stripe.calls.count("customers_create"), 1)
        self.assertFalse(hasattr(self.stripe.pages[-1], "phone_number_collection"))         # told once

    def test_the_customer_of_a_payment_page_from_before_is_taken_over(self):
        """Stripe made a customer of its own for each payment without an account."""
        user = self.member()
        self.stripe.customers["cus_guest"] = Thing(id="cus_guest", email="Typed@Example.com", metadata={})
        AgencySubscription.objects.create(user=user, email=user.email, plan="pro", amount="279.99", status="active", started_at=timezone.now(), stripe_customer_id="cus_guest")
        self.press("website")
        self.assertEqual(self.stripe.pages[-1].customer, "cus_guest")
        kept = self.stripe.customers["cus_guest"]
        self.assertEqual((kept.email, kept.metadata), (user.email, {"site": SITE_KEY, "user_id": str(user.pk)}))

    def test_whose_customer_is_never_taken(self):
        user = self.member()
        for name, meta in (("other-account", {"site": SITE_KEY, "user_id": str(user.pk + 1)}), ("other-site", {"site": "elsewhere.example", "user_id": str(user.pk)}), ("nobody", {})):
            self.stripe.customers[name] = Thing(id=name, email=user.email, metadata=meta)
        self.press()
        self.assertNotIn(self.stripe.pages[-1].customer, ("other-account", "other-site", "nobody"))

    def test_a_customer_deleted_at_stripe_is_replaced_and_a_changed_email_put_right(self):
        user = self.member()
        self.press()
        first = self.stripe.customers[self.stripe.pages[-1].customer]
        first.email = "somebody@example.com"        # typed in Stripe's portal
        self.press()
        self.assertEqual((self.stripe.pages[-1].customer, first.email), (first.id, user.email))
        first.deleted, first.email = True, None
        self.press()
        second = self.stripe.pages[-1].customer
        self.assertNotEqual(second, first.id)
        self.assertEqual(AgencySubscription.objects.get().stripe_customer_id, second)

    def test_stripe_gets_ten_seconds_for_an_answer(self):
        """The site has a handful of threads. The library alone would hold one for minutes."""
        with mock.patch("requests.Session.request", side_effect=requests.Timeout) as asked, mock.patch("time.sleep"):
            with self.assertRaises(stripe.APIConnectionError):
                billing._connection("sk_test_slow").v1.customers.retrieve("cus_1")
        self.assertEqual([call.kwargs["timeout"] for call in asked.call_args_list], [billing.ANSWER_WITHIN] * 2)
        self.assertIs(billing._connection("sk_test_slow"), billing._connection("sk_test_slow"))

    def test_two_presses_in_the_same_second_make_one_customer(self):
        """Stripe answers the second request with the first one's customer: both name the same key."""
        user = self.member()
        with mock.patch.object(self.stripe, "customers_list", return_value=Found([])):
            self.assertEqual({billing.customer_for(user) for _ in range(2)}, {("cus_test_1", True)})
        self.assertEqual(len(self.stripe.customers), 1)
