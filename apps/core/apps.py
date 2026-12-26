from django.apps import AppConfig
from django.db.backends.signals import connection_created


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"

    def ready(self):
        from .own_schema import only_our_schema
        connection_created.connect(only_our_schema, dispatch_uid="own_schema")
