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
| `apps/growth/ui/` | The words of the payment page, the dashboard and the emails. |
| `apps/pages/webplans.py` | The three website plans and their Stripe checkout. |
| `templates/`, `static/css/site.css`, `static/js/site.js` | The design. |

## The order, and why it is this short

1. On any page: press the button of a package. The sentence under it says that this accepts the terms.
2. Stripe Checkout asks for the Instagram or TikTok username, the email, the phone and the card, once.

There is no sign-up step. After the payment the account is made from the email typed at Stripe
(`apps/growth/views.py: claim`), the buyer lands on the success page already signed in, and the welcome
email carries a link to choose a password. An account is only opened this way when the payment created it
and nobody has signed in to it before; paying with the email of an existing account never opens that account.

## Run it

```
python -m venv .venv && .venv/bin/pip install -r requirements.txt
cp .env.example .env
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 8765
```

Without Stripe keys, or with `GROWTH_PAYMENTS=False`, the package buttons lead to the contact page.

```
.venv/bin/python manage.py test          # the order flow, accounts, every page in both languages
.venv/bin/python manage.py check_copy    # the house rules for the words
```

## House rules for the copy

`check_copy` fails the build when a page breaks one of these:

- Never the words SEO or AEO (say "found on Google, on Maps and in AI answers"), "guarantee", or "free".
- The delivery network is "our own network"; it is never named.
- No reply-time promise, no customer counts, no invented reviews.
- Numbers are typical ranges, never promises. Likes, comments and views are sold only inside packages.
- Nobody chooses which posts get attention. We never ask for an Instagram password.
- Titles up to 60 characters, descriptions up to 155; English and Turkish have the same pages and sections.

Adding a page is one entry in `site.PATHS`, one dictionary in each language file and one URL line.
Keep it to pages a person would write by hand: this site is deliberately small.

## Going live

In this order; each step says what it needs from the one before.

1. **A place in the database.** The database may be shared with another site, the tables never: their names are the same.
   Run `deploy/shared-database.sql` once in the SQL editor (put a password of letters and digits in first). It makes a
   database user and a schema for this site alone. The values are the *session pooler*'s (Connect → Session pooler,
   port 5432): `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER` (`sterrmarketing.<project ref>`) and `DB_PASSWORD`. With any
   other user the site stops before it touches a table (`apps/core/own_schema.py`). Left empty, it refuses to start on
   Render (a file on the server would be lost at the next deploy).
2. **Render → New → Blueprint → this repository** (`render.yaml`), or New → Web Service with the build command, start
   command, region and health check path from that file. Fill in what it asks for. Empty at first:
   `GROWTH_PAYMENTS` (off: the package buttons lead to the contact page), `STRIPE_WEBHOOK_SECRET` (step 5 makes it).
   Empty always: `GROWTH_API_TOKEN`. The Turnstile keys: both or neither.
3. **The address.** `sterrmarketing.com` and `www`: two CNAME records to the service's `onrender.com` address.
   In Cloudflare "DNS only" until Render shows the certificate, no AAAA record.
4. **Email.** Verify `sterrmarketing.com` in Resend so `noreply@sterrmarketing.com` can send; create the mailbox
   `hello@sterrmarketing.com`. Do this before step 5: until Resend says "Verified" it refuses every email, and the emails
   of an order or a message are not sent a second time.
5. **Stripe**, in the service's Shell: `python manage.py setup_stripe --site-url https://sterrmarketing.com` makes the
   products and prices of the packages and the website plans, the customer portal and the webhook
   (`/growth/stripe/webhook/`). Run it again whenever you like: it makes nothing twice. The secret it writes stays on
   that machine, so copy it from Stripe → Developers → Webhooks → this address → Signing secret into
   `STRIPE_WEBHOOK_SECRET`, then set `GROWTH_PAYMENTS=True`. Without the secret payments stay off.
6. **Delivery.** The network reads `/growth/api/subscriptions/` with the shared token (`LINKSTERR_AGENCY_TOKEN`, the same
   value on both services). This site is a source in the network's code since 26 December 2026; it is read once
   `STERRMARKETING_URL=https://sterrmarketing.com` is set on the network's service. Set it only when this site answers:
   an address that cannot be read holds back the pausing and ending of the other sites' campaigns too. Campaigns the
   network opens for this site are named "… · Sterr Marketing #<id>", and its note to the owner has a line "Kaynak:
   Sterr Marketing (sterrmarketing.com)". The notes this site sends to the team start with `[sterrmarketing.com]`.
7. Google sign-in (optional): add `https://sterrmarketing.com/account/google/complete/` as a redirect URI.
8. Search Console: verify the domain, submit `/sitemap.xml`.

No cron job is needed. The two emails before a renewal (three days ahead, and "renews tomorrow, to cancel sign in
here" on the last day, `apps/growth/last_day.py`) start from Render's health check. Optional, once a day:
`python manage.py sync_linksterr` fetches the delivery numbers of customers who do not open their dashboard.
