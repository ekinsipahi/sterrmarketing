"""`migrate` on the server leaves the shared tables alone (apps/core/tables.py): it checks that they fit this version, then
makes the tables that are this site's own. On a computer and in the tests it is Django's own command."""
from django.conf import settings
from django.core.management.base import CommandError
from django.core.management.commands.migrate import Command as DjangoCommand
from django.db import connections
from django.db.migrations.executor import MigrationExecutor

from apps.core import tables


class Command(DjangoCommand):
    def handle(self, *args, **options):
        if not settings.SHARED_TABLES:
            return super().handle(*args, **options)
        connection = connections[options["database"]]
        wrong = tables.problems(connection)
        if wrong:
            raise CommandError("The shared tables do not fit this version: " + "; ".join(wrong) + ". Nothing was changed. The "
                               "project that owns them has to go live first.")
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan([leaf for leaf in executor.loader.graph.leaf_nodes() if leaf[0] in tables.OWN_APPS])
        foreign = [str(migration) for migration, _ in plan if migration.app_label not in tables.OWN_APPS]
        if foreign:
            raise CommandError(f"These migrations would change shared tables: {', '.join(foreign)}. Nothing was changed.")
        self.stdout.write("The shared tables fit this version.")
        for app in tables.OWN_APPS:
            super().handle(*args, **{**options, "app_label": app, "migration_name": None, "run_syncdb": False, "fake": False, "fake_initial": False})
