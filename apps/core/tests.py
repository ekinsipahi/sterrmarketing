"""The bot check's parts (apps/core/guard.py, apps/core/turnstile.py) and the visitor's address behind Cloudflare."""
import os
import re
import runpy
import sys
from datetime import timedelta
from io import StringIO
from unittest import mock

import requests
from django.apps import apps
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.sessions.models import Session
from django.core import mail
from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.db.migrations import Migration
from django.db.migrations.loader import MigrationLoader
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from apps.growth import billing
from apps.pages import site

from . import guard, tables, turnstile
from .net import client_ip, visitor
from .testing import BROWSER, pressed, stamp_from

# Keys as the live site has them, and Cloudflare's public test keys (no request leaves in the tests).
KEYS = {"TURNSTILE_SITE_KEY": "0x-site-key", "TURNSTILE_SECRET_KEY": "0x-secret-key"}
TEST_KEYS = {"TURNSTILE_SITE_KEY": "1x00000000000000000000AA", "TURNSTILE_SECRET_KEY": "1x0000000000000000000000000000000AA"}
TOKEN = "XXXX.DUMMY.TOKEN.XXXX"
HERE = {"hostname": "sterrmarketing.com", "action": turnstile.BUY}


def cloudflare_says(**answer):
    """Cloudflare's siteverify answering `answer`."""
    return mock.patch.object(turnstile.requests, "post", return_value=mock.Mock(json=lambda: answer))


class Address(SimpleTestCase):
    def ip(self, **meta):
        return client_ip(RequestFactory().get("/", **meta))

    def test_cloudflare_s_header_wins_over_what_the_visitor_claims(self):
        self.assertEqual(self.ip(HTTP_CF_CONNECTING_IP="203.0.113.7", HTTP_X_FORWARDED_FOR="10.0.0.1, 198.51.100.1"), "203.0.113.7")
        self.assertEqual(self.ip(HTTP_TRUE_CLIENT_IP="203.0.113.8", HTTP_X_FORWARDED_FOR="10.0.0.1"), "203.0.113.8")

    def test_without_cloudflare_the_forwarded_address_then_the_connection(self):
        self.assertEqual(self.ip(HTTP_X_FORWARDED_FOR="198.51.100.1, 10.0.0.1"), "198.51.100.1")
        self.assertEqual(self.ip(REMOTE_ADDR="192.0.2.1"), "192.0.2.1")

    def test_a_limit_counts_a_connection_not_each_of_its_addresses(self):
        """Whoever has one IPv6 line has 2^64 addresses on it and could show another one at every press."""
        def counted(address):
            return visitor(RequestFactory().get("/", HTTP_CF_CONNECTING_IP=address))

        self.assertEqual(counted("203.0.113.7"), "203.0.113.7")
        self.assertEqual({counted("2001:db8:1:2::1"), counted("2001:db8:1:2:ffff::9")}, {"2001:db8:1:2::/64"})
        self.assertNotEqual(counted("2001:db8:1:3::1"), counted("2001:db8:1:2::1"))
        self.assertEqual(counted("::ffff:203.0.113.7"), "203.0.113.7")
        self.assertEqual(visitor(RequestFactory().get("/", REMOTE_ADDR="")), "0.0.0.0")         # no address at all: one for all of them

    def test_what_is_not_an_address_is_ignored(self):
        self.assertEqual(self.ip(HTTP_CF_CONNECTING_IP="<script>", REMOTE_ADDR="192.0.2.1"), "192.0.2.1")
        self.assertEqual(self.ip(HTTP_CF_CONNECTING_IP="2001:db8::1"), "2001:db8::1")


