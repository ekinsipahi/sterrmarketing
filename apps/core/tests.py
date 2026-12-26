"""The bot check's parts (apps/core/guard.py, apps/core/turnstile.py) and the visitor's address behind Cloudflare."""
import os
from io import StringIO
from unittest import mock

import requests
from django.apps import apps
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import CommandError, call_command
from django.db.migrations import Migration
from django.db.migrations.loader import MigrationLoader
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from apps.growth import billing
from apps.pages import site

from . import guard, tables, turnstile
from .net import client_ip
from .testing import BROWSER, pressed, stamp_from

# Cloudflare's test keys: this site key always passes, and so does this secret (no request leaves in the tests).
KEYS = {"TURNSTILE_SITE_KEY": "1x00000000000000000000AA", "TURNSTILE_SECRET_KEY": "1x0000000000000000000000000000000AA"}
TOKEN = "XXXX.DUMMY.TOKEN.XXXX"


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

    def test_what_is_not_an_address_is_ignored(self):
        self.assertEqual(self.ip(HTTP_CF_CONNECTING_IP="<script>", REMOTE_ADDR="192.0.2.1"), "192.0.2.1")
        self.assertEqual(self.ip(HTTP_CF_CONNECTING_IP="2001:db8::1"), "2001:db8::1")


class Check(SimpleTestCase):
    def verdict(self, data, agent=BROWSER, fast=1.0):
        return guard.check(RequestFactory().post("/", data, HTTP_USER_AGENT=agent), fast=fast)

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


@override_settings(**KEYS)
class Turnstile(SimpleTestCase):
    def verdict(self, token=TOKEN, **data):
        data = {**pressed(), **({turnstile.FIELD: token} if token is not None else {}), **data}
        return guard.check(RequestFactory().post("/", data, HTTP_USER_AGENT=BROWSER, HTTP_CF_CONNECTING_IP="203.0.113.7"))

    def test_a_token_cloudflare_accepts(self):
        with cloudflare_says(success=True) as post:
            self.assertEqual(self.verdict(), guard.OK)
        self.assertEqual(post.call_args.args[0], turnstile.VERIFY_URL)
        sent = post.call_args.kwargs
        self.assertEqual((sent["data"]["secret"], sent["data"]["response"]), (KEYS["TURNSTILE_SECRET_KEY"], TOKEN))
        self.assertEqual(sent["data"]["remoteip"], "203.0.113.7")    # the address Cloudflare saw, not one claimed
        self.assertEqual(sent["timeout"], turnstile.TIMEOUT)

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

    def test_an_outage_or_our_own_mistake_never_stops_a_buyer(self):
        with self.assertLogs("apps.core.turnstile", "WARNING"):
            with mock.patch.object(turnstile.requests, "post", side_effect=requests.ConnectionError):
                self.assertEqual(self.verdict(), guard.OK)
            with mock.patch.object(turnstile.requests, "post", return_value=mock.Mock(json=mock.Mock(side_effect=ValueError))):
                self.assertEqual(self.verdict(), guard.OK)                              # an answer that isn't JSON
            with cloudflare_says(success=False, **{"error-codes": ["invalid-input-secret"]}):
                self.assertEqual(self.verdict(), guard.OK)                              # a wrong secret is ours to fix


class TurnstileOnThePage(TestCase):
    def html(self, path):
        with mock.patch.object(billing, "enabled", lambda: True):
            return self.client.get(path, HTTP_USER_AGENT=BROWSER).content.decode()

    def test_with_the_keys_the_widget_runs_and_every_checked_form_carries_its_token(self):
        with override_settings(**KEYS):
            # a page with the package buttons (the home page has no form: it is about local businesses)
            buy, login, password = (self.html(p) for p in (site.PATHS["promotion"]["en"], reverse("growth:login"),
                                                            reverse("growth:reset")))
        self.assertIn(f'data-turnstile="{KEYS["TURNSTILE_SITE_KEY"]}"', buy)
        self.assertIn("data-ts-widget", buy)
        self.assertNotIn(KEYS["TURNSTILE_SECRET_KEY"], buy)
        for html in (buy, login, password):
            self.assertIn(f'name="{turnstile.FIELD}"', html)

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
        for asked, expected in (("", ["migrate"]), ("False", ["migrate"]), ("True", ["migrate", "setup_stripe"])):
            with mock.patch.dict(os.environ, {"SETUP_STRIPE": asked}), mock.patch("apps.core.management.commands.on_deploy.call_command") as called:
                call_command("on_deploy", stdout=StringIO())
            self.assertEqual([c.args[0] for c in called.call_args_list], expected)

    def test_no_second_administrator_on_the_shared_accounts(self):
        name = {"DJANGO_SUPERUSER_USERNAME": "boss", "DJANGO_SUPERUSER_PASSWORD": "a-long-password-1"}
        with mock.patch.dict(os.environ, name):
            with override_settings(SHARED_TABLES=True):
                call_command("ensure_superuser", stdout=StringIO())
            self.assertFalse(get_user_model().objects.exists())
            call_command("ensure_superuser", stdout=StringIO())          # at home the site has accounts of its own
        self.assertTrue(get_user_model().objects.get().is_superuser)
