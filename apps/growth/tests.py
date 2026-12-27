"""The purchase of a signed-in customer, the dashboard, Stripe's events and the emails before a renewal. The way from a buy
button through the account to the payment page has its own file: test_purchase.py. Stripe is a fake (testing.py)."""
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

from . import billing, evidence, last_day, limits, linksterr, notifications, purchase, views
from .constants import TERMS_VERSION
from .models import AgencySubscription, Customer, Dispute, StripeEvent
from .testing import BUYER, PASSWORD, FakeStripe, Shop, Thing, fields
from .ui import ui

User = get_user_model()


def stripe_sub(**over):
    return {"id": "sub_test_1", "status": "active", "customer": "cus_test_1", "current_period_end": 1900000000,
            "cancel_at_period_end": False, **over}


class Paying(Shop):
    # --- the button ----------------------------------------------------------------------------

    def test_a_signed_in_customer_goes_straight_to_stripe_with_nothing_filled_in(self):
        user = self.member()
        response = self.order()
        asked = self.stripe.pages[-1]
        self.assertEqual((response.status_code, response["Location"]), (303, asked.url))
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.handle, sub.plan, sub.status, sub.user, sub.email, sub.location), ("", "rising", "pending", user, BUYER, "Worldwide"))
        self.assertTrue(sub.terms_accepted_at)                # pressing the button accepts the terms
        self.assertEqual(sub.terms_version, TERMS_VERSION)
        self.assertEqual(len(mail.outbox), 0)                 # nothing is sent before a payment
        self.assertEqual((sub.stripe_checkout_session_id, sub.stripe_customer_id), (asked.id, asked.customer))
        field, note = asked.custom_fields[0], asked.custom_text["submit"]["message"]
        self.assertLessEqual(len(field["label"]["custom"]), 100)       # Stripe's limit for a field label
        self.assertIn("Instagram", field["label"]["custom"])
        self.assertIn(site.PATHS["terms"]["en"], note)        # the terms are linked above Stripe's pay button
        self.assertLessEqual(len(note), 1200)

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
        self.member()
        self.order()
        self.order()
        self.assertEqual(AgencySubscription.objects.count(), 1)
        self.assertIn("canceled=1", self.stripe.pages[-1].cancel_url)
        self.order(plan="pro")                                # another size is another package
        self.assertEqual(sorted(AgencySubscription.objects.values_list("plan", flat=True)), ["pro", "rising"])

    def test_an_unknown_package_or_language_opens_nothing(self):
        self.member()
        self.assertEqual(self.order(plan="nope").status_code, 302)
        self.assertEqual(self.order(lang="xx").status_code, 404)
        self.assertEqual((AgencySubscription.objects.count(), self.stripe.calls), (0, []))

    def test_when_stripe_does_not_answer_the_page_says_so_and_the_next_press_works(self):
        self.member()
        self.stripe.down = True
        with self.assertLogs("apps.growth.purchase", "ERROR"):
            response = self.order()
        self.assertEqual(response["Location"], purchase.start_path("en", error="payment"))
        self.assertContains(self.client.get(response["Location"]), escape(ui("en")["err_payment"]))
        self.stripe.down = False
        self.web.accepted.clear()
        self.assertEqual(self.order()["Location"], self.stripe.pages[-1].url)

    # --- TikTok --------------------------------------------------------------------------------

    def test_a_tiktok_button_opens_a_tiktok_package(self):
        self.member()
        response = self.order(platform="tiktok")
        self.assertEqual(response.status_code, 303)
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.platform, sub.plan), ("tiktok", "rising"))
        asked = self.stripe.pages[-1]
        self.assertIn("TikTok", asked.custom_fields[0]["label"]["custom"])
        self.assertNotIn("Instagram", asked.custom_fields[0]["label"]["custom"] + asked.custom_text["submit"]["message"])
        self.assertEqual(asked.cancel_url, settings.SITE_URL + views.start_path("en", "tiktok", canceled=1))
        self.assertIn("for=tiktok", asked.cancel_url)         # back from Stripe, the switch is still on TikTok
        self.order()                                          # the same size for Instagram is another package
        self.assertEqual(sorted(AgencySubscription.objects.values_list("platform", flat=True)), ["instagram", "tiktok"])

    def test_an_unknown_platform_is_instagram(self):
        self.member()
        self.order(platform="myspace")
        self.assertEqual(AgencySubscription.objects.get().platform, "instagram")

    def test_a_tiktok_payment_reads_the_tiktok_username(self):
        sub = self.bought(platform="tiktok", typed="https://www.tiktok.com/@Some.Creator?lang=en")
        self.assertEqual((sub.platform, sub.handle, sub.status), ("tiktok", "some.creator", "active"))
        welcome = [m for m in mail.outbox if m.to == [BUYER]]
        self.assertIn("on TikTok", welcome[0].subject)
        self.assertNotIn("Instagram", welcome[0].subject + welcome[0].body)
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertIn("TikTok", page)
        self.assertIn("@some.creator", page)
        self.assertIn(escape(ui("en", "tiktok")["public_warning"]), page)

    def test_the_purchase_event_names_the_platform(self):
        self.member()
        self.order(platform="tiktok")
        self.assertContains(self.pays(), "tiktok_rising")

    def test_a_tiktok_press_asked_again_comes_back_to_tiktok(self):
        response = self.order(platform="tiktok", stamp="")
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
        # the same customer's TikTok package, running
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

    def test_a_payment_starts_the_package_and_reads_the_username(self):
        user = self.member()
        self.order()
        response = self.pays()
        self.assertEqual(response.status_code, 200)
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.status, sub.user, sub.email, sub.phone), ("active", user, BUYER, "+447700900123"))
        self.assertEqual(sub.handle, "your.brand")            # typed at Stripe as "@Your.Brand "
        self.assertEqual(fields(response.content.decode()), [])
        welcome = [m for m in mail.outbox if m.to == [BUYER]]
        self.assertEqual(len(welcome), 1)
        self.assertIn("@your.brand", welcome[0].subject)
        self.assertNotIn("Choose a password", welcome[0].body)       # it has one
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 200)

    def test_a_pasted_profile_link_becomes_the_username(self):
        sub = self.bought(typed="https://www.instagram.com/Some.Brand/?igsh=abc")
        self.assertEqual(sub.handle, "some.brand")

    def test_a_sentence_is_never_mended_into_a_username(self):
        sub = self.bought(typed="my brand page")
        self.assertEqual(sub.handle, "")                     # asked in the dashboard, not guessed as "mybrandpage"

    def test_the_page_after_a_payment_asks_stripe_only_so_often(self):
        """Whoever has a package could load it again and again with made-up numbers, and Stripe counts our questions."""
        self.bought()
        page = self.stripe.pages[-1]
        for n in range(limits.THANKS_PAGES_AN_HOUR + 5):
            self.client.get(reverse("growth:success"), {"lang": "en", "sub": AgencySubscription.objects.get().pk, "session_id": page.id})
        self.assertEqual(self.stripe.calls.count("checkout_sessions_retrieve"), limits.THANKS_PAGES_AN_HOUR)
        self.assertContains(self.returns(page), "@your.brand")          # and it still says that the package runs

    def test_nobody_else_sees_the_order(self):
        self.member()
        self.order()
        stranger = self.client_class()
        for somebody in (None, "x@example.com"):
            if somebody:
                self.member(somebody, client=stranger)
            self.assertContains(self.pays(stranger), escape(ui("en")["unknown_title"]))
            self.assertEqual(AgencySubscription.objects.get().status, "pending")
            self.assertEqual(self.signed_in(stranger), User.objects.filter(username=somebody).first())

    def test_the_buyer_who_was_signed_out_meanwhile_is_not_signed_in_by_the_address_of_the_page(self):
        self.member()
        self.order()
        self.client.logout()
        self.assertContains(self.pays(), escape(ui("en")["unknown_title"]))
        self.assertIsNone(self.signed_in())

    def test_webhook_first_then_the_success_page(self):
        user = self.member()
        self.order()
        page = self.stripe.pay(self.stripe.pages[-1])
        self.assertEqual(self.event("checkout.session.completed", page.to_dict()).content, b"ok")
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.status, sub.user, sub.handle), ("active", user, "your.brand"))
        self.assertContains(self.returns(page), escape(ui("en")["success_title"]))
        self.assertEqual(len([m for m in mail.outbox if m.to == [BUYER]]), 1)   # one welcome, not two

    def test_an_event_passed_on_with_the_shared_key_counts_once_and_only_as_stripe_tells_it(self):
        self.member()
        self.order()
        page = self.stripe.pay(self.stripe.pages[-1])
        self.stripe.events["evt_1"] = Thing(id="evt_1", type="checkout.session.completed", data={"object": page.to_dict()})
        def tell(data, key="shared-key"):
            return self.client.post(reverse("growth:passed_on"), data, content_type="application/json", HTTP_AUTHORIZATION=f"Bearer {key}")
        self.assertEqual(tell({"id": "evt_1"}, key="").status_code, 401)            # the key is not set: closed
        with override_settings(LINKSTERR_AGENCY_TOKEN="shared-key"), mock.patch.object(views.linksterr, "ping_soon") as ping:
            self.assertEqual(tell({"id": "evt_1"}, key="wrong").status_code, 401)
            for nonsense in ({}, [], "x", {"id": 7}, {"id": "../customers/cus_1"}, {"id": "evt_1\n"}):
                self.assertEqual(tell(nonsense).status_code, 400, nonsense)
            # an event that is made up, with a payment in the call
            self.assertEqual(tell({"id": "evt_2", "type": "checkout.session.completed", "data": {"object": {"id": page.id, "status": "complete", "payment_status": "paid"}}}).status_code, 404)
            self.assertEqual(AgencySubscription.objects.get().status, "pending")
            self.stripe.down = True                                                 # Stripe can't be asked: it has to come again
            with self.assertRaises(stripe.APIConnectionError):
                tell({"id": "evt_1"})
            self.stripe.down = False
            with self.captureOnCommitCallbacks(execute=True):
                self.assertEqual([tell({"id": "evt_1"}).content for _ in range(2)], [b"ok", b"duplicate"])
            self.assertTrue(ping.called)
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.status, sub.handle), ("active", "your.brand"))
        self.assertEqual(self.event("checkout.session.completed", page.to_dict()).status_code, 200)
        self.assertEqual(len([m for m in mail.outbox if m.to == [BUYER]]), 1)

    def test_an_address_with_look_alike_letters_is_another_address(self):
        """Postgres takes the dotless i and the long s for i and s when it compares without case."""
        Lead.objects.create(name="Dentist", email="info@citydental.example", plan="dominance", paid=True, stripe_customer_id="cus_web", lang="en")
        for address, theirs in (("info@citydental.example", "cus_web"), ("info@c\u0131tydental.example", ""), ("info@city\u017fdental.example", "")):
            self.assertEqual(purchase.paying_customer(User.objects.create_user(address, address)), theirs, address)
        for file in ("accounts.py", "purchase.py", "codes.py", "billing.py"):
            self.assertNotIn("__iexact", (settings.BASE_DIR / "apps/growth" / file).read_text(encoding="utf-8"))

    def test_events_of_other_sites_on_the_same_stripe_account_are_ignored(self):
        self.member()
        self.order()
        sub = AgencySubscription.objects.get()
        foreign = {**self.stripe.pay(self.stripe.pages[-1]).to_dict(), "id": "cs_other_site"}
        foreign["metadata"] = {"subscription_id": str(sub.pk), "platform": "tiktok", "handle": "someone", "plan": "pro"}
        views._on_checkout(foreign)
        self.assertEqual(AgencySubscription.objects.get().status, "pending")
        self.assertIsNone(views.sync(stripe_sub(id="sub_of_another_site")))

    def test_an_earlier_payment_page_of_the_same_package_can_still_be_paid(self):
        self.member()
        self.order()
        self.order()
        first, second = self.stripe.pages
        self.assertContains(self.pays(page=first), escape(ui("en")["success_title"]))
        self.assertEqual(AgencySubscription.objects.get().status, "active")

    # --- a username Stripe's field did not give us ---------------------------------------------

    def test_an_unreadable_username_is_asked_for_once_in_the_dashboard(self):
        self.member()
        self.order()
        response = self.pays(typed="my page is called sunny days ☀")
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.status, sub.handle), ("active", ""))    # paid, but there is no account to promote yet
        self.assertIn("sunny days", sub.note)                         # what was typed is kept for the team
        ask = reverse("growth:handle", args=[sub.pk])
        self.assertContains(response, f'action="{ask}"')              # the success page asks right away
        self.assertEqual(len(fields(response.content.decode())), 1)
        welcome = [m for m in mail.outbox if m.to == [BUYER]]
        self.assertEqual(welcome[0].subject, notifications.NO_HANDLE_SUBJECT.replace("{platform}", "Instagram"))
        self.assertIn("never ask for your Instagram password", welcome[0].body)
        team = [m for m in mail.outbox if m.to != [BUYER]]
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
        self.member("x@example.com", client=other)
        other.post(reverse("growth:handle", args=[sub.pk]), {"lang": "en", "handle": "mine.instead"})
        self.assertEqual(self.client_class().post(reverse("growth:handle", args=[sub.pk]), {"handle": "mine"}).status_code, 302)
        sub.refresh_from_db()
        self.assertEqual(sub.handle, "")

    # --- the dashboard -------------------------------------------------------------------------

    def test_a_customer_adds_a_package_and_a_website_plan_from_the_dashboard(self):
        first = self.bought()
        paid_with = self.stripe.pages[-1].customer
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertIn('id="add"', page)
        self.assertIn(f'action="{reverse("growth:order")}"', page)
        self.assertIn(f'action="{reverse("pages:plan_checkout")}"', page)
        self.assertEqual(fields(page), [])                            # buttons only
        # another package: it belongs to the account, and Stripe's field starts with the known username
        self.assertEqual(self.order(plan="pro").status_code, 303)
        second = AgencySubscription.objects.get(plan="pro")
        self.assertEqual((second.user, second.email, second.status), (first.user, BUYER, "pending"))
        asked = self.stripe.pages[-1]
        self.assertEqual((asked.custom_fields[0]["text"]["default_value"], asked.customer), ("your.brand", paid_with))
        # a website plan: the payment page opens for the same Stripe customer and returns to the dashboard
        back = f"{reverse('growth:account')}?lang=en"
        response = self.order_plan(back=back)
        asked = self.stripe.pages[-1]
        self.assertEqual((response.status_code, response["Location"]), (303, asked.url))
        self.assertEqual((asked.metadata["plan"], asked.customer, asked.cancel_url), ("spark", paid_with, f"{settings.SITE_URL}{back}&canceled=1#plans"))
        # once paid (with the account's email) the plan is listed in the dashboard
        self.event("checkout.session.completed", self.stripe.pay(asked).to_dict())
        self.assertContains(self.client.get(reverse("growth:account")), escape(ui("en")["acc_web_title"]))

    def test_what_was_not_paid_yet_has_not_started(self):
        user = self.member()
        self.order()
        for code, amount in (("en", "$149.99 / month"), ("tr", "$149.99 / ay")):
            page = self.client.get(purchase.account_path("account", code))
            self.assertContains(page, ui(code)["st_pending"])
            self.assertContains(page, f"{ui(code)['acc_pay']} · {amount}</button>")
            for untrue in ("acc_ordered", "acc_no_handle"):
                self.assertNotContains(page, escape(ui(code)[untrue].replace("{date}", "").strip()))
        AgencySubscription.objects.all().delete()
        Lead.objects.create(name="Ada", email=user.email, plan="spark", amount="$749 / ay", paid=True, lang="en")
        page = self.client.get(purchase.account_path("account", "en"))
        self.assertContains(page, "$749")
        self.assertNotContains(page, escape(ui("en")["acc_empty"]))         # a website plan is not "no packages yet"

    def test_the_owner_cancels_from_the_dashboard(self):
        sub = self.bought()
        page = self.client.get(reverse("growth:account")).content.decode()
        self.assertIn(reverse("growth:cancel", args=[sub.pk]), page)
        self.assertEqual(self.client.get(reverse("growth:cancel", args=[sub.pk])).status_code, 200)
        self.client.post(reverse("growth:cancel", args=[sub.pk]))
        sub.refresh_from_db()
        self.assertTrue(sub.cancel_at_period_end)
        self.assertEqual(sub.status, "active")        # the paid month runs to its end
        self.client.post(reverse("growth:resume", args=[sub.pk]))
        sub.refresh_from_db()
        self.assertFalse(sub.cancel_at_period_end)

    def test_someone_else_cannot_cancel_it(self):
        self.bought()
        sub = AgencySubscription.objects.get()
        other = self.client_class()
        self.member("x@example.com", client=other)
        with mock.patch.object(billing, "set_cancel", side_effect=AssertionError("must not be called")):
            other.post(reverse("growth:cancel", args=[sub.pk]))
        self.assertFalse(AgencySubscription.objects.get().cancel_at_period_end)

    def test_stripes_portal_is_for_an_account_that_has_paid(self):
        """A card can be added there: somebody with stolen numbers would like that page too."""
        self.member()
        self.order()
        for _ in range(2):
            answer = self.client.post(reverse("growth:billing"), {"lang": "en"})
            self.assertEqual(answer["Location"], f"{settings.SITE_URL}{reverse('growth:account')}?lang=en")
        self.assertNotIn("billing_portal_sessions_create", self.stripe.calls)
        self.pays()
        answer = self.client.post(reverse("growth:billing"), {"lang": "en"})
        self.assertEqual((answer.status_code, answer["Location"]), (303, f"https://billing.stripe.test/{self.stripe.pages[-1].customer}"))

    def test_the_owner_of_an_account_without_a_password_chooses_one(self):
        """An account made with Google or, in the past, by a payment."""
        self.with_google()
        self.assertEqual(self.client.get(reverse("growth:set_password")).status_code, 200)
        response = self.client.post(reverse("growth:set_password"), {"password": PASSWORD})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.get().check_password(PASSWORD))
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 200)   # still signed in


