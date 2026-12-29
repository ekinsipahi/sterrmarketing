# Sterr Marketing

sterrmarketing.com: Instagram promotion packages (monthly, real people) and websites that bring customers.
Django 5.2, server-rendered, English and Turkish. No build step: one CSS file, one small script, self-hosted fonts.

## How it is laid out

| Where | What |
|---|---|
| `apps/pages/content/en.py`, `tr.py` | Every page's words. One dictionary per page; prices and ranges are filled in from the code that charges them. |
| `apps/pages/site.py` | The addresses of the pages in each language. |
| `apps/pages/validate.py` | The house rules for the copy (see below). |
| `apps/growth/` | Packages, Stripe, accounts, the customer dashboard, the API the delivery network reads. |
| `apps/growth/purchase.py` | The one way from a buy button to Stripe's payment page. |
| `apps/growth/limits.py` | Every limit on that way, with its number. |
| `apps/growth/ui/` | The words of the package cards, the account pages and the dashboard. |
| `apps/pages/webplans.py` | The three website plans and their Stripe checkout. |
| `templates/`, `static/css/site.css`, `static/js/site.js` | The design. |

## The order, and what stands in front of the payment page

1. On any page: press the button of a package or a website plan. The sentence under it says that this accepts the
   terms. What was chosen waits in the visitor's session; nothing is saved in the database, Stripe hears nothing.
2. `/account/signup/`: Google, or an email address and a password. The address is confirmed with a six-digit code
   (`apps/growth/codes.py`). An address that has an account gets a sign-in link by email instead of a code, and the page
   looks the same, so nobody finds out here who is a customer. A signed-in customer skips this step.
   Only while the mail service refuses every email of ours (the domain is not verified there, the key is wrong, the quota is
   used up, no answer) is there no code: an address that has nothing here yet opens its account without one and goes on.
3. Stripe Checkout asks for the Instagram or TikTok username, the phone and the card, once.

A payment page that opens for anybody is what people look for who try out stolen cards, and every card they try costs
this company fees, disputes and in the end its Stripe account. So there is one way to it (`apps/growth/purchase.py`),
and `billing.open_page`, the only place that asks Stripe for a payment page, refuses everybody who is not signed in to
an account with a confirmed address (the exception is above, step 2). On that way:

- every press, the sign-up and the code pass the bot check with Cloudflare Turnstile. While Cloudflare can't be asked,
  nothing goes through;
- `apps/growth/limits.py` says how many payment pages an account, a visitor and the whole site get, and how many wrong
  codes and emails there are. A page that was paid stops counting. When the whole site is full (`PAYMENT_PAGES_AN_HOUR`,
  40), the team gets an email and only customers who have paid before get a page;
- a page belongs to the account's Stripe customer, its email address can't be changed, it is open for 45 minutes, and the
  card's bank confirms the buyer (3-D Secure, `STRIPE_3DS`);
- after three refused cards in a day the account gets no new payment page for 24 hours; at the fifth the open one is
  closed and the team gets an email;
- Stripe's portal, where a customer adds a card, opens only for an account that has paid, ten times a day at most, and
  shuts at the fifth refused card.

When Cloudflare doesn't answer, or doesn't take our secret, nobody can pay: the team gets an email about it, once an hour.

