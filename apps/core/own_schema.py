"""This site only works in its own schema of the database.

The database may be shared with another Django site whose tables have the same names (auth_user, django_migrations,
growth_...). With the other site's database user, `migrate` would find that site's tables, take them for ours and change
them. So the first thing on every new connection is the question where we are: anywhere but in settings.DB_SCHEMA alone
the connection is closed and nothing is read or written."""
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured


def only_our_schema(connection, **kwargs):
    """Receiver of connection_created."""
    if connection.vendor != "postgresql":
        return
    with connection.cursor() as cursor:
        cursor.execute("SELECT array_to_string(current_schemas(false), ',')")
        where = cursor.fetchone()[0]
    if where == settings.DB_SCHEMA:
        return
    connection.close()
    raise ImproperlyConfigured(
        f"This database user works in '{where or 'no schema at all'}', this site only in '{settings.DB_SCHEMA}'. Nothing was "
        "touched. Run deploy/shared-database.sql once in the SQL editor of the database and put the user and the "
        "password from there into DB_USER and DB_PASSWORD.")
