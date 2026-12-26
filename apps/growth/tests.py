"""The purchase: a button, Stripe, then the account. Stripe is replaced by small fakes."""
import re
from datetime import timedelta
from types import SimpleNamespace
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import formats, timezone, translation
from django.utils.html import escape

from apps.core.testing import Browser, pressed, stamp_from
from apps.pages import site, webplans
from apps.pages.models import Lead

from . import billing, last_day, linksterr, notifications, views
from .constants import TERMS_VERSION
from .models import AgencySubscription
from .ui import ui

User = get_user_model()
ORDER = {"lang": "en", "plan": "rising"}
SESSION_ID, STRIPE_SUB = "cs_test_1", "sub_test_1"


def paid_session(sub, email="buyer@example.com", session_id=SESSION_ID, typed="@Your.Brand "):
    """A paid Checkout session as Stripe sends it; `typed` is what the buyer wrote in the username field (its key
    names the platform: "instagram" or "tiktok")."""
    return {"id": session_id, "status": "complete", "mode": "subscription", "payment_status": "paid",
            "subscription": STRIPE_SUB, "client_reference_id": str(sub.pk),
            "customer_details": {"email": email, "phone": "+44 7700 900123"},
            "custom_fields": [{"key": billing.HANDLE_FIELDS[sub.platform], "type": "text", "text": {"value": typed}}],
            "metadata": {"subscription_id": str(sub.pk), "platform": sub.platform, "handle": sub.handle, "plan": sub.plan}}


def stripe_sub(**over):
    return {"id": STRIPE_SUB, "status": "active", "customer": "cus_test_1", "current_period_end": 1900000000,
            "cancel_at_period_end": False, **over}


def fields(html):
    """The things a visitor would have to fill in: inputs that are not hidden, and text areas. The bot check's
    trap (name="fax") is off-screen and hidden from screen readers: no person ever meets it."""
    return [tag for tag in re.findall(r"<(?:input|textarea|select)\b[^>]*>", html)
            if 'type="hidden"' not in tag and 'name="fax"' not in tag]