class OldPages(Shop):
    """Until December 2026 a payment page opened for anybody, without an account. Pages opened before the change can be paid
    until they run out: whoever pays on one gets the account its email address makes, as before."""

    def old_page(self, client=None, plan="rising", platform="instagram", **more):
        """What the version before left behind: a page at Stripe for nobody, an unpaid package, a note in the session."""
        sub = AgencySubscription.objects.create(platform=platform, plan=plan, amount="149.99", lang="en", location="Worldwide", terms_accepted_at=timezone.now())
        number = f"cs_old_{sub.pk}"
        self.stripe.pages.append(Thing(
            id=number, url=f"https://checkout.stripe.test/{number}", status="open", payment_status="unpaid", mode="subscription", created=0, customer=None,
            client_reference_id=str(sub.pk), subscription=None, custom_fields=[{"key": billing.HANDLE_FIELDS[platform], "type": "text"}],
            success_url=f"{settings.SITE_URL}{reverse('growth:success')}?lang=en&sub={sub.pk}&session_id={{CHECKOUT_SESSION_ID}}",
            metadata={"subscription_id": str(sub.pk), "platform": platform, "handle": "", "plan": plan}))
        AgencySubscription.objects.filter(pk=sub.pk).update(stripe_checkout_session_id=number)
        client = client or self.client
        session = client.session
        session[views.ORDERS_KEY] = [*session.get(views.ORDERS_KEY, []), sub.pk]
        session.save()
        return self.stripe.pages[-1]

    def paid(self, email=BUYER, client=None, **more):
        page = self.old_page(client, **more)
        self.pays(client, page, email=email)
        return AgencySubscription.objects.get(stripe_checkout_session_id=page.id)

    def test_payment_makes_the_account_and_signs_the_buyer_in(self):
        sub = self.paid()
        user = User.objects.get()
        self.assertEqual((user.email, user.has_usable_password(), user.customer.email_verified), (BUYER, False, False))
        self.assertEqual((sub.status, sub.user, sub.email, sub.phone, sub.handle), ("active", user, BUYER, "+447700900123", "your.brand"))
        self.assertEqual(self.signed_in(), user)
        # the welcome carries the link to choose a password
        welcome = [m for m in mail.outbox if m.to == [BUYER]]
        self.assertEqual(len(welcome), 1)
        self.assertIn("/account/password/", welcome[0].body)
        self.assertEqual(self.client.get(reverse("growth:account")).status_code, 200)

    def test_the_next_payment_of_such_an_account_needs_the_code(self):
        user = self.paid().user
        mail.outbox.clear()
        response = self.order(plan="pro")
        self.assertEqual(response["Location"], purchase.account_path("signup_code", "en"))
        self.assertEqual(AgencySubscription.objects.count(), 1)
        page = self.client.get(response["Location"])
        self.assertContains(page, escape(ui("en")["code_lead_own"].replace("{email}", BUYER)))
        self.assertNotContains(page, escape(ui("en")["code_other"]))              # it is about this account's address
        response = self.type_code()
        self.assertEqual(response["Location"], self.stripe.pages[-1].url)
        self.assertEqual((self.stripe.pages[-1].metadata["plan"], AgencySubscription.objects.get(plan="pro").user), ("pro", user))
        self.assertTrue(Customer.objects.get(user=user).email_verified)

    def test_another_browser_cannot_open_the_order_or_the_account(self):
        page = self.old_page()
        stranger = self.client_class()
        self.assertContains(self.pays(stranger, page, email=BUYER), escape(ui("en")["unknown_title"]))
        self.assertIsNone(self.signed_in(stranger))
        self.assertEqual(AgencySubscription.objects.get().status, "pending")

    def test_paying_with_the_email_of_an_existing_account_does_not_open_it(self):
        owner = User.objects.create_user("owner@example.com", "owner@example.com", PASSWORD)
        sub = self.paid("owner@example.com")
        self.assertEqual((sub.status, sub.user), ("active", owner))   # the package is theirs to find after signing in
        self.assertIsNone(self.signed_in())

    def test_webhook_first_then_the_success_page(self):
        page = self.stripe.pay(self.old_page(), email=BUYER)
        views._on_checkout(page.to_dict())
        sub = AgencySubscription.objects.get()
        self.assertEqual((sub.status, sub.user.email, sub.handle), ("active", BUYER, "your.brand"))
        self.returns(page)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(self.signed_in(), sub.user)
        self.assertEqual(len([m for m in mail.outbox if m.to == [BUYER]]), 1)   # one welcome, not two

    def test_an_account_that_has_been_signed_in_to_is_not_opened_again(self):
        sub = self.paid()
        fresh = self.client_class()
        session = fresh.session
        session[views.ORDERS_KEY] = [sub.pk]
        session.save()
        self.returns(self.stripe.pages[-1], fresh)
        self.assertIsNone(self.signed_in(fresh))

    def test_somebody_elses_payment_does_not_open_an_account_that_holds_more(self):
        """The first buyer never came back from Stripe, so nobody has signed in yet; then a stranger pays with that address."""
        first = self.stripe.pay(self.old_page(), email="victim@example.com", typed="victimbrand")
        views._on_checkout(first.to_dict())
        stranger = self.client_class()
        second = self.old_page(stranger, plan="starter")
        page = self.pays(stranger, second, email="victim@example.com", typed="stranger")
        owner = AgencySubscription.objects.get(plan="rising").user
        self.assertEqual((AgencySubscription.objects.get(plan="starter").status, AgencySubscription.objects.get(plan="starter").user), ("active", owner))
        self.assertIsNone(self.signed_in(stranger))
        self.assertContains(page, ui("en")["success_sign_in"])
        self.assertEqual(stranger.get(reverse("growth:account")).status_code, 302)

    def test_nor_the_account_of_a_website_plan(self):
        webplans.on_paid({"id": "cs_web", "payment_status": "paid", "subscription": "sub_web", "customer": "cus_web", "metadata": {"plan": "dominance"},
                          "customer_details": {"email": "Owner@Example.com", "name": "Owner"}})
        self.paid("owner@example.com")
        self.assertIsNone(self.signed_in())

    def test_the_link_in_the_welcome_email_works_after_the_success_page_signed_the_buyer_in(self):
        self.paid()
        welcome = next(m for m in mail.outbox if m.to == [BUYER])
        path = re.search(r"https://[^/\s]+(/account/password/\S+)", welcome.body)[1]
        phone = self.client_class()                                  # the email is read on another device
        self.assertContains(phone.get(path), 'name="password"')
        self.assertEqual(phone.post(path, {"password": PASSWORD}).status_code, 302)
        self.assertTrue(User.objects.get().check_password(PASSWORD))
        self.assertTrue(Customer.objects.get().email_verified)       # the link came through their inbox
        again = self.client_class()
        self.assertNotContains(again.get(path), 'name="password"')   # once a password is chosen it is over
        self.assertEqual(again.post(path, {"password": "another-password-2"}).status_code, 200)
        self.assertTrue(User.objects.get().check_password(PASSWORD))

    def test_a_payment_ends_a_password_nobody_has_confirmed(self):
        user = User.objects.create_user(BUYER, BUYER, PASSWORD, last_login=timezone.now())
        Customer.objects.create(user=user, site="elsewhere.example")
        sub = self.paid()
        self.assertEqual((sub.user, sub.status), (user, "active"))
        self.assertIsNone(self.signed_in())                        # an account that was there before is not opened by a payment
        self.assertEqual(self.sign_in(client=self.client_class()).status_code, 400)
        self.assertIn("Choose a password for it", next(m for m in mail.outbox if m.to == [BUYER]).body)
        Customer.objects.filter(user=user).update(email_verified=True)
        self.assertEqual(self.sign_in(client=self.client_class()).status_code, 400)     # not even after somebody clicks "confirm" over there

    def test_a_confirmed_account_keeps_its_password(self):
        user = self.account(site="elsewhere.example")
        self.assertEqual(self.paid().user, user)
        self.assertEqual(self.sign_in(client=self.client_class()).status_code, 302)
        self.assertNotIn("Choose a password", next(m for m in mail.outbox if m.to == [BUYER]).body)

    def test_an_account_somebody_made_by_hand_is_not_opened_by_a_payment(self):
        user = User.objects.create_user(BUYER, BUYER, PASSWORD)    # never used, and no customer row
        sub = self.paid()
        self.assertEqual((sub.user, sub.user.customer.site), (user, ""))
        self.assertIsNone(self.signed_in())
        self.assertEqual(self.sign_in(client=self.client_class()).status_code, 400)


