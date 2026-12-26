"""The purchase: a button, Stripe, then the account. Stripe is replaced by small fakes."""
import os
import re
import runpy
import sys
import tempfile
from datetime import timedelta
from io import StringIO
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

import stripe
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.db import IntegrityError
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import formats, timezone, translation
from django.utils.html import escape

from apps.core.testing import Browser, pressed, stamp_from
from apps.pages import site, webplans
from apps.pages.models import Lead

from . import accounts, billing, evidence, last_day, linksterr, notifications, views
from .constants import TERMS_VERSION
from .models import AgencySubscription, Customer, Dispute, StripeEvent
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


class Shop(TestCase):
    """Payments on, with Stripe faked."""
    client_class = Browser

    def setUp(self):
        cache.clear()
        self.created = []

        def create_checkout(sub, success_url, cancel_url, customer="", note="", handle_label=""):
            self.created.append(SimpleNamespace(sub=sub, success_url=success_url, cancel_url=cancel_url, customer=customer,
                                                note=note, handle_label=handle_label, known_handle=sub.handle))
            return SimpleNamespace(id=SESSION_ID, url="https://checkout.stripe.test/pay")

        for name, value in (("enabled", lambda: True), ("connected", lambda: True), ("create_checkout", create_checkout),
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


class Paying(Shop):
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

    def test_somebody_elses_payment_does_not_open_an_account_that_holds_more(self):
        """The first buyer never came back from Stripe, so nobody has signed in yet; then a stranger pays with that address."""
        self.order()
        first = AgencySubscription.objects.get()
        views._on_checkout(paid_session(first, "victim@example.com", typed="victimbrand"))
        stranger = self.client_class()
        self.order(client=stranger, plan="starter")
        second = AgencySubscription.objects.get(plan="starter")
        with mock.patch.object(billing, "retrieve_subscription", lambda sid: stripe_sub(id="sub_test_2")):
            with mock.patch.object(billing, "retrieve_checkout", lambda sid: {**paid_session(second, "victim@example.com", typed="stranger"), "subscription": "sub_test_2"}):
                page = stranger.get(reverse("growth:success"), {"lang": "en", "sub": second.pk, "session_id": SESSION_ID})
        second.refresh_from_db()
        self.assertEqual((second.status, second.user), ("active", AgencySubscription.objects.get(pk=first.pk).user))
        self.assertNotIn("_auth_user_id", stranger.session)
        self.assertContains(page, ui("en")["success_sign_in"])
        self.assertEqual(stranger.get(reverse("growth:account")).status_code, 302)

    def test_nor_the_account_of_a_website_plan(self):
        webplans.on_paid({"id": "cs_web", "payment_status": "paid", "subscription": "sub_web", "customer": "cus_web", "metadata": {"plan": "dominance"},
                          "customer_details": {"email": "Owner@Example.com", "name": "Owner"}})
        self.bought(email="owner@example.com")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_an_address_with_look_alike_letters_is_another_address(self):
        """Postgres takes the dotless i and the long s for i and s when it compares without case."""
        Lead.objects.create(name="Dentist", email="info@citydental.example", plan="dominance", paid=True, stripe_customer_id="cus_web", lang="en")
        for address, theirs in (("info@citydental.example", "cus_web"), ("info@c\u0131tydental.example", ""), ("info@city\u017fdental.example", "")):
            self.assertEqual(accounts.stripe_customer(User.objects.create_user(address, address)), theirs, address)
        self.assertNotIn("__iexact", (settings.BASE_DIR / "apps/growth/accounts.py").read_text(encoding="utf-8"))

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
        Customer.objects.create(user=User.objects.create_user(username="x@example.com", email="x@example.com", password="a-long-password-1"))
        self.assertTrue(other.login(username="x@example.com", password="a-long-password-1"))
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
        webplans.on_paid({"id": "cs_web", "payment_status": "paid", "subscription": "sub_web", "customer": "cus_test_1", "metadata": {"plan": "spark"},
                          "customer_details": {"email": "Buyer@Example.com ", "name": "Buyer"}})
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
        Customer.objects.create(user=User.objects.create_user(username="x@example.com", email="x@example.com", password="a-long-password-1"))
        self.assertTrue(other.login(username="x@example.com", password="a-long-password-1"))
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

    def test_the_link_in_the_welcome_email_works_after_the_success_page_signed_the_buyer_in(self):
        self.bought()
        welcome = next(m for m in mail.outbox if m.to == ["buyer@example.com"])
        path = re.search(r"https://[^/\s]+(/account/password/\S+)", welcome.body)[1]
        phone = self.client_class()                                  # the email is read on another device
        self.assertContains(phone.get(path), 'name="password"')
        self.assertEqual(phone.post(path, {"password": "a-long-password-1"}).status_code, 302)
        self.assertTrue(User.objects.get().check_password("a-long-password-1"))
        again = self.client_class()
        self.assertNotContains(again.get(path), 'name="password"')   # once a password is chosen it is over
        self.assertEqual(again.post(path, {"password": "another-password-2"}).status_code, 200)
        self.assertTrue(User.objects.get().check_password("a-long-password-1"))


class Disputes(Shop):
    """A buyer's bank takes a payment back."""

    def dispute(self, subscription, customer="cus_test_1", **over):
        event = {"id": f"evt_{len(mail.outbox)}_{over.get('status', 'new')}", "type": "charge.dispute.closed" if over else "charge.dispute.created",
                 "data": {"object": {"id": "dp_1", "amount": 74900, "reason": "product_not_received", "status": "needs_response",
                                     "evidence_details": {"due_by": 1798900000}, **over}}}
        with mock.patch.object(billing, "parse_event", lambda body, signature: event), mock.patch.object(billing, "stage_evidence", lambda *a: self.staged.append(a)), \
                mock.patch.object(billing, "dispute_subscription", lambda obj: (subscription, customer)), override_settings(STRIPE_WEBHOOK_SECRET="whsec_test"):
            return self.client.post(reverse("growth:webhook"), b"{}", content_type="application/json")

    def setUp(self):
        super().setUp()
        self.staged = []
        self.sub = self.bought()
        webplans.on_paid({"id": "cs_web", "payment_status": "paid", "subscription": "sub_web", "customer": "cus_test_1", "metadata": {"plan": "spark"},
                          "customer_details": {"email": "buyer@example.com", "name": "Buyer"}})
        mail.outbox.clear()

    def test_on_a_package(self):
        self.assertEqual(self.dispute(STRIPE_SUB).status_code, 200)
        self.assertEqual((Dispute.objects.get().subscription, len(self.staged)), (self.sub, 1))

    def test_on_a_website_plan_of_the_same_buyer(self):
        self.assertEqual(self.dispute("sub_web").status_code, 200)
        self.assertFalse(Dispute.objects.exists())                   # not on the Instagram package, and no evidence about it
        self.assertEqual(self.staged, [])
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("İTİRAZ", mail.outbox[0].subject)
        for words in ("$749.00", "product_not_received", "disputes/dp_1", "2027"):
            self.assertIn(words, mail.outbox[0].body)
        self.dispute("sub_web", status="lost")
        self.assertIn("KAYBEDİLDİ", mail.outbox[1].subject)
        self.assertIn("KAYBEDİLDİ", Lead.objects.get().note)

    def test_a_second_payment_of_the_same_buyer_is_still_told(self):
        self.dispute("sub_paid_twice")
        self.assertEqual(Dispute.objects.get().subscription, self.sub)

    def test_of_another_site(self):
        self.assertEqual(self.dispute("sub_elsewhere", customer="cus_elsewhere").status_code, 200)
        self.assertEqual((Dispute.objects.count(), len(mail.outbox)), (0, 0))

    def test_while_stripe_does_not_answer_it_is_not_lost(self):
        """Tracing the payment behind it fails: Stripe has to send the dispute again."""
        def busy(params):
            raise stripe.APIConnectionError("no answer")

        nobody = SimpleNamespace(v1=SimpleNamespace(invoice_payments=SimpleNamespace(list=busy)))
        with mock.patch.object(billing, "_client", lambda: nobody):
            with self.assertRaises(stripe.APIConnectionError):
                billing.dispute_subscription({"id": "dp_1", "payment_intent": "pi_1"})

        def gone(params):
            raise stripe.InvalidRequestError("no such payment", "payment")

        nobody.v1.invoice_payments.list = gone
        with mock.patch.object(billing, "_client", lambda: nobody):
            self.assertEqual(billing.dispute_subscription({"id": "dp_1", "payment_intent": "pi_1"}), ("", ""))


class SharedTables(Shop):
    """On the server accounts, packages and Stripe's notes stand in the same tables as another site's: nobody sees, mails or
    counts what is not ours, and nobody opens an account that is not theirs."""
    OTHER = "elsewhere.example"

    def setUp(self):
        super().setUp()
        self.user = User.objects.create_user("buyer@example.com", "buyer@example.com", "a-long-password-1")
        self.user.last_login = timezone.now()
        self.user.save()

    def there(self, **more):
        """A package of the other site, paid by the same person, renewing within a day."""
        return AgencySubscription.every_site.create(**{
            "site": self.OTHER, "user": self.user, "email": "buyer@example.com", "handle": "their.brand", "location": "Worldwide", "plan": "starter",
            "platform": "instagram", "amount": "79.99", "status": "active", "started_at": timezone.now(), "stripe_subscription_id": "sub_there",
            "stripe_customer_id": "cus_there", "current_period_end": timezone.now() + timedelta(hours=20), **more})

    def signs_in(self, password="a-long-password-1"):
        visitor = self.client_class()
        answer = visitor.post(reverse("growth:login"), {"email": "buyer@example.com", "password": password, **pressed()})
        return visitor if answer.status_code == 302 and "_auth_user_id" in visitor.session else None

    @override_settings(LINKSTERR_AGENCY_TOKEN="tok")
    def test_the_other_sites_packages_are_not_ours(self):
        Customer.objects.create(user=self.user)
        there = self.there()
        self.assertFalse(AgencySubscription.objects.exists())
        self.assertEqual(last_day.run(), 0)                       # that site mails its own customers
        self.assertEqual(self.client.get(reverse("growth:api_subscriptions"), HTTP_AUTHORIZATION="Bearer tok").json()["subscriptions"], [])
        views._on_checkout(paid_session(there))
        self.assertIsNone(views.sync(stripe_sub(id="sub_there", status="canceled")))
        client = self.signs_in()
        self.assertNotContains(client.get(reverse("growth:account")), "their.brand")
        with mock.patch.object(billing, "set_cancel", side_effect=AssertionError("must not be called")), \
                mock.patch.object(billing, "portal_url", side_effect=AssertionError("must not be called")):
            client.post(reverse("growth:cancel", args=[there.pk]))
            client.post(reverse("growth:billing"))
        there.refresh_from_db()
        self.assertEqual((there.status, there.cancel_at_period_end, there.handle), ("active", False, "their.brand"))
        self.assertFalse(mail.outbox)

    def test_every_row_says_that_it_came_from_here(self):
        self.user.delete()
        sub = self.bought()
        self.assertEqual({sub.site, sub.user.customer.site, *sub.user.growth_activity.values_list("site", flat=True)}, {"sterrmarketing.com"})

    @override_settings(STRIPE_WEBHOOK_SECRET="whsec_x")
    def test_an_event_the_other_site_has_noted_is_still_handled_here_and_once(self):
        self.user.delete()
        self.order()
        sub = AgencySubscription.objects.get()
        StripeEvent.objects.create(event_id="evt_1", type="checkout.session.completed")      # the same event at the other site
        event = {"id": "evt_1", "type": "checkout.session.completed", "data": {"object": paid_session(sub)}}
        with mock.patch.object(billing, "parse_event", return_value=event):
            said = [self.client.post(reverse("growth:webhook"), data=b"{}", content_type="application/json").content for _ in range(2)]
        self.assertEqual(said, [b"ok", b"duplicate"])
        sub.refresh_from_db()
        self.assertEqual(sub.status, "active")

    @override_settings(STRIPE_WEBHOOK_SECRET="whsec_x")
    def test_an_error_while_handling_is_never_taken_for_a_repeat(self):
        event = {"id": "evt_2", "type": "invoice.paid", "data": {"object": {}}}
        with mock.patch.object(billing, "parse_event", return_value=event), \
                mock.patch.dict(views.HANDLERS, {"invoice.paid": mock.Mock(side_effect=IntegrityError("a column we do not know"))}):
            with self.assertRaises(IntegrityError):                # a 500: Stripe sends it again
                self.client.post(reverse("growth:webhook"), data=b"{}", content_type="application/json")
        self.assertFalse(StripeEvent.objects.exists())

    def test_an_account_of_the_other_site_opens_once_its_address_is_confirmed(self):
        self.assertIsNone(self.signs_in())                         # no customer row at all
        customer = Customer.objects.create(user=self.user, site=self.OTHER)
        self.assertIsNone(self.signs_in())                         # anybody could have typed that address there
        customer.email_verified = True
        customer.save()
        self.assertIsNotNone(self.signs_in())
        Customer.objects.filter(pk=customer.pk).update(site="sterrmarketing.com", email_verified=False)
        self.assertIsNotNone(self.signs_in())                      # made here, by a payment
        customer.delete()
        User.objects.filter(pk=self.user.pk).update(is_staff=True)
        self.assertIsNotNone(self.signs_in())                      # the team

    def test_the_emailed_link_confirms_it(self):
        Customer.objects.create(user=self.user, site=self.OTHER)
        self.client.post(reverse("growth:reset"), {"email": "buyer@example.com", **pressed()})
        link = re.search(r"https?://[^/]+(/\S+)", mail.outbox[0].body).group(1)
        self.client.post(link, {"password": "chosen-by-the-owner-1"})
        self.assertIn("_auth_user_id", self.client.session)
        self.assertIsNone(self.signs_in())
        self.assertIsNotNone(self.signs_in("chosen-by-the-owner-1"))

    def test_a_session_of_the_other_site_opens_nothing_here(self):
        Customer.objects.create(user=self.user, email_verified=True)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 200)
        session = self.client.session
        session["_auth_user_backend"] = "django.contrib.auth.backends.ModelBackend"
        session.save()
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 302)

    def test_a_payment_ends_a_password_nobody_has_confirmed(self):
        Customer.objects.create(user=self.user, site=self.OTHER)
        sub = self.bought()
        self.assertEqual((sub.user, sub.status), (self.user, "active"))
        self.assertNotIn("_auth_user_id", self.client.session)     # an account that was there before is not opened by a payment
        self.assertIsNone(self.signs_in())
        welcome = next(m for m in mail.outbox if m.to == ["buyer@example.com"])
        self.assertIn("Choose a password for it", welcome.body)
        Customer.objects.filter(user=self.user).update(email_verified=True)
        self.assertIsNone(self.signs_in())                         # not even after somebody clicks "confirm" over there

    def test_a_confirmed_account_keeps_its_password(self):
        Customer.objects.create(user=self.user, site=self.OTHER, email_verified=True)
        sub = self.bought()
        self.assertEqual(sub.user, self.user)
        self.assertIsNotNone(self.signs_in())
        self.assertNotIn("Choose a password", next(m for m in mail.outbox if m.to == ["buyer@example.com"]).body)

    def test_an_account_somebody_made_by_hand_is_not_opened_by_a_payment(self):
        User.objects.filter(pk=self.user.pk).update(last_login=None)      # never used, and no customer row
        sub = self.bought()
        self.assertEqual((sub.user, sub.user.customer.site), (self.user, ""))
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertIsNone(self.signs_in())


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
        Customer.objects.create(user=User.objects.create_user("owner@example.com", "owner@example.com", "the-right-password-1"))
        from . import accounts
        for n in range(accounts.EMAIL_TRIES):
            response = self.client.post(reverse("growth:login"), {"email": "owner@example.com", "password": "wrong-password",
                                                                   **pressed()}, HTTP_CF_CONNECTING_IP=f"198.51.100.{n}")
            self.assertContains(response, escape(ui("en")["login_error"]), status_code=400)
        response = self.client.post(reverse("growth:login"), {"email": "owner@example.com", "password": "the-right-password-1",
                                                               **pressed()}, HTTP_CF_CONNECTING_IP="192.0.2.50")
        self.assertContains(response, escape(ui("en")["err_rate"]), status_code=400)

    def test_a_sign_in_without_the_page_s_stamp_is_asked_again(self):
        Customer.objects.create(user=User.objects.create_user("owner@example.com", "owner@example.com", "the-right-password-1"))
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
        self.at_stripe = {}   # what Stripe has and we do not know yet
        patcher = mock.patch.object(billing, "retrieve_subscription", side_effect=self.stripe_has)
        self.retrieve = patcher.start()
        self.addCleanup(patcher.stop)

    def stripe_has(self, sub_id):
        sub = AgencySubscription.objects.get(stripe_subscription_id=sub_id)
        return stripe_sub(**{"id": sub_id, "current_period_end": int(sub.current_period_end.timestamp()), **self.at_stripe})

    def event(self, **at_stripe):
        """Stripe has the subscription like this now and tells us."""
        self.at_stripe = at_stripe
        views._on_subscription(self.stripe_has("sub_1"))
        self.sub.refresh_from_db()

    def renews_in(self, **delta):
        end = timezone.now().replace(microsecond=0) + timedelta(**delta)   # Stripe counts in seconds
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
        self.assertEqual(sent.subject, "Your Starter Creator package renews tomorrow")
        with translation.override("en"):
            day = formats.date_format(end, "F j, Y")
        # The card is charged at an hour, and for half the world that is another day: the hour and UTC stand with the date.
        for words in ("$79.99", "@brand on Instagram", "If you'd like to cancel, sign in to your account here", "/account/",
                      f"renews tomorrow: on {day} at {end:%H:%M} UTC, less than 24 hours from now", "Sterr Marketing"):
            self.assertIn(words, sent.body)
        self.assertNotIn("{", sent.subject + sent.body)
        with mock.patch("django.utils.timezone.now", return_value=noon + timedelta(days=30)):   # the next month gets its own
            AgencySubscription.objects.filter(pk=self.sub.pk).update(current_period_end=end + timedelta(days=30))
            self.assertEqual(last_day.run(), 1)

    def test_going_out_late_it_counts_the_hours(self):
        for left, words in (({"hours": 23, "minutes": 50}, "tomorrow"), ({"hours": 5, "minutes": 10}, "in 5 hours"),
                            ({"hours": 1, "minutes": 10}, "in an hour"), ({"minutes": 20}, "within the hour")):
            mail.outbox.clear()
            self.renews_in(**left)
            self.assertEqual(last_day.run(), 1)
            self.assertEqual(mail.outbox[0].subject, f"Your Starter Creator package renews {words}")

    def test_no_reminder_on_top_of_it(self):
        self.renews_in(hours=23)
        call_command("send_renewal_reminders", stdout=StringIO())
        self.assertEqual([m.subject for m in mail.outbox], ["Your Starter Creator package renews tomorrow"])

    def test_the_reminder_the_terms_promise_needs_no_setting_in_stripe(self):
        self.renews_in(days=3, hours=1)
        self.assertEqual(last_day.remind_ahead(), 0)                              # not yet
        self.renews_in(days=2, hours=23)
        self.assertEqual((last_day.remind_ahead(), last_day.remind_ahead(), last_day.run()), (1, 0, 0))
        views._on_invoice_upcoming({"parent": {"subscription_details": {"subscription": "sub_1"}}})   # Stripe's notice comes too
        self.assertEqual(len(mail.outbox), 1)
        self.assertTrue(mail.outbox[0].subject.startswith("Your Starter Creator package renews in 3 days ("), mail.outbox[0].subject)

    def test_stripes_notice_and_our_own_check_at_the_same_moment(self):
        self.renews_in(days=2, hours=23)
        one, other = AgencySubscription.objects.get(), AgencySubscription.objects.get()
        self.assertEqual((views.send_reminder(one), views.send_reminder(other)), (True, False))
        self.assertEqual(len(mail.outbox), 1)

    def test_no_reminder_for_a_cancel_we_did_not_hear_of_and_a_failed_one_is_tried_again(self):
        end = self.renews_in(days=2)
        with mock.patch("apps.growth.notifications.EmailMessage.send", side_effect=OSError("mail server down")), self.assertLogs("apps.growth", "ERROR"):
            self.assertEqual(last_day.remind_ahead(), 0)
        self.sub.refresh_from_db()
        self.assertIsNone(self.sub.reminded_for)
        self.at_stripe = {"cancel_at": int(end.timestamp())}
        self.assertEqual(last_day.remind_ahead(), 0)
        self.assertFalse([m for m in mail.outbox if "renews" in m.subject])
        self.sub.refresh_from_db()
        self.assertTrue(self.sub.cancel_at_period_end)

    def test_the_check_looks_after_both_emails(self):
        with mock.patch.object(last_day, "run") as run, mock.patch.object(last_day, "remind_ahead") as ahead, \
                mock.patch.object(last_day, "connection"):
            last_day._background()
            run.assert_called_once_with()
            ahead.assert_called_once_with()

    def test_a_cancel_in_stripes_portal_counts(self):
        """The portal writes cancel_at and leaves cancel_at_period_end False (flexible billing)."""
        end = int(self.renews_in(hours=20).timestamp())
        self.event(cancel_at=end)
        self.assertEqual((self.sub.cancel_at_period_end, self.sub.cancel_source, self.sub.status), (True, "stripe", "active"))
        self.assertEqual(sum(m.subject.startswith("Cancellation confirmed") for m in mail.outbox), 1)
        self.assertEqual(last_day.run(), 0)
        self.event(cancel_at=None)                    # taken back in the portal
        self.assertFalse(self.sub.cancel_at_period_end)
        self.event(cancel_at=end + 40 * 86400)        # ends later: this month still renews
        self.assertFalse(self.sub.cancel_at_period_end)
        days_ago = timezone.now().replace(microsecond=0) - timedelta(days=3)
        self.event(cancel_at=end, canceled_at=int(days_ago.timestamp()))          # we hear of it late: the date is Stripe's
        self.assertEqual(self.sub.cancel_requested_at, days_ago)

    def test_an_old_event_that_arrives_late_does_not_take_a_cancel_back(self):
        self.renews_in(hours=20)
        self.event(cancel_at_period_end=True)
        views._on_subscription(stripe_sub(id="sub_1", current_period_end=int(self.sub.current_period_end.timestamp())))
        self.sub.refresh_from_db()
        self.assertTrue(self.sub.cancel_at_period_end)

    def test_another_sites_subscription_is_not_asked_for(self):
        views._on_subscription(stripe_sub(id="sub_other"))
        self.retrieve.assert_not_called()

    def test_taking_back_a_cancel_clears_the_field_that_holds_it(self):
        end = int(self.renews_in(hours=20).timestamp())
        client = mock.Mock()
        client.v1.subscriptions.update.return_value.to_dict.return_value = stripe_sub()
        for at_stripe, params in (({"cancel_at": end}, {"cancel_at": ""}),
                                  ({"cancel_at": end, "cancel_at_period_end": True}, {"cancel_at_period_end": False})):
            self.at_stripe = at_stripe
            with mock.patch.object(billing, "_client", return_value=client):
                billing.set_cancel("sub_1", False)
            client.v1.subscriptions.update.assert_called_with("sub_1", params=params)

    def test_stripe_is_asked_before_it_leaves(self):
        end = self.renews_in(hours=20)
        self.at_stripe = {"cancel_at": int(end.timestamp())}      # canceled there, no message reached us
        self.assertEqual(last_day.run(), 0)
        self.sub.refresh_from_db()
        self.assertEqual((self.sub.cancel_at_period_end, self.sub.last_day_for), (True, None))
        self.assertFalse([m for m in mail.outbox if "renews" in m.subject])
        self.assertEqual((last_day.run(), self.retrieve.call_count), (0, 1))      # it is no longer on the list

    def test_it_waits_while_stripe_does_not_answer(self):
        self.renews_in(hours=20)
        self.retrieve.side_effect = OSError("no answer")
        with self.assertLogs("apps.growth.last_day", "ERROR"):
            self.assertEqual(last_day.run(), 0)
        self.assertFalse(mail.outbox)
        self.retrieve.side_effect = self.stripe_has
        self.assertEqual(last_day.run(), 1)

    @override_settings(EMAIL_BACKEND="apps.core.resend_backend.ResendEmailBackend", RESEND_API_KEY="re_test")
    def test_it_goes_once_even_if_the_mail_services_answer_is_lost(self):
        self.renews_in(hours=20)
        with mock.patch("apps.core.resend_backend.requests.post", side_effect=TimeoutError("no answer")) as post:
            self.assertEqual(last_day.run(), 0)                                   # taken or not? we cannot know
        name = post.call_args.kwargs["headers"]["Idempotency-Key"]
        with mock.patch("apps.core.resend_backend.requests.post", return_value=mock.Mock(status_code=409, text="used")) as post:
            self.assertEqual((last_day.run(), last_day.run()), (1, 0))            # "I have one of this name": it is sent
        self.assertEqual(post.call_args.kwargs["headers"]["Idempotency-Key"], name)
        with mock.patch("apps.core.resend_backend.requests.post", return_value=mock.Mock(status_code=409, text="other")):
            with self.assertRaises(RuntimeError):                                 # an email without a name: an error stays an error
                mail.EmailMessage("s", "b", "a@example.com", ["b@example.com"]).send()

    def test_the_health_check_is_the_sites_own_clock(self):
        with mock.patch("apps.core.health.last_day.run_soon") as run_soon:
            self.assertEqual(self.client.get("/healthz").content, b"ok")
            run_soon.assert_called_once_with()
            run_soon.side_effect = RuntimeError("no thread left")
            with self.assertLogs("apps.core.health", "ERROR"):
                self.assertEqual(self.client.get("/healthz").content, b"ok")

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
        self.assertEqual(self.sub.mail_error, "Son gün e-postası: mail server down")      # the team sees it in the admin
        self.assertEqual(last_day.run(), 1)
        self.sub.refresh_from_db()
        self.assertEqual(self.sub.mail_error, "")

    def test_the_email_names_the_price_stripe_will_take(self):
        ends = {"current_period_end": int(self.renews_in(hours=20).timestamp())}
        self.event(items={"data": [{**ends, "price": {"unit_amount": 14999, "currency": "usd"}}]})     # changed there by hand
        self.assertEqual(str(self.sub.amount), "149.99")
        self.event(items={"data": [{**ends, "price": {"unit_amount": 500000, "currency": "try"}}]})    # we only sell in dollars
        self.assertEqual(str(self.sub.amount), "149.99")
        self.assertEqual(last_day.run(), 1)
        self.assertIn("$149.99", mail.outbox[-1].body)
        AgencySubscription.objects.filter(pk=self.sub.pk).update(amount="79.99", last_day_for=None)      # the news never reached us
        self.at_stripe["items"] = {"data": [{**ends, "price": {"unit_amount": 14999, "currency": "usd"}}]}
        self.assertEqual((last_day.run(), last_day.run()), (0, 1))                                        # taken over, then sent
        self.assertIn("$149.99", mail.outbox[-1].body)

    def test_a_cancel_we_hear_of_only_after_the_end_is_on_record(self):
        end = int(self.renews_in(hours=20).timestamp())
        days_ago = timezone.now().replace(microsecond=0) - timedelta(days=9)
        self.event(status="canceled", cancel_at=end, canceled_at=int(days_ago.timestamp()))
        self.assertEqual((self.sub.status, self.sub.cancel_requested_at, self.sub.cancel_source), ("canceled", days_ago, "stripe"))
        self.assertNotIn("never canceled", str(evidence.build(self.sub)))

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