class Paying(TestCase):
    """Payments on, with Stripe faked."""
    client_class = Browser

    def setUp(self):
        cache.clear()
        self.created = []

        def create_checkout(sub, success_url, cancel_url, customer="", note="", handle_label=""):
            self.created.append(SimpleNamespace(sub=sub, success_url=success_url, cancel_url=cancel_url, customer=customer,
                                                note=note, handle_label=handle_label, known_handle=sub.handle))
            return SimpleNamespace(id=SESSION_ID, url="https://checkout.stripe.test/pay")

        for name, value in (("enabled", lambda: True), ("create_checkout", create_checkout),
                            ("retrieve_subscription", lambda sid: stripe_sub())):
            patcher = mock.patch.object(billing, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)

    def order(self, client=None, **over):
        return (client or self.client).post(reverse("growth:order"), {**ORDER, **pressed(), **over})

    def pay(self, sub, email="buyer@example.com", client=None, typed="@Your.Brand "):
        """The buyer returns from Stripe to the success page."""
        with mock.patch.object(billing, "retrieve_checkout", lambda sid: paid_session(sub, email, typed=typed)):
            return (client or self.client).get(reverse("growth:success"), {"lang": "en", "sub": sub.pk, "session_id": SESSION_ID})

    def bought(self, platform="instagram", **paying):
        self.order(platform=platform)
        sub = AgencySubscription.objects.get()
        self.pay(sub, **paying)
        sub.refresh_from_db()
        return sub

    # --- the button ----------------------------------------------------------------------------

    def test_a_button_goes_straight_to_stripe_with_nothing_filled_in(self):
        response = self.order()
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response["Location"], "https://checkout.stripe.test/pay")
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.handle, sub.plan, sub.status, sub.user, sub.location), ("", "rising", "pending", None, "Worldwide"))
        self.assertTrue(sub.terms_accepted_at)                # pressing the button accepts the terms
        self.assertEqual(sub.terms_version, TERMS_VERSION)
        self.assertEqual(User.objects.count(), 0)
        self.assertEqual(len(mail.outbox), 0)                 # nothing is sent before a payment
        asked = self.created[-1]
        self.assertLessEqual(len(asked.handle_label), 100)    # Stripe's limit for a field label
        self.assertIn("Instagram", asked.handle_label)
        self.assertIn(site.PATHS["terms"]["en"], asked.note)  # the terms are linked above Stripe's pay button
        self.assertLessEqual(len(asked.note), 1200)

    def test_the_chooser_has_nothing_to_fill_in(self):
        for path, code in ((site.START["en"], "en"), (site.START["tr"], "tr")):
            html = self.client.get(path).content.decode()
            self.assertEqual(fields(html), [], path)
            for key in ("starter", "rising", "pro"):
                self.assertIn(f'name="plan" value="{key}"', html)
            self.assertIn(escape(ui(code)["country_notice"]), html)
            self.assertIn(site.PATHS["terms"][code], html)

    def test_a_buyer_who_left_stripe_is_told_nothing_was_charged(self):
        self.assertContains(self.client.get(site.START["en"] + "?canceled=1"), escape(ui("en")["canceled"]))
        self.assertContains(self.client.get(site.START["en"] + "?error=payment"), escape(ui("en")["err_payment"]))

    def test_pressing_the_same_button_again_reuses_the_unpaid_package(self):
        self.order()
        self.order()
        self.assertEqual(AgencySubscription.objects.count(), 1)
        self.assertIn("canceled=1", self.created[-1].cancel_url)
        self.order(plan="pro")                                # another size is another package
        self.assertEqual(sorted(AgencySubscription.objects.values_list("plan", flat=True)), ["pro", "rising"])

    def test_an_unknown_package_or_language_opens_nothing(self):
        self.assertEqual(self.order(plan="nope").status_code, 302)
        self.assertEqual(self.order(lang="xx").status_code, 404)
        self.assertEqual(AgencySubscription.objects.count(), 0)
        self.assertEqual(self.created, [])

    # --- TikTok --------------------------------------------------------------------------------

    def test_a_tiktok_button_opens_a_tiktok_package(self):
        response = self.order(platform="tiktok")
        self.assertEqual(response.status_code, 303)
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.platform, sub.plan), ("tiktok", "rising"))
        asked = self.created[-1]
        self.assertIn("TikTok", asked.handle_label)
        self.assertNotIn("Instagram", asked.handle_label + asked.note)
        self.assertEqual(asked.cancel_url, settings.SITE_URL + views.start_path("en", "tiktok", canceled=1))
        self.assertIn("for=tiktok", asked.cancel_url)         # back from Stripe, the switch is still on TikTok
        self.order()                                          # the same size for Instagram is another package
        self.assertEqual(sorted(AgencySubscription.objects.values_list("platform", flat=True)), ["instagram", "tiktok"])

    def test_an_unknown_platform_is_instagram(self):
        self.order(platform="myspace")
        self.assertEqual(AgencySubscription.objects.get().platform, "instagram")

    def test_a_tiktok_payment_reads_the_tiktok_username(self):
        sub = self.bought(platform="tiktok", typed="https://www.tiktok.com/@Some.Creator?lang=en")
        self.assertEqual((sub.platform, sub.handle, sub.status), ("tiktok", "some.creator", "active"))
        welcome = [m for m in mail.outbox if m.to == ["buyer@example.com"]]
        self.assertIn("on TikTok", welcome[0].subject)
        self.assertNotIn("Instagram", welcome[0].subject + welcome[0].body)
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertIn("TikTok", page)
        self.assertIn("@some.creator", page)
        self.assertIn(escape(ui("en", "tiktok")["public_warning"]), page)

    def test_the_purchase_event_names_the_platform(self):
        self.order(platform="tiktok")
        sub = AgencySubscription.objects.get()
        self.assertContains(self.pay(sub), "tiktok_rising")

    def test_a_tiktok_press_asked_again_comes_back_to_tiktok(self):
        response = self.client.post(reverse("growth:order"), {**ORDER, "platform": "tiktok", "touch": "1"})   # no stamp
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response["Location"], views.start_path("en", "tiktok", error="again"))
        html = self.client.get(response["Location"]).content.decode()
        self.assertIn(escape(ui("en")["err_again"]), html)
        self.assertIn('data-pick-to="tiktok" aria-current="true"', html)
        self.assertIn('name="platform" value="tiktok"', html)
        self.assertNotIn('name="platform" value="instagram"', html)

    def test_an_instagram_and_a_tiktok_count_are_never_added_up(self):
        insta = self.bought()
        AgencySubscription.objects.filter(pk=insta.pk).update(current_followers=2310, stats_at=timezone.now())
        self.assertContains(self.client.get(reverse("growth:account")), escape(ui("en")["acc_sum_now"]))
        # the same customer's TikTok package, running (the fake Stripe here has one subscription id for every order)
        AgencySubscription.objects.create(user=insta.user, platform="tiktok", handle="sunny.bakes", plan="starter",
                                          amount="79.99", lang="en", status="active", started_at=timezone.now(),
                                          email=insta.email, location="Worldwide", current_followers=655, stats_at=timezone.now())
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertNotIn(escape(ui("en")["acc_sum_now"]), page)       # one number for two accounts would be wrong
        self.assertIn('class="sum sum--2"', page)                     # each package shows its own count, with its numbers

    def test_the_start_page_switches_between_instagram_and_tiktok(self):
        for code in site.LANGS:
            html = self.client.get(site.START[code]).content.decode()
            self.assertEqual(fields(html), [], code)          # the switch is links, not fields
            self.assertIn(f'href="{views.start_path(code, "tiktok")}" data-pick-to="tiktok"', html)
            self.assertIn('data-pick-to="instagram" aria-current="true"', html)
            self.assertIn('name="platform" value="instagram"', html)

    # --- the payment ---------------------------------------------------------------------------

    def test_payment_makes_the_account_reads_the_username_and_signs_the_buyer_in(self):
        self.order()
        sub = AgencySubscription.objects.get()
        response = self.pay(sub)
        self.assertEqual(response.status_code, 200)
        sub.refresh_from_db()
        user = User.objects.get()
        self.assertEqual((user.email, user.has_usable_password()), ("buyer@example.com", False))
        self.assertEqual((sub.status, sub.user, sub.email, sub.phone), ("active", user, "buyer@example.com", "+447700900123"))
        self.assertEqual(sub.handle, "your.brand")            # typed at Stripe as "@Your.Brand "
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)
        self.assertEqual(fields(response.content.decode()), [])
        # the team note and the buyer's welcome, which carries the link to choose a password
        welcome = [m for m in mail.outbox if m.to == ["buyer@example.com"]]
        self.assertEqual(len(welcome), 1)
        self.assertIn("/account/password/", welcome[0].body)
        self.assertIn("@your.brand", welcome[0].subject)
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 200)

    def test_a_pasted_profile_link_becomes_the_username(self):
        sub = self.bought(typed="https://www.instagram.com/Some.Brand/?igsh=abc")
        self.assertEqual(sub.handle, "some.brand")

    def test_a_sentence_is_never_mended_into_a_username(self):
        sub = self.bought(typed="my brand page")
        self.assertEqual(sub.handle, "")                     # asked in the dashboard, not guessed as "mybrandpage"

    def test_another_browser_cannot_open_the_order_or_the_account(self):
        self.order()
        sub = AgencySubscription.objects.get()
        stranger = self.client_class()
        response = self.pay(sub, client=stranger)
        self.assertNotIn("_auth_user_id", stranger.session)
        self.assertContains(response, escape(ui("en")["unknown_title"]))
        self.assertEqual(AgencySubscription.objects.get().status, "pending")

    def test_paying_with_the_email_of_an_existing_account_does_not_open_it(self):
        owner = User.objects.create_user(username="owner@example.com", email="owner@example.com", password="a-long-password-1")
        sub = self.bought(email="owner@example.com")
        self.assertEqual((sub.status, sub.user), ("active", owner))   # the package is theirs to find after signing in
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_webhook_first_then_the_success_page(self):
        self.order()
        sub = AgencySubscription.objects.get()
        views._on_checkout(paid_session(sub))
        sub.refresh_from_db()
        self.assertEqual((sub.status, sub.user.email, sub.handle), ("active", "buyer@example.com", "your.brand"))
        self.pay(sub)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(int(self.client.session["_auth_user_id"]), sub.user.pk)
        self.assertEqual(len([m for m in mail.outbox if m.to == ["buyer@example.com"]]), 1)   # one welcome, not two

    def test_an_account_that_has_been_signed_in_to_is_not_opened_again(self):
        sub = self.bought()
        fresh = self.client_class()
        session = fresh.session
        session[views.ORDERS_KEY] = [sub.pk]
        session.save()
        self.pay(sub, client=fresh)
        self.assertNotIn("_auth_user_id", fresh.session)

    def test_events_of_other_sites_on_the_same_stripe_account_are_ignored(self):
        self.order()
        sub = AgencySubscription.objects.get()
        foreign = paid_session(sub, session_id="cs_other_site")
        foreign["metadata"] = {"subscription_id": str(sub.pk), "platform": "tiktok", "handle": "someone", "plan": "pro"}
        views._on_checkout(foreign)
        self.assertEqual(AgencySubscription.objects.get().status, "pending")
        self.assertIsNone(views.sync(stripe_sub(id="sub_of_another_site")))

    # --- a username Stripe's field did not give us ---------------------------------------------

    def test_an_unreadable_username_is_asked_for_once_in_the_dashboard(self):
        self.order()
        sub = AgencySubscription.objects.get()
        response = self.pay(sub, typed="my page is called sunny days ☀")
        sub.refresh_from_db()
        self.assertEqual((sub.status, sub.handle), ("active", ""))    # paid, but there is no account to promote yet
        self.assertIn("sunny days", sub.note)                         # what was typed is kept for the team
        ask = reverse("growth:handle", args=[sub.pk])
        self.assertContains(response, f'action="{ask}"')              # the success page asks right away
        self.assertEqual(len(fields(response.content.decode())), 1)
        welcome = [m for m in mail.outbox if m.to == ["buyer@example.com"]]
        self.assertEqual(welcome[0].subject, notifications.NO_HANDLE_SUBJECT.replace("{platform}", "Instagram"))
        team = [m for m in mail.outbox if m.to != ["buyer@example.com"]]
        self.assertIn("KULLANICI ADI EKSİK", "".join(m.body for m in team))
        # every note to the team says which of our sites it came from; the buyer's mails do not carry the tag
        self.assertTrue(team and all(m.subject.startswith("[sterrmarketing.com] ") for m in team))
        self.assertTrue(all("Site: sterrmarketing.com" in m.body for m in team))
        self.assertFalse(any("[sterrmarketing.com]" in m.subject for m in welcome))
        # the delivery network is not told about a package it could not promote
        with override_settings(LINKSTERR_AGENCY_TOKEN="tok"):
            listed = self.client.get(reverse("growth:api_subscriptions"), HTTP_AUTHORIZATION="Bearer tok").json()["subscriptions"]
        self.assertEqual(listed, [])
        self.assertContains(self.client.get(reverse("growth:account")), f'action="{ask}"')
        # something that is not a username comes back with the error, and changes nothing
        bad = self.client.post(ask, {"lang": "en", "handle": "two words"})
        self.assertEqual(bad.status_code, 400)
        self.assertContains(bad, "data-form-errors", status_code=400)
        with mock.patch.object(linksterr, "ping_soon") as ping:
            saved = self.client.post(ask, {"lang": "en", "handle": "@Sunny.Days"})
        self.assertEqual(saved.status_code, 302)
        self.assertIn("handle=1", saved["Location"])
        sub.refresh_from_db()
        self.assertEqual(sub.handle, "sunny.days")
        ping.assert_called_once()                                     # the campaign can open now
        self.assertIn("kullanıcı adı eklendi", mail.outbox[-1].subject)
        self.assertTrue(mail.outbox[-1].subject.startswith("[sterrmarketing.com] "))
        with override_settings(LINKSTERR_AGENCY_TOKEN="tok"):
            listed = self.client.get(reverse("growth:api_subscriptions"), HTTP_AUTHORIZATION="Bearer tok").json()["subscriptions"]
        self.assertEqual([s["handle"] for s in listed], ["sunny.days"])
        # it is given once: the field is gone, and a second post moves nothing
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertNotIn(f'action="{ask}"', page)
        self.client.post(ask, {"lang": "en", "handle": "another.account"})
        sub.refresh_from_db()
        self.assertEqual(sub.handle, "sunny.days")

    def test_nobody_else_can_name_the_account_of_a_package(self):
        sub = self.bought(typed="???")
        other = self.client_class()
        User.objects.create_user(username="x@example.com", email="x@example.com", password="a-long-password-1")
        other.login(username="x@example.com", password="a-long-password-1")
        other.post(reverse("growth:handle", args=[sub.pk]), {"lang": "en", "handle": "mine.instead"})
        self.assertEqual(self.client_class().post(reverse("growth:handle", args=[sub.pk]), {"handle": "mine"}).status_code, 302)
        sub.refresh_from_db()
        self.assertEqual(sub.handle, "")

    # --- the dashboard -------------------------------------------------------------------------

    def test_a_customer_adds_a_package_and_a_website_plan_from_the_dashboard(self):
        first = self.bought()
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertIn('id="add"', page)
        self.assertIn(f'action="{reverse("growth:order")}"', page)
        self.assertEqual(fields(page), [])                            # buttons only
        # another package: it belongs to the account, and Stripe's field starts with the known username
        self.assertEqual(self.order(plan="pro").status_code, 303)
        second = AgencySubscription.objects.get(plan="pro")
        self.assertEqual((second.user, second.email, second.status), (first.user, "buyer@example.com", "pending"))
        self.assertEqual((self.created[-1].known_handle, self.created[-1].customer), ("your.brand", "cus_test_1"))
        # a website plan: the payment page opens for the same Stripe customer and returns to the dashboard
        asked = {}

        def create_session(key, **kwargs):
            asked.update(kwargs, key=key)
            return "https://checkout.stripe.test/web"

        with mock.patch.object(webplans, "pays_online", lambda code: True), mock.patch.object(webplans, "create_session", create_session):
            page = self.client.get(reverse("growth:account")).content.decode()
            self.assertIn(f'action="{reverse("pages:plan_checkout")}"', page)
            response = self.client.post(reverse("pages:plan_checkout"), {"lang": "en", "plan": "spark", "back": f"{reverse('growth:account')}?lang=en", **pressed()})
        self.assertEqual((response.status_code, response["Location"]), (303, "https://checkout.stripe.test/web"))
        self.assertEqual((asked["key"], asked["customer"], asked["email"]), ("spark", "cus_test_1", "buyer@example.com"))
        self.assertEqual(asked["back"], f"{reverse('growth:account')}?lang=en")
        # once paid (with the account's email) the plan is listed in the dashboard
        Lead.objects.create(name="Buyer", email="Buyer@example.com", plan="spark", paid=True, amount="$749 / ay", lang="en")
        self.assertContains(self.client.get(reverse("growth:account")), escape(ui("en")["acc_web_title"]))

    def test_the_owner_cancels_from_the_dashboard(self):
        sub = self.bought()
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertIn(reverse("growth:cancel", args=[sub.pk]), page)
        self.assertEqual(self.client.get(reverse("growth:cancel", args=[sub.pk])).status_code, 200)
        with mock.patch.object(billing, "set_cancel", lambda sid, cancel: stripe_sub(cancel_at_period_end=cancel)) as _:
            self.client.post(reverse("growth:cancel", args=[sub.pk]))
            sub.refresh_from_db()
            self.assertTrue(sub.cancel_at_period_end)
            self.assertEqual(sub.status, "active")        # the paid month runs to its end
            self.client.post(reverse("growth:resume", args=[sub.pk]))
            sub.refresh_from_db()
            self.assertFalse(sub.cancel_at_period_end)

    def test_someone_else_cannot_cancel_it(self):
        self.order()
        sub = AgencySubscription.objects.get()
        views._on_checkout(paid_session(sub))
        other = self.client_class()
        User.objects.create_user(username="x@example.com", email="x@example.com", password="a-long-password-1")
        other.login(username="x@example.com", password="a-long-password-1")
        with mock.patch.object(billing, "set_cancel", side_effect=AssertionError("must not be called")):
            other.post(reverse("growth:cancel", args=[sub.pk]))
        self.assertFalse(AgencySubscription.objects.get().cancel_at_period_end)

    def test_the_new_owner_chooses_a_password(self):
        self.bought()
        self.assertEqual(self.client.get(reverse("growth:set_password")).status_code, 200)
        response = self.client.post(reverse("growth:set_password"), {"password": "a-long-password-1"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.get().check_password("a-long-password-1"))
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 200)   # still signed in