class Disputes(Shop):
    """A buyer's bank takes a payment back."""

    def dispute(self, subscription, customer="cus_test_1", **over):
        obj = {"id": "dp_1", "amount": 74900, "reason": "product_not_received", "status": "needs_response",
               "evidence_details": {"due_by": 1798900000}, **over}
        with mock.patch.object(billing, "stage_evidence", lambda *a: self.staged.append(a)), \
                mock.patch.object(billing, "dispute_subscription", lambda obj: (subscription, customer)):
            return self.event("charge.dispute.closed" if over else "charge.dispute.created", obj)

    def setUp(self):
        super().setUp()
        self.staged = []
        self.sub = self.bought()
        webplans.on_paid({"id": "cs_web", "payment_status": "paid", "subscription": "sub_web", "customer": "cus_test_1", "metadata": {"plan": "spark"},
                          "customer_details": {"email": BUYER, "name": "Buyer"}})
        AgencySubscription.objects.update(stripe_customer_id="cus_test_1")
        mail.outbox.clear()

    def test_on_a_package(self):
        self.assertEqual(self.dispute(self.sub.stripe_subscription_id).status_code, 200)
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
        self.user = User.objects.create_user(BUYER, BUYER, PASSWORD, last_login=timezone.now())

    def there(self, **more):
        """A package of the other site, paid by the same person, renewing within a day."""
        return AgencySubscription.every_site.create(**{
            "site": self.OTHER, "user": self.user, "email": BUYER, "handle": "their.brand", "location": "Worldwide", "plan": "starter",
            "platform": "instagram", "amount": "79.99", "status": "active", "started_at": timezone.now(), "stripe_subscription_id": "sub_there",
            "stripe_customer_id": "cus_there", "current_period_end": timezone.now() + timedelta(hours=20), **more})

    def signs_in(self, password=PASSWORD):
        visitor = self.client_class()
        self.sign_in(password=password, client=visitor)
        return visitor if self.signed_in(visitor) else None

    @override_settings(LINKSTERR_AGENCY_TOKEN="tok")
    def test_the_other_sites_packages_are_not_ours(self):
        Customer.objects.create(user=self.user)
        there = self.there()
        self.assertFalse(AgencySubscription.objects.exists())
        self.assertEqual(last_day.run(), 0)                       # that site mails its own customers
        self.assertEqual(self.client.get(reverse("growth:api_subscriptions"), HTTP_AUTHORIZATION="Bearer tok").json()["subscriptions"], [])
        views._on_checkout({"id": "cs_there", "mode": "subscription", "payment_status": "paid", "subscription": "sub_new", "client_reference_id": str(there.pk),
                            "metadata": {"subscription_id": str(there.pk), "platform": "instagram", "plan": "starter"}})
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
        self.sign_up()
        self.type_code()
        self.order()
        self.pays()
        sub = AgencySubscription.objects.get()
        self.assertEqual({sub.site, sub.user.customer.site, *sub.user.growth_activity.values_list("site", flat=True)}, {"sterrmarketing.com"})

    def test_an_event_the_other_site_has_noted_is_still_handled_here_and_once(self):
        Customer.objects.create(user=self.user, email_verified=True)
        self.member()
        self.order()
        page = self.stripe.pay(self.stripe.pages[-1])
        StripeEvent.objects.create(event_id="evt_1", type="checkout.session.completed")      # the same event at the other site
        said = [self.event("checkout.session.completed", page.to_dict(), number=1).content for _ in range(2)]
        self.assertEqual(said, [b"ok", b"duplicate"])
        self.assertEqual(AgencySubscription.objects.get().status, "active")

    def test_an_error_while_handling_is_never_taken_for_a_repeat(self):
        with mock.patch.dict(views.HANDLERS, {"invoice.paid": mock.Mock(side_effect=IntegrityError("a column we do not know"))}):
            with self.assertRaises(IntegrityError):                # a 500: Stripe sends it again
                self.event("invoice.paid", {}, number=2)
        self.assertFalse(StripeEvent.objects.exists())

    def test_an_account_of_the_other_site_opens_once_its_address_is_confirmed(self):
        self.assertIsNone(self.signs_in())                         # no customer row at all
        customer = Customer.objects.create(user=self.user, site=self.OTHER)
        self.assertIsNone(self.signs_in())                         # anybody could have typed that address there
        customer.email_verified = True
        customer.save()
        self.assertIsNotNone(self.signs_in())
        Customer.objects.filter(pk=customer.pk).update(site="sterrmarketing.com", email_verified=False)
        self.assertIsNotNone(self.signs_in())                      # made here, by a payment of before
        customer.delete()
        User.objects.filter(pk=self.user.pk).update(is_staff=True)
        self.assertIsNotNone(self.signs_in())                      # the team

    def test_the_emailed_link_confirms_it(self):
        Customer.objects.create(user=self.user, site=self.OTHER)
        self.post("growth:reset", {"email": BUYER, **self.form("reset")})
        link = re.search(r"https?://[^/]+(/\S+)", mail.outbox[0].body).group(1)
        self.client.post(link, {"password": "chosen-by-the-owner-1"})
        self.assertEqual(self.signed_in(), self.user)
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
        self.assertEqual(self.order()["Location"], purchase.account_path("signup", "en"))      # nor a payment page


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
        response = self.client.post(reverse("growth:order"), {"lang": "en", "plan": "rising", **pressed()})
        self.assertEqual((response.status_code, response["Location"]), (302, site.PATHS["contact"]["en"]))
        self.assertEqual(AgencySubscription.objects.count(), 0)


