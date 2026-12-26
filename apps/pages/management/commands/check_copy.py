from django.core.management.base import BaseCommand, CommandError

from apps.pages import validate


class Command(BaseCommand):
    help = "Check every visible string against the house rules (words we never use, lengths, en/tr parity)."

    def handle(self, *args, **options):
        found = validate.problems()
        for line in found:
            self.stderr.write(line)
        if found:
            raise CommandError(f"{len(found)} problem(s) in the copy.")
        self.stdout.write("Copy is clean.")
