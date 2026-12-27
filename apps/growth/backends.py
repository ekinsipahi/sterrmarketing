"""Who may sign in here.

The accounts are shared with another site of ours, and there an account can be made with any email address before its
owner has confirmed it. Such an account opens here only once the address is confirmed (the password link or Google):
otherwise somebody who typed a stranger's address into the sign-up form there could read here what that stranger bought,
because packages and website plans are matched to an account by its email address."""
from django.conf import settings
from django.contrib.auth.backends import ModelBackend
from django.core.cache import cache

from . import limits
from .constants import SITE_KEY
from .models import Customer


def confirmed(user):
    """Staff, an account made here (a code sent to the address, Google, in the past a payment, or an address that had nothing
    here while our codes were refused), or an address its owner has confirmed. This is about signing in; paying needs more
    (may_pay)."""
    if user.is_staff:
        return True
    customer = Customer.objects.filter(user=user).only("site", "email_verified").first()
    return customer is not None and (customer.site == SITE_KEY or customer.email_verified)


def address_confirmed(user):
    """The owner of the address has shown that it is theirs: the six-digit code, an emailed link, or Google. Without that no
    payment page opens for an account, whoever is signed in to it."""
    return not settings.VERIFY_EMAIL or Customer.objects.filter(user=user, email_verified=True).exists()


def may_pay(user):
    """The rule in front of every payment page: a confirmed address. The one exception: our mail service has just refused to
    send this account its code, for a reason of ours (codes.py). The address stays unconfirmed, and the limits are lower."""
    return address_confirmed(user) or no_code(user)


def let_go_on_without_code(user):
    cache.set(f"no-code:{user.pk}", 1, limits.NO_CODE_IS_GOOD_FOR)


def no_code(user):
    return cache.get(f"no-code:{user.pk}") is not None


def forget_unconfirmed_password(user):
    """Before an account becomes the one of whoever owns its address (Google, the code, a payment with that address): as long
    as nobody had confirmed the address, somebody else may have chosen the password, on the other site or here while our codes
    were refused. The password stops working, and with it every sign-in; the owner chooses one with the emailed link."""
    if user.has_usable_password() and not user.is_staff and not Customer.objects.filter(user=user, email_verified=True).exists():
        user.set_unusable_password()
        user.save(update_fields=["password"])


class ConfirmedAccounts(ModelBackend):
    """Asked at every sign-in and again on every visit. The other site's sessions name another backend, so a session
    from there opens nothing here."""

    def user_can_authenticate(self, user):
        return super().user_can_authenticate(user) and confirmed(user)
