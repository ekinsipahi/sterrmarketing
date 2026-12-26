"""What a new version needs before it goes live: the tables, and once Stripe's products, portal and webhook. Runs in the
build, so that a service that was asleep has nothing to do but start.

    SETUP_STRIPE=True    under Environment: `setup_stripe` for this address too (for a host without a shell; it makes
                         nothing twice). Take it out again when the log says "Created webhook"."""
import os

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "The steps of a new version: tables, and Stripe when SETUP_STRIPE is set."

    def handle(self, *args, **options):
        call_command("migrate", interactive=False, stdout=self.stdout)
        if os.environ.get("SETUP_STRIPE", "").strip().lower() in ("1", "true", "yes", "on"):
            call_command("setup_stripe", site_url=settings.SITE_URL, env_file="", stdout=self.stdout)
