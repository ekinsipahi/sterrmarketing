"""The two emails before a renewal, by hand (last_day.py): the reminder for packages that renew within --days
(default 3) and "renews tomorrow" for the last 24 hours. The site sends both by itself; each billing period
gets each of them once, so running this as well does no harm.

    python manage.py send_renewal_reminders
"""
from datetime import timedelta

from django.core.management.base import BaseCommand

from apps.growth import last_day
from apps.growth.constants import AHEAD


class Command(BaseCommand):
    help = "Email the renewal reminder to packages that renew within --days."

    def add_arguments(self, parser):
        parser.add_argument("--days", type=int, default=AHEAD.days)

    def handle(self, *args, **opts):
        ahead = last_day.remind_ahead(timedelta(days=opts["days"]))
        self.stdout.write(f"Reminders sent: {ahead}, last-day emails sent: {last_day.run()}")