When the mail service refuses our emails, the log says so once an hour, with its answer ("The mail service refuses our
emails"). An account that goes on without its code gets fewer payment pages (`NO_CODE_...` in `limits.py`), and its page at
Stripe carries `address: unconfirmed` in the metadata. Its address stays unconfirmed in the database: the first press after
emails go out again asks for the code. Whoever owns the address can take the account over with Google or the password link, and
the password that was chosen without a code ends there. Receipts and notes to the team are refused in that state too: the
admin shows the reason at every package ("E-posta hatası").

Until December 2026 a payment page opened for anybody and the account was made from the email typed at Stripe. Pages
opened before the change run out after a day; whoever pays on one still gets that account (`apps/growth/views.py: claim`),
and is signed in only when the payment made it.

## Run it

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 8765
```

Without Stripe keys, or with `GROWTH_PAYMENTS=False`, the buy buttons lead to the contact page. On a computer the code of
the sign-up page is printed in the terminal, and only Cloudflare's public test keys are used for Turnstile (`.env.example`).

```
.venv/bin/python manage.py test          # the way to the payment, accounts, every page in both languages
.venv/bin/python manage.py check_copy    # the house rules for the words
```

## One place for the customers

On the server the tables of accounts, packages and Stripe's notes belong to another project of ours; this site writes into
them. The column `site` says where a row came from.

- Pages, emails, Stripe events and the delivery list work with this site's rows only (`apps/growth/models.py: OwnSite`).
  All of them together are listed in the other project's admin.
- That project alone changes these tables. `migrate` here makes `pages_lead`, the one table that is this site's own, and
  stops before anything is changed when the shared tables do not fit this version (`apps/core/tables.py`): then the other
  project goes live first. A column added there must be `null=True` or have a `db_default`.
- An account can be made there with any email address before its owner has confirmed it. It opens here once the address is
  confirmed, and a payment ends a password nobody has confirmed (`apps/growth/backends.py`).
- Every build deletes the sessions that ran out, the other project's too: nobody can use them any more, and an unfinished
  sign-up waits in one.
- On a computer and in the tests the site has a SQLite database of its own, with every table.

## House rules for the copy

`check_copy` fails the build when a page breaks one of these:

- Never the words SEO or AEO (say "found on Google, on Maps and in AI answers"), "guarantee", or "free".
- The delivery network is "our own network"; it is never named.
- No reply-time promise, no customer counts, no invented reviews.
- Numbers are typical ranges, never promises. Likes, comments and views are sold only inside packages.
- Followers are the only number of a package. Likes and comments come along, "usually in similar numbers": nobody has
  counted them, so no text says how many.
- Nobody chooses which posts get attention. We never ask for the password of an Instagram or TikTok account; an account
  here has a password of its own, so a sentence says which one it means.
- Titles up to 60 characters, descriptions up to 155; English and Turkish have the same pages and sections.

Adding a page is one entry in `site.PATHS`, one dictionary in each language file and one URL line.
Keep it to pages a person would write by hand: this site is deliberately small.

## Going live

In this order; each step says what it needs from the one before.

1. **The database** is the one of another project of ours: all customers and accounts stand in one place. `DB_HOST`,
   `DB_PORT` (5432, the session pooler), `DB_NAME`, `DB_USER` and `DB_PASSWORD` are the same as there; nothing has to be
   made. Left empty, the site refuses to start on Render (a file on the server would be lost at the next deploy). See
   "One place for the customers" below.
2. **Render → New → Blueprint → this repository** (`render.yaml`), or New → Web Service with the build command, start
   command, region and health check path from that file. Fill in what it asks for. Empty at first:
   `GROWTH_PAYMENTS` (off: the package buttons lead to the contact page), `STRIPE_WEBHOOK_SECRET` (step 5 makes it).
   Empty always: `GROWTH_API_TOKEN`. `TURNSTILE_SITE_KEY` and `TURNSTILE_SECRET_KEY` come from Cloudflare (Turnstile →
   Add widget, domain `sterrmarketing.com`, Managed). Without both of them this site takes no payment, whatever else is
   set: the buy buttons lead to the contact page, nobody can open an account by email, and the build and the log say so in
   capital letters. `/admin/` opens with the administrator's account of the other project.
3. **The address.** `sterrmarketing.com` and `www`: two CNAME records to the service's `onrender.com` address.
   In Cloudflare "DNS only" until Render shows the certificate, no AAAA record.
4. **Email.** Verify `sterrmarketing.com` in Resend so `noreply@sterrmarketing.com` can send; create the mailbox
   `hello@sterrmarketing.com`. Do this before step 5: until Resend says "Verified" it refuses every email. Then nobody
   gets the code of the sign-up page: new addresses open an account without it (above), one that has an account is shown
   Google and WhatsApp. And the emails of an order or a message are not sent a second time.
5. **Stripe**: set `SETUP_STRIPE=True` under Environment and save. The next build makes the products and prices of the
   packages and the website plans, the customer portal and the webhook (`/growth/stripe/webhook/`); it makes nothing
   twice. When the build log says "Created webhook", copy the secret from Stripe → Developers → Webhooks → this address →
   Signing secret into `STRIPE_WEBHOOK_SECRET`, set `GROWTH_PAYMENTS=True` and take `SETUP_STRIPE` out. Without the
   secret payments stay off. With a shell: `python manage.py setup_stripe --site-url https://sterrmarketing.com`.
   A webhook made by an earlier version does not send the three events about refused cards yet (`charge.failed`,
   `payment_intent.payment_failed`, `setup_intent.setup_failed`): this step, run once more, adds them. Without them the stop after three refused cards
   works, the closing of the open page at the fifth does not.
6. **Delivery.** The network reads `/growth/api/subscriptions/` with the shared token (`LINKSTERR_AGENCY_TOKEN`, the same
   value on both services). This site is a source in the network's code since 26 December 2026; it is read once
   `STERRMARKETING_URL=https://sterrmarketing.com` is set on the network's service. Set it only when this site answers:
   an address that cannot be read holds back the pausing and ending of the other sites' campaigns too. Campaigns the
   network opens for this site are named "… · Sterr Marketing #<id>", and its note to the owner has a line "Kaynak:
   Sterr Marketing (sterrmarketing.com)". The notes this site sends to the team start with `[sterrmarketing.com]`.
7. Google sign-in: add `https://sterrmarketing.com/account/google/complete/` as a redirect URI. Optional, but it is the
   shortest way through the sign-up page, and while emails can't be sent the only one for a customer who forgot the password.
8. Search Console: verify the domain, submit `/sitemap.xml`.

No cron job is needed, but the site has to be awake: before the first sale it belongs on a plan that does not sleep
(Render's free one does after 15 minutes, and the network's visit then gets no answer in time). The two emails before a renewal (three days ahead, and "renews tomorrow, to cancel sign in
here" on the last day, `apps/growth/last_day.py`) start from Render's health check. Optional, once a day:
`python manage.py sync_linksterr` fetches the delivery numbers of customers who do not open their dashboard.