class WithoutPayments(TestCase):
    """Payments off: every buy button is a link to the contact page."""
    client_class = Browser

    def setUp(self):
        cache.clear()

    def test_the_buttons_lead_to_the_contact_page(self):
        for code in site.LANGS:
            html = self.client.get(site.START[code]).content.decode()
            self.assertNotIn(f'action="{reverse("growth:order")}"', html)
            self.assertIn(f'href="{site.PATHS["contact"][code]}"', html)
            self.assertIn(escape(ui(code)["talk_note"]), html)
        response = self.client.post(reverse("growth:order"), {**ORDER, **pressed()})
        self.assertEqual((response.status_code, response["Location"]), (302, site.PATHS["contact"]["en"]))
        self.assertEqual(AgencySubscription.objects.count(), 0)


class Doors(TestCase):
    client_class = Browser

    def test_there_is_no_standalone_sign_up(self):
        self.assertEqual(self.client.get("/account/signup/").status_code, 404)

    def test_the_account_needs_a_sign_in(self):
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 302)
        self.assertEqual(self.client.get(reverse("growth:login")).status_code, 200)

    def test_the_delivery_api_is_closed_without_its_token(self):
        for name in ("growth:api_subscriptions", "growth:api_stats"):
            for call in (self.client.get, self.client.post):
                self.assertIn(call(reverse(name)).status_code, (401, 403, 405, 503))
                self.assertIn(call(reverse(name), HTTP_AUTHORIZATION="Bearer wrong").status_code, (401, 403, 405, 503))

    def test_an_unsigned_webhook_is_refused(self):
        response = self.client.post(reverse("growth:webhook"), data=b"{}", content_type="application/json")
        self.assertGreaterEqual(response.status_code, 400)