class FakeStripe:
    """Remembers what setup_stripe makes, like an empty Stripe account."""

    def __init__(self):
        self.products, self.prices, self.portals, self.hooks = [], [], [], []
        made = lambda shelf, prefix: lambda params: shelf.append(SimpleNamespace(id=f"{prefix}_{len(shelf) + 1}", **params)) or shelf[-1]   # noqa: E731
        listed = lambda found: SimpleNamespace(data=found)                                                                                # noqa: E731
        hook = made(self.hooks, "we")
        self.v1 = SimpleNamespace(
            products=SimpleNamespace(create=made(self.products, "prod")),
            prices=SimpleNamespace(create=made(self.prices, "price"),
                                   list=lambda params: listed([p for p in self.prices if p.lookup_key in params["lookup_keys"]])),
            billing_portal=SimpleNamespace(configurations=SimpleNamespace(
                create=made(self.portals, "bpc"), list=lambda params: listed(self.portals), update=lambda pk, params: None)),
            webhook_endpoints=SimpleNamespace(
                create=lambda params: setattr(hook(params), "secret", "whsec_new") or self.hooks[-1], list=lambda params: listed(self.hooks),
                update=lambda pk, params: None))


class GoingLive(TestCase):
    """What happens on the day the site is set up, in the order it is done."""

    def setUp(self):
        cache.clear()

    def setup_stripe(self, account):
        with tempfile.TemporaryDirectory() as folder, mock.patch("stripe.StripeClient", return_value=account), \
                override_settings(STRIPE_SECRET_KEY="sk_test_x"):
            out, env = StringIO(), Path(folder) / ".env"
            call_command("setup_stripe", site_url="https://sterrmarketing.com", env_file=str(env), stdout=out)
            return out.getvalue(), env.read_text() if env.exists() else ""

    def test_setup_stripe_makes_everything_once_under_this_sites_name(self):
        account = FakeStripe()
        said, env = self.setup_stripe(account)
        self.assertEqual((len(account.products), len(account.prices), len(account.portals), len(account.hooks)), (9, 9, 1, 1))
        # The Stripe account is shared: the card statement must name this site.
        self.assertEqual({p.statement_descriptor for p in account.products}, {"STERRMARKETING"})
        self.assertLessEqual(len(billing.STATEMENT), 22)
        self.assertEqual(account.hooks[0].url, "https://sterrmarketing.com/growth/stripe/webhook/")
        self.assertEqual(set(account.hooks[0].enabled_events), set(views.HANDLERS))
        self.assertEqual(account.portals[0].features["customer_update"]["allowed_updates"], ["address"])   # one address: the one they sign in with
        self.assertNotIn("whsec_new", said)
        self.assertIn("STRIPE_WEBHOOK_SECRET=whsec_new", env)
        self.setup_stripe(account)
        self.assertEqual((len(account.products), len(account.prices), len(account.portals), len(account.hooks)), (9, 9, 1, 1))
        with mock.patch.object(billing, "_client", return_value=account):
            self.assertEqual(billing.price_id("tiktok", "pro"), next(p.id for p in account.prices if p.lookup_key == "sterrmarketing_tiktok_pro_monthly_usd"))

    def test_no_payment_before_the_site_can_hear_stripe(self):
        for key, secret, on, expected in (("sk", "whsec", True, True), ("sk", "", True, False), ("", "whsec", True, False), ("sk", "whsec", False, False)):
            with override_settings(STRIPE_SECRET_KEY=key, STRIPE_WEBHOOK_SECRET=secret, GROWTH_PAYMENTS=on):
                self.assertEqual(billing.enabled(), expected, (key, secret, on))

    def test_the_payment_page_carries_this_sites_name(self):
        sub = AgencySubscription(pk=7, plan="rising", platform="instagram", lang="en", amount="149.99")
        client = mock.Mock()
        with mock.patch.object(billing, "_client", return_value=client), mock.patch.object(billing, "price_id", return_value="price_1"):
            billing.create_checkout(sub, "https://x/ok", "https://x/no")
        self.assertEqual(client.v1.checkout.sessions.create.call_args.kwargs["params"]["branding_settings"], {"display_name": "Sterr Marketing"})

    def test_a_server_without_a_database_address_refuses_to_start(self):
        for key, missing in (("", "SECRET_KEY is empty"), ("a-long-random-text", "DB_HOST is empty")):
            with mock.patch.dict(os.environ, {"RENDER": "true", "DATABASE_URL": "", "DB_HOST": "", "SECRET_KEY": key}), \
                    mock.patch.object(sys, "argv", ["gunicorn"]), self.assertRaisesMessage(ImproperlyConfigured, missing):
                runpy.run_path(str(settings.BASE_DIR / "config" / "settings.py"))
        with mock.patch.dict(os.environ, {"RENDER": "", "DATABASE_URL": "", "DB_HOST": ""}), mock.patch.object(sys, "argv", ["manage.py", "runserver"]):
            local = runpy.run_path(str(settings.BASE_DIR / "config" / "settings.py"))
        self.assertTrue(local["DATABASES"]["default"]["ENGINE"].endswith("sqlite3"))    # at home it stays easy

    def test_the_evidence_speaks_of_this_site(self):
        sub = AgencySubscription.objects.create(email="me@example.com", handle="brand", location="Worldwide", plan="starter", platform="instagram",
                                                amount="79.99", status="active", started_at=timezone.now(), current_period_end=timezone.now())
        sub.refresh_from_db()
        text = " ".join(str(v) for v in evidence.build(sub).values())
        self.assertIn("terms section 1.1, effective 2026-12-26", text)
        self.assertNotIn("2a", text)
        self.assertLessEqual(set(re.findall(r"Sterr (\w+)", text)), {"Marketing", "Technologies"})
