"""Stripe setup for the monthly packages and the website plans. Safe to run again.

- One product + one monthly USD price per platform and package (Instagram and TikTok: 6) and per website plan (3),
  found again by lookup key (`sterrmarketing_<platform>_<package>_monthly_usd`, `sterrmarketing_website_<plan>_monthly_usd`).
  A changed amount gets a new price; the lookup key moves to it (transfer_lookup_key). Every product carries the
  name for the card statement: the Stripe account is shared with other sites.
- The customer portal configuration (card, invoices, cancel at period end), tagged
  metadata.app = sterrmarketing so billing.portal_url finds it.
- The webhook endpoint: created, or its events updated. A new endpoint's signing
  secret is written to .env (STRIPE_WEBHOOK_SECRET), never printed.

    python manage.py setup_stripe --site-url https://sterrmarketing.com
"""
import re
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

import stripe

from apps.growth import plan
from apps.growth.billing import PORTAL_TAG, STATEMENT, lookup_key, metadata
from apps.growth.constants import PLATFORM_NAMES, PLATFORMS, words
from apps.pages import webplans

WEBHOOK_EVENTS = [
    "checkout.session.completed",
    "checkout.session.async_payment_succeeded",
    "invoice.paid",
    "invoice.payment_failed",
    "invoice.upcoming",
    "customer.subscription.updated",
    "customer.subscription.deleted",
    "charge.dispute.created",
    "charge.dispute.closed",
    # Refused cards: the fifth one of an account closes its payment page (purchase.card_refused). An endpoint made before
    # these were here gets them when this command runs again; until then new payment pages still stop at the third.
    "payment_intent.payment_failed",
    "charge.failed",
    "setup_intent.setup_failed",
]


SECRET_NOTE = ("The signing secret is always in Stripe: dashboard.stripe.com/webhooks, open this address, Click to reveal. "
               "Put it into STRIPE_WEBHOOK_SECRET under the service's Environment on Render.")


class Command(BaseCommand):
    help = "Create the products and prices of the packages and website plans, the customer portal and the webhook in Stripe."

    def add_arguments(self, parser):
        parser.add_argument("--site-url", default=settings.SITE_URL, help="Public origin for the webhook URL.")
        parser.add_argument("--env-file", default=str(Path(settings.BASE_DIR) / ".env"), help="Where a new webhook's secret is written; empty: nowhere.")

    def handle(self, *args, **opts):
        if not settings.STRIPE_SECRET_KEY:
            raise CommandError("STRIPE_SECRET_KEY is not set.")
        client = stripe.StripeClient(settings.STRIPE_SECRET_KEY)
        site = opts["site_url"].rstrip("/")

        for platform in PLATFORMS:
            for package in plan.PLANS:
                low, high = package["followers"]
                w = words(platform)
                self._price(client, lookup_key(platform, package["key"]), plan.cents(package),
                            f"{plan.NAMES[package['key']]} · {PLATFORM_NAMES[platform]}",
                            f"Monthly influencer package, spread over 30 days: real people who {w['follow']}, like, watch "
                            f"and comment (typically {low:,}-{high:,} new {w['audience']} a month). No bots, no password.",
                            {"platform": platform, "plan": package["key"]})
        for key in webplans.KEYS:
            self._price(client, webplans.lookup_key(key), webplans.PRICES[key]["usd"] * 100, webplans.product_name(key),
                        "A website built start to finish, the work that brings customers to it, and visibility on Google and in AI answers. Monthly.",
                        {"app": webplans.APP, "plan": key})

        portal = {
            "business_profile": {"headline": "Sterr Marketing: manage your influencer package",
                                 "privacy_policy_url": f"{site}/privacy/", "terms_of_service_url": f"{site}/terms/"},
            "features": {
                "customer_update": {"enabled": True, "allowed_updates": ["address"]},
                "invoice_history": {"enabled": True},
                "payment_method_update": {"enabled": True},
                "subscription_cancel": {"enabled": True, "mode": "at_period_end",
                                        "cancellation_reason": {"enabled": True, "options": [
                                            "too_expensive", "unused", "switched_service", "other"]}},
            },
            "metadata": {"app": PORTAL_TAG},
        }
        found = [c for c in client.v1.billing_portal.configurations.list(params={"active": True, "limit": 100}).data
                 if metadata(c).get("app") == PORTAL_TAG]
        if found:
            client.v1.billing_portal.configurations.update(found[0].id, params=portal)
            self.stdout.write(f"Portal configuration {found[0].id}: updated")
        else:
            conf = client.v1.billing_portal.configurations.create(params=portal)
            self.stdout.write(f"Created portal configuration {conf.id}")

        url = f"{site}/growth/stripe/webhook/"
        endpoints = [w for w in client.v1.webhook_endpoints.list(params={"limit": 100}).data if w.url == url]
        if endpoints:
            client.v1.webhook_endpoints.update(endpoints[0].id, params={"enabled_events": WEBHOOK_EVENTS,
                                                                        "description": "Sterr Marketing packages"})
            self.stdout.write(f"Webhook {endpoints[0].id}: events updated ({', '.join(WEBHOOK_EVENTS)}). {SECRET_NOTE}")
            return
        endpoint = client.v1.webhook_endpoints.create(params={"url": url, "enabled_events": WEBHOOK_EVENTS,
                                                              "description": "Sterr Marketing packages"})
        if opts["env_file"]:
            self._write_env(opts["env_file"], "STRIPE_WEBHOOK_SECRET", endpoint.secret)
        self.stdout.write(f"Created webhook {endpoint.id} → {url}. {SECRET_NOTE}")

    def _price(self, client, key, cents, name, description, meta):
        """One monthly price and its product, unless today's amount already stands under this lookup key."""
        existing = client.v1.prices.list(params={"lookup_keys": [key], "active": True, "limit": 1}).data
        if existing and existing[0].unit_amount == cents and existing[0].recurring:
            self.stdout.write(f"Price exists: {key} ({existing[0].id})")
            return
        product = client.v1.products.create(params={"name": name, "description": description, "statement_descriptor": STATEMENT, "metadata": meta})
        price = client.v1.prices.create(params={
            "product": product.id, "currency": "usd", "unit_amount": cents, "recurring": {"interval": "month"},
            "lookup_key": key, "transfer_lookup_key": True, "metadata": meta})
        self.stdout.write(f"Created {key}: ${cents / 100:,.2f} / month ({price.id})")

    def _write_env(self, path, name, value):
        env = Path(path)
        text = env.read_text(encoding="utf-8") if env.exists() else ""
        line = f"{name}={value}"
        text = re.sub(rf"^{name}=.*$", line, text, flags=re.M) if re.search(rf"^{name}=", text, re.M) else text.rstrip("\n") + f"\n{line}\n"
        env.write_text(text, encoding="utf-8")