class BotCheck(TestCase):
    """The package buttons and the sign-in against scripts (apps/core/guard.py), with Stripe faked as above."""
    client_class = Browser
    setUp = Paying.setUp

    def test_a_bot_never_reaches_stripe(self):
        robots = [
            ({"fax": "+1 555 0100"}, {}),                                    # filled the trap
            ({}, {"HTTP_USER_AGENT": ""}),                                   # no browser
            ({}, {"HTTP_USER_AGENT": "python-requests/2.32"}),               # a program
            ({"stamp": "made-up"}, {}),                                      # a forged stamp
        ]
        for data, headers in robots:
            response = self.client.post(reverse("growth:order"), {**ORDER, **pressed(), **data}, **headers)
            self.assertEqual((response.status_code, response["Location"]), (302, site.START["en"]), data or headers)
        self.assertEqual((AgencySubscription.objects.count(), self.created), (0, []))

    def test_a_press_too_soon_or_from_a_page_left_open_is_asked_again(self):
        # "Too soon" is a page made a minute from now: a slow computer cannot turn it into a normal press.
        for data in ({"stamp": stamp_from(-60)}, {"stamp": ""}, {"stamp": stamp_from(4 * 24 * 3600)}):
            response = self.order(**data)
            self.assertEqual(response["Location"], site.START["en"] + "?error=again")
        self.assertEqual((AgencySubscription.objects.count(), self.created), (0, []))
        self.assertContains(self.client.get(site.START["en"] + "?error=again"), escape(ui("en")["err_again"]))
        self.assertEqual(self.order()["Location"], "https://checkout.stripe.test/pay")   # the next real press goes through

    def test_the_limit_holds_whatever_address_a_bot_claims(self):
        for n in range(views.RATE_LIMIT):
            # Cloudflare says who is asking; the visitor's own X-Forwarded-For changes nothing
            self.assertEqual(self.order(HTTP_CF_CONNECTING_IP="203.0.113.7", HTTP_X_FORWARDED_FOR=f"10.0.0.{n}").status_code, 303)
        blocked = self.order(HTTP_CF_CONNECTING_IP="203.0.113.7", HTTP_X_FORWARDED_FOR="10.9.9.9")
        self.assertEqual(blocked["Location"], site.START["en"] + "?error=rate")
        self.assertEqual(self.order(HTTP_CF_CONNECTING_IP="198.51.100.4").status_code, 303)  # someone else still buys

    def order(self, client=None, **over):
        headers = {k: over.pop(k) for k in list(over) if k.startswith("HTTP_")}
        return (client or self.client).post(reverse("growth:order"), {**ORDER, **pressed(), **over}, **headers)

    def test_without_the_page_s_script_the_limit_is_lower(self):
        for _ in range(views.NO_SCRIPT_LIMIT):
            self.assertEqual(self.order(touch="").status_code, 303)
        self.assertEqual(self.order(touch="")["Location"], site.START["en"] + "?error=rate")

    def test_a_flood_pauses_the_buttons(self):
        AgencySubscription.objects.bulk_create(AgencySubscription(platform="instagram", plan="starter", amount="79.99")
                                               for _ in range(views.FLOOD))
        self.assertEqual(self.order()["Location"], site.START["en"] + "?error=rate")
        self.assertEqual(self.created, [])

    def test_sign_in_attempts_on_one_email_are_limited_from_any_address(self):
        User.objects.create_user("owner@example.com", "owner@example.com", "the-right-password-1")
        from . import accounts
        for n in range(accounts.EMAIL_TRIES):
            response = self.client.post(reverse("growth:login"), {"email": "owner@example.com", "password": "wrong-password",
                                                                   **pressed()}, HTTP_CF_CONNECTING_IP=f"198.51.100.{n}")
            self.assertContains(response, escape(ui("en")["login_error"]), status_code=400)
        response = self.client.post(reverse("growth:login"), {"email": "owner@example.com", "password": "the-right-password-1",
                                                               **pressed()}, HTTP_CF_CONNECTING_IP="192.0.2.50")
        self.assertContains(response, escape(ui("en")["err_rate"]), status_code=400)

    def test_a_sign_in_without_the_page_s_stamp_is_asked_again(self):
        User.objects.create_user("owner@example.com", "owner@example.com", "the-right-password-1")
        response = self.client.post(reverse("growth:login"), {"email": "owner@example.com", "password": "the-right-password-1"})
        self.assertContains(response, escape(ui("en")["err_again"]), status_code=400)
        response = self.client.post(reverse("growth:login"), {"email": "owner@example.com", "password": "the-right-password-1", **pressed()})
        self.assertEqual(response.status_code, 302)

    def test_reset_emails_to_one_account_are_limited_and_bots_get_none(self):
        User.objects.create_user("owner@example.com", "owner@example.com", "the-right-password-1")
        trapped = self.client.post(reverse("growth:reset"), {"email": "owner@example.com", "fax": "1", **pressed()})
        self.assertContains(trapped, escape(ui("en")["reset_sent"]))           # the same answer, and no email
        self.assertEqual(len(mail.outbox), 0)
        from . import accounts
        for n in range(accounts.RESET_EMAILS + 2):
            self.client.post(reverse("growth:reset"), {"email": "owner@example.com", **pressed()}, HTTP_CF_CONNECTING_IP=f"198.51.100.{n}")
        self.assertEqual(len(mail.outbox), accounts.RESET_EMAILS)


