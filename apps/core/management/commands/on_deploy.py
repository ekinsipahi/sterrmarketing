"""What a new version needs before it goes live: the tables, and once Stripe's products, portal and webhook. Sessions that
ran out are deleted on the way. Runs in the build, so that a service that was asleep has nothing to do but start.

    SETUP_STRIPE=True    under Environment: `setup_stripe` for this address too (for a host without a shell; it makes
                         nothing twice). Take it out again when the log says "Created webhook"."""
import os

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.core import turnstile
from apps.growth.constants import SITE_KEY


class Command(BaseCommand):
    help = "The steps of a new version: tables, and Stripe when SETUP_STRIPE is set."

    def handle(self, *args, **options):
        if SITE_KEY not in settings.DEFAULT_FROM_EMAIL:   # copied from another project: buyers would get mail under its name
            self.stdout.write(self.style.WARNING(f"DEFAULT_FROM_EMAIL is not an address of {SITE_KEY}. Take it out under Environment (the "
                                                 "site has its own) once the domain is verified at the mail service."))
        missing = turnstile.say_what_is_missing()
        if missing:
            line = "!" * 100
            self.stdout.write(self.style.ERROR(f"{line}\n{missing}\n{line}"))
        if not settings.VERIFY_EMAIL:
            self.stdout.write(self.style.WARNING("VERIFY_EMAIL is off: anybody can open an account with any address and get to a payment "
                                                 "page. Take it out under Environment."))
        call_command("migrate", interactive=False, stdout=self.stdout)
        # A sign-up nobody finished waits in the visitor's session: an address and the hash of a password. The privacy page
        # says that it goes, and nobody else deletes sessions. Django's own command: it takes only those nobody can use.
        try:
            call_command("clearsessions")
        except Exception as exc:        # no reason to keep a new version back
            self.stdout.write(self.style.WARNING(f"Old sessions were not deleted: {exc}"))
        if os.environ.get("SETUP_STRIPE", "").strip().lower() in ("1", "true", "yes", "on"):
            call_command("setup_stripe", site_url=settings.SITE_URL, env_file="", stdout=self.stdout)
