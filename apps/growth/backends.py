"""Who may sign in here.

The accounts are shared with another site of ours, and there an account can be made with any email address before its
owner has confirmed it. Such an account opens here only once the address is confirmed (the password link or Google):
otherwise somebody who typed a stranger's address into the sign-up form there could read here what that stranger bought,
because packages and website plans are matched to an account by its email address."""
from django.contrib.auth.backends import ModelBackend

from .constants import SITE_KEY
from .models import Customer


def confirmed(user):
    """Staff, an account made here (it comes from a payment or from Google), or an address its owner has confirmed."""
    if user.is_staff:
        return True
    customer = Customer.objects.filter(user=user).only("site", "email_verified").first()
    return customer is not None and (customer.site == SITE_KEY or customer.email_verified)


def forget_unconfirmed_password(user):
    """Before such an account becomes a buyer's (a payment with its address, or Google): whoever chose its password may be
    somebody else. The password stops working; the owner of the address chooses one with the emailed link."""
    if user.has_usable_password() and not confirmed(user):
        user.set_unusable_password()
        user.save(update_fields=["password"])


class ConfirmedAccounts(ModelBackend):
    """Asked at every sign-in and again on every visit. The other site's sessions name another backend, so a session
    from there opens nothing here."""

    def user_can_authenticate(self, user):
        return super().user_can_authenticate(user) and confirmed(user)
