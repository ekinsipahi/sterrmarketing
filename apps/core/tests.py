"""The bot check's parts (apps/core/guard.py, apps/core/turnstile.py) and the visitor's address behind Cloudflare."""
from unittest import mock

import requests
from django.conf import settings
from django.core.cache import cache
from django.core.exceptions import ImproperlyConfigured
from django.test import RequestFactory, SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from apps.growth import billing
from apps.pages import site

from . import guard, turnstile
from .net import client_ip
from .own_schema import only_our_schema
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


class OwnSchemaTests(SimpleTestCase):
    """The database may be shared, the tables never: without our own schema nothing runs."""

    def connected_to(self, schemas, vendor="postgresql"):
        connection = mock.MagicMock(vendor=vendor)
        connection.cursor.return_value.__enter__.return_value.fetchone.return_value = (schemas,)
        return connection

    def test_our_own_schema_is_let_through(self):
        connection = self.connected_to(settings.DB_SCHEMA)
        only_our_schema(connection)
        connection.close.assert_not_called()

    def test_every_other_place_is_refused(self):
        for schemas in ("public", "public,extensions", f"{settings.DB_SCHEMA},public", f"public,{settings.DB_SCHEMA}", "", None):
            connection = self.connected_to(schemas)
            with self.subTest(schemas), self.assertRaisesMessage(ImproperlyConfigured, "Nothing was touched"):
                only_our_schema(connection)
            connection.close.assert_called_once()

    def test_sqlite_has_no_schemas(self):
        connection = self.connected_to("public", vendor="sqlite")
        only_our_schema(connection)
        connection.cursor.assert_not_called()

    def test_the_sql_for_the_owner_names_the_same_schema(self):
        sql = (settings.BASE_DIR / "deploy" / "shared-database.sql").read_text(encoding="utf-8")
        for line in (f"create schema {settings.DB_SCHEMA} authorization {settings.DB_SCHEMA};",
                     f"alter role {settings.DB_SCHEMA} set search_path = {settings.DB_SCHEMA};"):
            self.assertIn(line, sql)