class Doors(TestCase):
    client_class = Browser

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


class BotCheck(Shop):
    """The package buttons, the sign-in and the password link against scripts (apps/core/guard.py)."""

    def test_a_bot_never_reaches_stripe(self):
        self.member()
        robots = [
            ({"fax": "+1 555 0100"}, {}),                                    # filled the trap
            ({}, {"HTTP_USER_AGENT": ""}),                                   # no browser
            ({}, {"HTTP_USER_AGENT": "python-requests/2.32"}),               # a program
            ({"stamp": "made-up"}, {}),                                      # a forged stamp
        ]
        for data, headers in robots:
            response = self.order(**data, **headers)
            self.assertEqual((response.status_code, response["Location"]), (302, site.START["en"]), data or headers)
        self.assertEqual((AgencySubscription.objects.count(), self.stripe.calls, self.web.used), (0, [], set()))

    def test_a_press_too_soon_or_from_a_page_left_open_is_asked_again(self):
        self.member()
        # "Too soon" is a page made a minute from now: a slow computer cannot turn it into a normal press.
        for data in ({"stamp": stamp_from(-60)}, {"stamp": ""}, {"stamp": stamp_from(4 * 24 * 3600)}):
            response = self.order(**data)
            self.assertEqual(response["Location"], site.START["en"] + "?error=again")
        self.assertEqual((AgencySubscription.objects.count(), self.stripe.calls), (0, []))
        self.assertContains(self.client.get(site.START["en"] + "?error=again"), escape(ui("en")["err_again"]))
        self.assertEqual(self.order()["Location"], self.stripe.pages[-1].url)   # the next real press goes through

    def test_the_limit_holds_whatever_address_a_bot_claims(self):
        for n in range(limits.PRESSES_AN_HOUR):
            # Cloudflare says who is asking; the visitor's own X-Forwarded-For changes nothing
            self.assertEqual(self.order(HTTP_CF_CONNECTING_IP="203.0.113.7", HTTP_X_FORWARDED_FOR=f"10.0.0.{n}").status_code, 303)
        blocked = self.order(HTTP_CF_CONNECTING_IP="203.0.113.7", HTTP_X_FORWARDED_FOR="10.9.9.9")
        self.assertEqual(blocked["Location"], site.START["en"] + "?error=rate")
        self.assertEqual(self.order_plan(HTTP_CF_CONNECTING_IP="203.0.113.7")["Location"], "/websites/?error=rate#plans")     # one count for both kinds
        self.assertEqual(self.order(HTTP_CF_CONNECTING_IP="198.51.100.4").status_code, 303)  # someone else still buys

    def test_without_the_page_s_script_the_limit_is_lower(self):
        for _ in range(limits.PRESSES_WITHOUT_SCRIPT):
            self.assertEqual(self.order(touch="").status_code, 303)
        self.assertEqual(self.order(touch="")["Location"], site.START["en"] + "?error=rate")

    def test_sign_in_attempts_on_one_email_are_limited_from_any_address(self):
        self.account("owner@example.com")
        for n in range(limits.SIGN_INS_PER_EMAIL_AN_HOUR):
            response = self.sign_in("owner@example.com", "wrong-password", HTTP_CF_CONNECTING_IP=f"198.51.100.{n}")
            self.assertContains(response, escape(ui("en")["login_error"]), status_code=400)
        response = self.sign_in("owner@example.com", HTTP_CF_CONNECTING_IP="192.0.2.50")
        self.assertSays(response, "err_rate", status_code=400)

    def test_a_sign_in_without_the_page_s_stamp_or_token_is_asked_again(self):
        self.account("owner@example.com")
        for missing in ("stamp", "cf-turnstile-response"):
            response = self.sign_in("owner@example.com", **{missing: ""})
            self.assertContains(response, escape(ui("en")["err_again"]), status_code=400)
        self.assertEqual(self.sign_in("owner@example.com").status_code, 302)

    def test_while_cloudflare_does_not_answer_customers_still_sign_in_and_reset_and_nobody_buys(self):
        self.account("owner@example.com")
        self.web.down = True
        with self.assertLogs("apps.core.turnstile", "WARNING"):
            self.assertEqual(self.sign_in("owner@example.com").status_code, 302)
            self.assertContains(self.post("growth:reset", {"email": "owner@example.com", **self.form("reset")}, self.client_class()), escape(ui("en")["reset_sent"]))
            self.assertEqual(len(mail.outbox), 1)
            self.assertEqual(self.order()["Location"], purchase.start_path("en", error="later"))
        self.assertSays(self.client.get(purchase.start_path("en", error="later")), "err_later")
        self.assertEqual(self.stripe.calls, [])

    def test_reset_emails_to_one_account_are_limited_and_bots_get_none(self):
        self.account("owner@example.com")
        trapped = self.post("growth:reset", {"email": "owner@example.com", **self.form("reset"), "fax": "1"})
        self.assertContains(trapped, escape(ui("en")["reset_sent"]))           # the same answer, and no email
        self.assertEqual(len(mail.outbox), 0)
        for n in range(limits.PASSWORD_LINKS_PER_EMAIL_AN_HOUR + 2):
            self.post("growth:reset", {"email": "owner@example.com", **self.form("reset")}, HTTP_CF_CONNECTING_IP=f"198.51.100.{n}")
        self.assertEqual(len(mail.outbox), limits.PASSWORD_LINKS_PER_EMAIL_AN_HOUR)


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