@override_settings(LINKSTERR_AGENCY_TOKEN="agency-test-token")
class LastDay(TestCase):
    """The email on the last day before a renewal: "renews tomorrow; to cancel, sign in here" (last_day.py)."""

    def setUp(self):
        cache.clear()
        self.sub = AgencySubscription.objects.create(
            email="me@example.com", handle="brand", location="Worldwide", plan="starter", platform="instagram", amount="79.99",
            status="active", started_at=timezone.now() - timedelta(days=29), stripe_subscription_id="sub_1")

    def renews_in(self, **delta):
        end = timezone.now() + timedelta(**delta)
        AgencySubscription.objects.filter(pk=self.sub.pk).update(current_period_end=end)
        self.sub.refresh_from_db()
        return end

    def test_once_per_period_with_the_way_to_cancel(self):
        noon = timezone.now().replace(hour=12, minute=0, second=0, microsecond=0)
        with mock.patch("django.utils.timezone.now", return_value=noon):
            end = self.renews_in(hours=23, minutes=50)
            self.assertEqual((last_day.run(), last_day.run()), (1, 0))
        self.assertEqual([m.to for m in mail.outbox], [["me@example.com"]])
        sent = mail.outbox[0]
        self.assertTrue(sent.subject.startswith("Your Starter Creator package renews tomorrow ("), sent.subject)
        with translation.override("en"):
            day = formats.date_format(end, "F j, Y")
        for words in ("$79.99", "@brand on Instagram", "If you'd like to cancel, sign in to your account here", "/account/", day,
                      "Sterr Marketing"):
            self.assertIn(words, sent.body)
        self.assertNotIn("{", sent.subject + sent.body)
        with mock.patch("django.utils.timezone.now", return_value=noon + timedelta(days=30)):   # the next month gets its own
            AgencySubscription.objects.filter(pk=self.sub.pk).update(current_period_end=end + timedelta(days=30))
            self.assertEqual(last_day.run(), 1)

    def test_says_today_when_it_goes_out_late(self):
        morning = timezone.now().replace(hour=6, minute=0, second=0, microsecond=0)
        with mock.patch("django.utils.timezone.now", return_value=morning):
            self.renews_in(hours=5)
            last_day.run()
        self.assertIn("renews today (", mail.outbox[0].subject)

    def test_only_for_packages_that_renew(self):
        for hours in (30, -1):                                    # not the last day yet; over
            self.renews_in(hours=hours)
            self.assertEqual(last_day.run(), 0)
        self.renews_in(hours=20)
        for change in ({"cancel_at_period_end": True}, {"status": "past_due"}, {"status": "canceled"}, {"stripe_subscription_id": ""}):
            keep = {k: getattr(self.sub, k) for k in change}
            AgencySubscription.objects.filter(pk=self.sub.pk).update(**change)
            self.assertEqual(last_day.run(), 0, change)
            AgencySubscription.objects.filter(pk=self.sub.pk).update(**keep)
        self.assertFalse(mail.outbox)

    def test_a_failed_email_is_tried_again(self):
        self.renews_in(hours=20)
        with mock.patch("apps.growth.notifications.EmailMessage.send", side_effect=OSError("mail server down")):
            self.assertEqual(last_day.run(), 0)
        self.sub.refresh_from_db()
        self.assertIsNone(self.sub.last_day_for)
        self.assertEqual(last_day.run(), 1)

    def test_the_networks_visit_starts_the_check(self):
        url = reverse("growth:api_subscriptions")
        with mock.patch("apps.growth.last_day.cache.add", side_effect=[True, False]), mock.patch("apps.growth.last_day.threading.Thread") as thread:
            self.client.get(url, HTTP_AUTHORIZATION="Bearer nobody")
            thread.assert_not_called()
            for _ in range(2):                                    # the second visit within 10 minutes starts nothing
                self.assertEqual(self.client.get(url, HTTP_AUTHORIZATION="Bearer agency-test-token").status_code, 200)
        thread.assert_called_once_with(target=last_day._background, daemon=True)

    def test_the_welcome_says_that_we_ask_and_each_one_decides(self):
        self.assertIn("ask them to {joins}. Each of them decides", notifications.PAID_BODY)
