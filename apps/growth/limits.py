"""Every limit on the way to a payment and into an account, in one place.

Card testers want many payment pages and many tries on each. A buyer needs one page and a try or two. The numbers
below are far above what a buyer does and far below what a tester needs.

Where each one is counted: this worker's memory (apps/core/guard.tally) counts every press at once, also when many
arrive in the same second, and forgets at a restart. So the ones that must hold are counted a second time where
nothing is forgotten: payment pages and refused cards at Stripe (billing.pages_today, pages_this_hour, refused_cards),
unpaid packages in the database (purchase._unpaid_package). A page opens only when both counts have room.

A payment page that was paid is a sale and stops counting (purchase.page_paid): an agency may buy for five accounts in an
hour. And whoever has paid before passes the limit of the whole site, the only one a stranger could use up for everybody."""
from django.conf import settings

MINUTE = 60
HOUR = 60 * MINUTE
DAY = 24 * HOUR

# --- payment pages (Stripe Checkout sessions), of either kind ---------------------------------------
PAGES_PER_ACCOUNT_AN_HOUR = 4
PAGES_PER_ACCOUNT_A_DAY = 8
PAGES_PER_VISITOR_AN_HOUR = 6         # one address (core/net.visitor), whatever accounts it uses
PAGES_ON_THE_SITE_AN_HOUR = settings.PAYMENT_PAGES_AN_HOUR      # 40, a circuit breaker far above a usual hour
PAGE_IS_OPEN_FOR = 45 * MINUTE        # Stripe allows 30 minutes to a day
# The same for an account that goes on without its code because our mail service refuses to send it (codes.py)
NO_CODE_PAGES_PER_ACCOUNT_AN_HOUR = 3
NO_CODE_PAGES_PER_VISITOR_AN_HOUR = 4
NO_CODE_PAGES_ON_THE_SITE_AN_HOUR = 10      # all of them together
UNPAID_PACKAGES_PER_ACCOUNT = 3
UNPAID_PACKAGE_GIVES_WAY = 2 * DAY    # left alone this long, it makes room for another one

# --- refused cards of one account ------------------------------------------------------------------
REFUSED_CARDS_WINDOW = DAY
REFUSED_CARDS_STOP = 3                # from here on no new payment page for a day
REFUSED_CARDS_CLOSE = 5               # and here the page that is open is closed, and Stripe's portal too

# --- Stripe's portal (card, invoices), for an account that has paid: a card can be added there ------
PORTAL_VISITS_A_DAY = 10

# --- how often the page after a payment asks Stripe about one package ------------------------------
THANKS_PAGES_AN_HOUR = 30

# --- presses of a buy button, before anybody has an account ----------------------------------------
PRESSES_AN_HOUR, PRESSES_WITHOUT_SCRIPT = 12, 4
CHOICE_IS_KEPT_FOR = 2 * HOUR         # what was chosen waits this long for the account

# --- opening an account: the code sent to the address ----------------------------------------------
CODE_WORKS_FOR = 15 * MINUTE
CODE_TRIES = 5
CODES_PER_ADDRESS_AN_HOUR = 3
CODES_PER_VISITOR_AN_HOUR = 10
CODES_ON_THE_SITE_AN_HOUR = 60        # what we mail to addresses nobody has confirmed yet
# While our mail service refuses to send codes, accounts open without one: this many, and only on the spot
NO_CODE_ACCOUNTS_PER_VISITOR_AN_HOUR = 3
NO_CODE_ACCOUNTS_ON_THE_SITE_AN_HOUR = 20
NO_CODE_IS_GOOD_FOR = 2 * MINUTE      # the way from the refusal to the payment page; the next press tries to send a code first

# --- signing in and the password link --------------------------------------------------------------
SIGN_INS_PER_VISITOR_AN_HOUR = 10
SIGN_INS_PER_EMAIL_AN_HOUR = 10       # one email address, from wherever the tries come
PASSWORD_LINKS_PER_VISITOR_AN_HOUR = 10
PASSWORD_LINKS_PER_EMAIL_AN_HOUR = 3
