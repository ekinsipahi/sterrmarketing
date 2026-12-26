"""The tables on the server: accounts, packages and Stripe's records belong to another project of ours on the same database.
Its migrations change them, ours never do. Before a version of this site goes live we look whether they fit it."""
from django.apps import apps

OWN_APPS = ("pages",)     # the messages and website plans of this site: a table that is ours alone, made by our migrations


def problems(connection):
    """What would make this version fail on the shared tables, in plain words; [] when they fit."""
    found = []
    with connection.cursor() as cursor:
        cursor.execute("SELECT table_name, column_name, is_nullable = 'NO' AND column_default IS NULL AND is_identity = 'NO' "
                       "FROM information_schema.columns WHERE table_schema = current_schema()")
        there = {}
        for table, column, must_be_given in cursor.fetchall():
            there.setdefault(table, {})[column] = must_be_given
    for model in apps.get_models(include_auto_created=True):
        table = model._meta.db_table
        if model._meta.app_label in OWN_APPS or not model._meta.managed:
            continue
        if table not in there:
            found.append(f"the table {table} is not there")
            continue
        ours = {f.column for f in model._meta.concrete_fields}
        found += [f"{table} has no column {c}" for c in sorted(ours - set(there[table]))]
        found += [f"{table}.{c} must be filled in and this site does not know it" for c in sorted(set(there[table]) - ours) if there[table][c]]
    return found
