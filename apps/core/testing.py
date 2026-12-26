"""For the tests: a visitor as the bot check expects one (apps/core/guard.py)."""
import time

from django.core import signing
from django.test import Client

from . import guard

BROWSER = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


class Browser(Client):
    """A test client that names its browser, as every real visitor's does."""

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("HTTP_USER_AGENT", BROWSER)
        super().__init__(*args, **kwargs)


def stamp_from(seconds_ago):
    """A guarded form's stamp as if the page had been made `seconds_ago` seconds ago."""
    return signing.dumps(int((time.time() - seconds_ago) * 1000), salt=guard.SALT)


def pressed(seconds_ago=5, touch="1"):
    """The hidden fields of a guarded form as a person's press sends them."""
    return {"stamp": stamp_from(seconds_ago), "touch": touch}