class Check(SimpleTestCase):
    def verdict(self, data, agent=BROWSER, fast=1.0):
        return guard.check(RequestFactory().post("/", data, HTTP_USER_AGENT=agent), turnstile.LOGIN, fast=fast)

    def test_a_person_s_press(self):
        self.assertEqual(self.verdict(pressed()), guard.OK)
        self.assertEqual(self.verdict(pressed(touch="")), guard.OK)    # no script ran: still a person, under a lower limit

    def test_bots(self):
        self.assertEqual(self.verdict({**pressed(), "fax": "x"}), guard.BOT)
        self.assertEqual(self.verdict(pressed(), agent=""), guard.BOT)
        self.assertEqual(self.verdict(pressed(), agent="curl/8.5.0"), guard.BOT)
        self.assertEqual(self.verdict({"stamp": "eyJ0IjoxfQ:1abc:forged", "touch": "1"}), guard.BOT)

    def test_asked_again(self):
        self.assertEqual(self.verdict({"touch": "1"}), guard.AGAIN)                           # no stamp
        self.assertEqual(self.verdict(pressed(seconds_ago=0.3)), guard.AGAIN)                 # sooner than a person
        self.assertEqual(self.verdict(pressed(seconds_ago=0.3), fast=0.1), guard.OK)
        self.assertEqual(self.verdict(pressed(seconds_ago=guard.MAX_AGE + 60)), guard.AGAIN)  # a tab left open for days

    def test_a_stamp_is_signed_with_the_site_s_secret(self):
        self.assertEqual(self.verdict({"stamp": stamp_from(5)[:-2] + "xx", "touch": "1"}), guard.BOT)

    def test_without_turnstile_keys_cloudflare_is_never_asked(self):
        with mock.patch.object(turnstile.requests, "post", side_effect=AssertionError("must not be called")):
            self.assertEqual(self.verdict(pressed()), guard.OK)


