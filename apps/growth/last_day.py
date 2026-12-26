"""The two emails before a renewal, each once per billing period: the reminder three days ahead, which the
terms promise, and "renews tomorrow; to cancel, sign in here" in the last 24 hours.

Stripe has no event for the last day, and the day of its event for the first one is a setting of the account.
This site has no scheduler either, so the check rides on visits that always come: Render's health check
(core/health.py) and Linksterr, which reads the subscriptions list every 15 minutes (api.py). The command
`send_renewal_reminders` does the same by hand."""
import logging
import threading

from django.core.cache import cache
from django.db import connection
from django.db.models import F, Q
from django.utils import timezone

from . import billing
from .constants import AHEAD, LAST_DAY
from .models import AgencySubscription
from .notifications import remind_last_day
from .views import STRIPE_STATUS, send_reminder, sync

logger = logging.getLogger(__name__)
PAUSE = 10 * 60   # seconds between two checks started by a visit


def _renewing(after, until, mark):
    """Running packages that renew between the two times and have not had this period's email (`mark`: its field)."""
    return (AgencySubscription.objects.filter(status="active", cancel_at_period_end=False,
                                              current_period_end__gt=after, current_period_end__lte=until)
            .exclude(stripe_subscription_id="").exclude(email="")
            .filter(Q(**{f"{mark}__isnull": True}) | ~Q(**{mark: F("current_period_end")})))


def due(now=None):
    """Packages that renew within the next 24 hours."""
    now = now or timezone.now()
    return _renewing(now, now + LAST_DAY, "last_day_for")


def remind_ahead(ahead=AHEAD):
    """The reminder three days ahead, for every package that Stripe's own notice (views._on_invoice_upcoming)
    has not reminded yet."""
    now = timezone.now()
    return sum(_stripe_agrees(sub) and send_reminder(sub) for sub in _renewing(now + LAST_DAY, now + ahead, "reminded_for"))


def _stripe_agrees(sub):
    """Asked right before the email leaves: someone who canceled at Stripe must never read "renews
    tomorrow", even if the message about it did not reach us. If Stripe has another picture we take
    it over and the next check decides anew; no answer means no email yet."""
    try:
        now = billing.retrieve_subscription(sub.stripe_subscription_id)
        if (STRIPE_STATUS.get(now.get("status")) == "active" and not billing.canceling(now)
                and billing.period_end(now) == sub.current_period_end
                and (billing.monthly_amount(now) or sub.amount) == sub.amount):
            return True
        sync(now, sub.pk)
    except Exception:
        logger.exception("Stripe could not be asked about subscription #%s", sub.pk)
    return False


def send(sub):
    """One package. The period is marked before the email leaves, so two workers never both send it;
    a failed email clears the mark and the next check tries again."""
    if not _stripe_agrees(sub):
        return False
    before = sub.last_day_for
    if not due().filter(pk=sub.pk, current_period_end=sub.current_period_end).update(last_day_for=sub.current_period_end):
        return False
    result, row = remind_last_day(sub), AgencySubscription.objects.filter(pk=sub.pk)
    if result:
        row.filter(mail_error__startswith="Son gün e-postası").update(mail_error="")   # it went after all
        return True
    row.update(last_day_for=before, mail_error=f"Son gün e-postası: {result.error}")   # shown in the admin
    return False


def run():
    return sum(send(sub) for sub in due())


def _background():
    try:
        run()
        remind_ahead()
    except Exception:
        logger.exception("Emails before a renewal failed")
    finally:
        connection.close()   # this thread's own; nobody else would close it


def run_soon():
    """Both emails without holding up the request, at most once every 10 minutes per worker."""
    if cache.add("growth:last-day", 1, PAUSE):
        threading.Thread(target=_background, daemon=True).start()
