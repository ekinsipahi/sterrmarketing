from django.conf import settings

from . import guard, turnstile
from .company import COMPANY


def site(request):
    """What every template may use: the canonical origin, the company facts, the analytics id, the stamp of
    the bot check (a function: made only on pages that have a guarded form) and the Turnstile site key (empty
    unless both Turnstile keys are set)."""
    return {"SITE_URL": settings.SITE_URL, "company": COMPANY, "GA4_ID": settings.GA4_ID,
            "GOOGLE_SITE_VERIFICATION": settings.GOOGLE_SITE_VERIFICATION, "debug": settings.DEBUG,
            "guard_stamp": guard.stamp, "TURNSTILE_SITE_KEY": settings.TURNSTILE_SITE_KEY if turnstile.enabled() else ""}