@override_settings(SITE_URL="https://sterrmarketing.com", **KEYS)
class Turnstile(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def verdict(self, token=TOKEN, action=turnstile.BUY, strict=True, **data):
        data = {**pressed(), **({turnstile.FIELD: token} if token is not None else {}), **data}
        request = RequestFactory().post("/", data, HTTP_USER_AGENT=BROWSER, HTTP_CF_CONNECTING_IP="203.0.113.7")
        return guard.check(request, action, strict=strict)

    def test_a_token_cloudflare_accepts(self):
        with cloudflare_says(success=True, **HERE) as post:
            self.assertEqual(self.verdict(), guard.OK)
        self.assertEqual(post.call_args.args[0], turnstile.VERIFY_URL)
        sent = post.call_args.kwargs
        self.assertEqual((sent["data"]["secret"], sent["data"]["response"]), (KEYS["TURNSTILE_SECRET_KEY"], TOKEN))
        self.assertEqual(sent["data"]["remoteip"], "203.0.113.7")    # the address Cloudflare saw, not one claimed
        self.assertEqual(sent["timeout"], turnstile.TIMEOUT)

    def test_a_token_from_another_site_or_for_another_form_is_not_good(self):
        """A script can collect tokens where the check is easy, on a page of its own or on our contact page."""
        for answer in ({"hostname": "elsewhere.example"}, {"hostname": ""}, {"hostname": None}, {"action": turnstile.CONTACT}, {"action": ""}, {"action": None}):
            for strict in (True, False):
                with cloudflare_says(success=True, **{**HERE, **answer}):
                    self.assertEqual(self.verdict(strict=strict), guard.AGAIN, answer)
        with cloudflare_says(success=True):                                             # says neither
            self.assertEqual(self.verdict(), guard.AGAIN)
        for action in (turnstile.SIGNUP, turnstile.CODE, turnstile.LOGIN, turnstile.RESET, turnstile.CONTACT):
            with cloudflare_says(success=True, **{**HERE, "action": action}):
                self.assertEqual((self.verdict(action=action), self.verdict()), (guard.OK, guard.AGAIN))

    def test_no_token_or_one_cloudflare_refuses_is_asked_again(self):
        with cloudflare_says(success=False, **{"error-codes": ["invalid-input-response"]}) as post:
            self.assertEqual(self.verdict(token=None), guard.AGAIN)                     # no script ran, or it hadn't finished
            self.assertEqual(self.verdict("x" * (turnstile.MAX_TOKEN + 1)), guard.AGAIN)
            post.assert_not_called()                                                    # nothing worth asking about
            self.assertEqual(self.verdict(), guard.AGAIN)
        with cloudflare_says(success=False, **{"error-codes": ["timeout-or-duplicate"]}):
            self.assertEqual(self.verdict(), guard.AGAIN)                               # used twice, or too old

    def test_a_bot_is_dropped_before_cloudflare_is_asked(self):
        with mock.patch.object(turnstile.requests, "post", side_effect=AssertionError("must not be called")):
            self.assertEqual(self.verdict(fax="x"), guard.BOT)
            self.assertEqual(self.verdict(stamp=""), guard.AGAIN)

    def test_while_cloudflare_cannot_be_asked_nobody_gets_nearer_to_a_payment(self):
        """And whoever signs in, resets a password or writes to us goes on under our own checks."""
        troubles = (mock.patch.object(turnstile.requests, "post", side_effect=requests.ConnectionError),
                    mock.patch.object(turnstile.requests, "post", side_effect=requests.Timeout),
                    mock.patch.object(turnstile.requests, "post", return_value=mock.Mock(json=mock.Mock(side_effect=ValueError))),     # not JSON
                    mock.patch.object(turnstile.requests, "post", return_value=mock.Mock(json=lambda: ["?"])),
                    cloudflare_says(success=False, **{"error-codes": ["invalid-input-secret"]}),            # a wrong secret is ours to fix
                    cloudflare_says(success=False, **{"error-codes": ["internal-error"]}))
        for trouble in troubles:
            with self.assertLogs("apps.core.turnstile", "WARNING"), trouble:
                self.assertEqual((self.verdict(strict=True), self.verdict(strict=False)), (guard.LATER, guard.OK))

    @override_settings(LEAD_NOTIFY_EMAILS=["team@example.com"], GROWTH_NOTIFY_EMAILS=[])
    def test_the_team_hears_that_nobody_can_pay(self):
        """At the first press when our secret is wrong; at the third when Cloudflare is slow, which mostly passes by itself."""
        silent = mock.patch.object(turnstile.requests, "post", side_effect=requests.Timeout)
        wrong = cloudflare_says(success=False, **{"error-codes": ["invalid-input-secret"]})
        with self.assertLogs("apps.core.turnstile", "WARNING"):
            with silent:
                for told in (0, 0, 1, 1, 1):
                    self.verdict(strict=False)              # a sign-in goes on, so it counts for nothing
                    self.verdict()
                    self.assertEqual(len(mail.outbox), told)
            with wrong:
                for _ in range(3):
                    self.verdict()
        self.assertEqual([m.to for m in mail.outbox], [["team@example.com"]] * 2)
        self.assertNotIn("TURNSTILE_SECRET_KEY", mail.outbox[0].body)
        self.assertIn("TURNSTILE_SECRET_KEY", mail.outbox[1].body)
        self.assertNotIn(KEYS["TURNSTILE_SECRET_KEY"], mail.outbox[1].body)

    @override_settings(**TEST_KEYS)
    def test_cloudflares_test_keys_answer_for_no_site_and_no_form(self):
        with cloudflare_says(success=True, hostname="example.com"):
            self.assertEqual(self.verdict(), guard.OK)


class WithoutKeys(TestCase):
    """The live site without both Turnstile keys takes no payment, whatever else is set."""
    LIVE = {"ON_A_COMPUTER": False, "TESTING": False, "GROWTH_PAYMENTS": True, "STRIPE_SECRET_KEY": "sk", "STRIPE_WEBHOOK_SECRET": "whsec"}
    NONE = {"TURNSTILE_SITE_KEY": "", "TURNSTILE_SECRET_KEY": ""}

    def setUp(self):
        cache.clear()

    def test_which_keys_open_the_payment(self):
        both = ["TURNSTILE_SITE_KEY", "TURNSTILE_SECRET_KEY"]
        for keys, missing in ((KEYS, []), (self.NONE, both), ({**KEYS, "TURNSTILE_SECRET_KEY": ""}, both[1:]), ({**KEYS, "TURNSTILE_SITE_KEY": ""}, both[:1]),
                              (TEST_KEYS, both)):          # Cloudflare's test keys let everybody through
            with override_settings(**self.LIVE, **keys), mock.patch.object(turnstile.logger, "error") as said:
                self.assertEqual((turnstile.missing(), billing.enabled()), (missing, not missing), keys)
                self.assertEqual([name in turnstile.say_what_is_missing() for name in both], [name in missing for name in both])
                self.assertEqual(said.call_count, 1 if missing else 0)
                billing.enabled()
                self.assertEqual(said.call_count, 1 if missing else 0)              # once an hour, not at every page
            cache.clear()
        for at_home in ({"ON_A_COMPUTER": True}, {"TESTING": True}):
            with override_settings(**{**self.LIVE, **self.NONE, **at_home}):
                self.assertEqual((billing.enabled(), turnstile.say_what_is_missing()), (True, ""))

    @override_settings(**LIVE, **NONE)
    def test_the_buttons_behave_as_with_payments_off(self):
        with self.assertLogs("apps.core.turnstile", "ERROR") as said:
            for path in (site.START["en"], site.PATHS["promotion"]["tr"], site.PATHS["websites"]["en"]):
                html = self.client.get(path, HTTP_USER_AGENT=BROWSER).content.decode()
                self.assertNotIn(f'action="{reverse("growth:order")}"', html)
                self.assertNotIn(f'action="{reverse("pages:plan_checkout")}"', html)
            with mock.patch.object(billing, "_client", side_effect=AssertionError("Stripe must not be asked")):
                for name, plan, to in (("growth:order", "rising", site.PATHS["contact"]["en"]), ("pages:plan_checkout", "spark", site.contact_url("en", "spark"))):
                    answer = self.client.post(reverse(name), {"lang": "en", "plan": plan, **pressed()}, HTTP_USER_AGENT=BROWSER)
                    self.assertEqual(answer["Location"], to)
        self.assertEqual(len(said.output), 1)
        self.assertIn("TURNSTILE_SITE_KEY and TURNSTILE_SECRET_KEY are missing", said.output[0])
        self.assertNotIn("choice", self.client.session)

    @override_settings(**LIVE, **NONE)
    def test_nobody_opens_an_account_by_email_and_customers_still_sign_in(self):
        with self.assertLogs("apps.core.turnstile", "ERROR"):
            data = {"lang": "en", "email": "a@example.com", "password": "a-long-password-1", **pressed()}
            answer = self.client.post(reverse("growth:signup"), data, HTTP_USER_AGENT=BROWSER)
            self.assertEqual(answer.status_code, 400)
        self.assertNotIn("confirming", self.client.session)
        get_user_model().objects.create_superuser("a@example.com", "a@example.com", "a-long-password-1")
        self.assertEqual(self.client.post(reverse("growth:login"), data, HTTP_USER_AGENT=BROWSER).status_code, 302)

    def test_the_deploy_says_it_loudly_and_names_both(self):
        def said(**change):
            out = StringIO()
            with override_settings(**{**self.LIVE, **change}), mock.patch("apps.core.management.commands.on_deploy.call_command"):
                call_command("on_deploy", stdout=out)
            return out.getvalue()

        loud = said(**self.NONE)
        for words in ("!" * 50, "NO PAYMENTS", "TURNSTILE_SITE_KEY and TURNSTILE_SECRET_KEY are missing"):
            self.assertIn(words, loud)
        self.assertIn("NO PAYMENTS: TURNSTILE_SECRET_KEY is missing", said(TURNSTILE_SITE_KEY="0x-site-key", TURNSTILE_SECRET_KEY=""))
        self.assertNotIn("NO PAYMENTS", said(**KEYS))
        self.assertNotIn("0x-secret-key", said(TURNSTILE_SITE_KEY="", TURNSTILE_SECRET_KEY="0x-secret-key"))
        self.assertIn("VERIFY_EMAIL is off", said(VERIFY_EMAIL=False, **KEYS))
        self.assertNotIn("VERIFY_EMAIL", said(**KEYS))

    def settings_with(self, **environment):
        """config/settings.py as it comes out with this environment."""
        empty = {"RENDER": "", "DATABASE_URL": "", "DB_HOST": "", "TURNSTILE_SITE_KEY": "", "TURNSTILE_SECRET_KEY": "", "STRIPE_3DS": "any"}
        with mock.patch.dict(os.environ, {**empty, **environment}), mock.patch.object(sys, "argv", ["manage.py", "runserver"]):
            return runpy.run_path(str(settings.BASE_DIR / "config" / "settings.py"))

    def test_a_computer_only_takes_cloudflares_test_keys(self):
        """The live keys work on the site's own address alone: with them no form would go through at home."""
        for debug, keys, taken in (("True", KEYS, self.NONE), ("True", TEST_KEYS, TEST_KEYS), ("False", KEYS, KEYS)):
            found = self.settings_with(DEBUG=debug, SECRET_KEY="a-long-random-text", **keys)
            self.assertEqual({name: found[name] for name in KEYS}, taken, debug)

    def test_keys_pasted_with_a_slip(self):
        """The site key stands in every page, the secret must not."""
        site_key, secret = "0x4AAAAAAA-site-key-24ch", "0x4AAAAAAA-secret-key-of-35-letters"
        for pasted, taken in (((site_key, secret), (site_key, secret)), ((secret, site_key), (site_key, secret)), ((f'"{site_key}"', f" '{secret}'\n"), (site_key, secret)),
                              ((secret, secret), ("", secret)), ((site_key, site_key), ("", site_key)), ((secret, ""), (secret, "")), (("", secret), ("", secret))):
            found = self.settings_with(DEBUG="False", SECRET_KEY="a-long-random-text", TURNSTILE_SITE_KEY=pasted[0], TURNSTILE_SECRET_KEY=pasted[1])
            self.assertEqual((found["TURNSTILE_SITE_KEY"], found["TURNSTILE_SECRET_KEY"]), taken, pasted)

    def test_debug_on_the_live_site_opens_nothing(self):
        """Somebody switches DEBUG on at Render to look for a fault: the check in front of the payment stays."""
        live = {"RENDER": "true", "SECRET_KEY": "a-long-random-text", "DATABASE_URL": "sqlite:///:memory:"}
        for keys in (KEYS, self.NONE):
            found = self.settings_with(DEBUG="True", **live, **keys)
            self.assertEqual((found["DEBUG"], found["ON_A_COMPUTER"], {name: found[name] for name in KEYS}), (True, False, keys))
        self.assertTrue(self.settings_with(DEBUG="True")["ON_A_COMPUTER"])
        self.assertFalse(self.settings_with(DEBUG="False", SECRET_KEY="a-long-random-text")["ON_A_COMPUTER"])

    def test_3_d_secure_can_be_set_and_never_to_nonsense(self):
        for value, taken in (("any", "any"), ("automatic", "automatic"), ("Challenge ", "challenge"), ("off", "any"), ("", "any")):
            self.assertEqual(self.settings_with(DEBUG="True", STRIPE_3DS=value)["STRIPE_3DS"], taken, value)
        self.assertTrue(self.settings_with(DEBUG="True")["VERIFY_EMAIL"])


class TurnstileOnThePage(TestCase):
    def html(self, path):
        with mock.patch.object(billing, "enabled", lambda: True):
            return self.client.get(path, HTTP_USER_AGENT=BROWSER).content.decode()

    def test_with_the_keys_the_widget_runs_and_every_checked_form_carries_its_token(self):
        # a page with the package buttons, one with a website plan's (the home page has no form: it is about local businesses)
        pages = {turnstile.BUY: (site.PATHS["promotion"]["en"], site.PATHS["websites"]["en"], site.START["tr"]), turnstile.SIGNUP: (reverse("growth:signup"),),
                 turnstile.LOGIN: (reverse("growth:login"),), turnstile.RESET: (reverse("growth:reset"),), turnstile.CONTACT: (site.PATHS["contact"]["tr"],)}
        with override_settings(**KEYS):
            for action, paths in pages.items():
                for path in paths:
                    html = self.html(path)
                    self.assertIn(f'data-turnstile="{KEYS["TURNSTILE_SITE_KEY"]}"', html, path)
                    self.assertIn("data-ts-widget", html, path)
                    # who can't get the check to run finds the way to a person in the box that says so
                    self.assertRegex(html, r'<a class="ts__help" href="https://wa\.me/\d+')
                    self.assertNotIn(KEYS["TURNSTILE_SECRET_KEY"], html, path)
                    self.assertGreater(html.count(f'name="{turnstile.FIELD}"'), 0, path)
                    # one widget for the page: every form of it says the same thing it is for
                    self.assertEqual(html.count(f'name="{turnstile.FIELD}" value="" data-action="{action}"'), html.count(f'name="{turnstile.FIELD}"'), path)

    def test_signup_and_login_show_the_check_in_the_form(self):
        with override_settings(**KEYS):
            for name, seen in (("signup", 1), ("login", 1), ("reset", 0)):
                html = self.html(reverse(f"growth:{name}"))
                self.assertEqual(html.count("data-ts-slot"), seen, name)
                if seen:   # above the button, inside the form that carries the token
                    form = re.search(r'<form class="desk".*?</form>', html, re.S).group(0)
                    self.assertLess(form.index("data-ts-slot"), form.index('class="btn btn--buy'), name)

    def test_without_the_keys_none_of_it_is_on_the_page(self):
        for path in (site.PATHS["home"]["en"], site.PATHS["promotion"]["en"], reverse("growth:login")):
            html = self.html(path)
            self.assertNotIn("data-turnstile", html)
            self.assertNotIn(turnstile.FIELD, html)
            self.assertNotIn("data-ts", html)


class Tally(SimpleTestCase):
    def setUp(self):
        cache.clear()

    def test_counts_within_the_window(self):
        self.assertEqual(guard.count("k"), 0)
        self.assertEqual([guard.tally("k") for _ in range(3)], [1, 2, 3])
        self.assertEqual(guard.count("k"), 3)
        self.assertEqual(guard.tally("other"), 1)

    def test_one_can_be_given_back(self):
        for _ in range(3):
            guard.tally("k")
        guard.untally("k")
        self.assertEqual((guard.count("k"), guard.tally("k")), (2, 3))
        guard.untally("never-counted")
        self.assertEqual(guard.count("never-counted"), 0)


class SharedTables(TestCase):
    """The accounts and packages stand in tables of another project on the same database (tables.py): we look, never change."""

    def database(self, leave_out=(), extra=()):
        rows = [(m._meta.db_table, f.column, False) for m in apps.get_models(include_auto_created=True) if m._meta.app_label != "pages"
                for f in m._meta.concrete_fields if f"{m._meta.db_table}.{f.column}" not in leave_out and m._meta.db_table not in leave_out]
        connection = mock.MagicMock()
        connection.cursor.return_value.__enter__.return_value.fetchall.return_value = rows + list(extra)
        return connection

    def test_what_does_not_fit_is_named(self):
        self.assertEqual(tables.problems(self.database(extra=[("growth_customer", "may_be_empty", False), ("their_own_table", "x", True)])), [])
        self.assertEqual(tables.problems(self.database(leave_out=("growth_customer.site",))), ["growth_customer has no column site"])
        self.assertEqual(tables.problems(self.database(leave_out=("growth_dispute",))), ["the table growth_dispute is not there"])
        self.assertEqual(tables.problems(self.database(extra=[("auth_user", "shoe_size", True)])),
                         ["auth_user.shoe_size must be filled in and this site does not know it"])

    def migrate(self, problems=(), plan=None):
        out = StringIO()
        with override_settings(SHARED_TABLES=True), mock.patch.object(tables, "problems", return_value=list(problems)), \
                mock.patch("django.core.management.commands.migrate.Command.handle") as really:
            if plan is None:
                call_command("migrate", interactive=False, stdout=out)
            else:
                with mock.patch("apps.core.management.commands.migrate.MigrationExecutor.migration_plan", return_value=plan):
                    call_command("migrate", interactive=False, stdout=out)
        return [call.kwargs["app_label"] for call in really.call_args_list]

    def test_migrate_makes_this_sites_own_tables_and_nothing_else(self):
        self.assertEqual(self.migrate(), ["pages"])
        with self.assertRaisesMessage(CommandError, "growth_customer has no column site. Nothing was changed"):
            self.migrate(["growth_customer has no column site"])
        with self.assertRaisesMessage(CommandError, "would change shared tables: growth.0009_x. Nothing was changed"):
            self.migrate(plan=[(Migration("0009_x", "growth"), False), (Migration("0001_initial", "pages"), False)])

    def test_our_own_migrations_need_none_of_the_shared_ones(self):
        """A migration of `pages` that depends on one of `growth` would pull it onto the shared tables."""
        needed = {key[0] for name, migration in MigrationLoader(None).disk_migrations.items() if name[0] in tables.OWN_APPS for key in migration.dependencies}
        self.assertLessEqual(needed, set(tables.OWN_APPS))

    def test_a_deploy_sets_up_stripe_only_when_asked(self):
        always = ["migrate", "clearsessions"]
        for asked, expected in (("", always), ("False", always), ("True", [*always, "setup_stripe"])):
            with mock.patch.dict(os.environ, {"SETUP_STRIPE": asked}), mock.patch("apps.core.management.commands.on_deploy.call_command") as called:
                call_command("on_deploy", stdout=StringIO())
            self.assertEqual([c.args[0] for c in called.call_args_list], expected)

    def test_a_deploy_deletes_the_sessions_that_ran_out_and_no_others(self):
        for name, days in (("over", -1), ("running", 1)):
            Session.objects.create(session_key=name, session_data="", expire_date=timezone.now() + timedelta(days=days))
        call_command("on_deploy", stdout=StringIO())
        self.assertEqual([s.session_key for s in Session.objects.all()], ["running"])
        out = StringIO()
        with mock.patch("django.contrib.sessions.management.commands.clearsessions.Command.handle", side_effect=OSError("no answer")):
            call_command("on_deploy", stdout=out)                       # it goes live all the same
        self.assertIn("Old sessions were not deleted: no answer", out.getvalue())

    def test_no_second_administrator_on_the_shared_accounts(self):
        name = {"DJANGO_SUPERUSER_USERNAME": "boss", "DJANGO_SUPERUSER_PASSWORD": "a-long-password-1"}
        with mock.patch.dict(os.environ, name):
            with override_settings(SHARED_TABLES=True):
                call_command("ensure_superuser", stdout=StringIO())
            self.assertFalse(get_user_model().objects.exists())
            call_command("ensure_superuser", stdout=StringIO())          # at home the site has accounts of its own
        self.assertTrue(get_user_model().objects.get().is_superuser)
