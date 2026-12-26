# Sterr Marketing

sterrmarketing.com: Instagram promotion packages (monthly, real people) and websites that bring customers.
Django 5.2, server-rendered, English and Turkish. No build step: one CSS file, one small script, self-hosted fonts.

## How it is laid out

| Where | What |
|---|---|
| `apps/pages/content/en.py`, `tr.py` | Every page's words. One dictionary per page; prices and ranges are filled in from the code that charges them. |
| `apps/pages/site.py` | The addresses of the pages in each language. |
| `apps/pages/validate.py` | The house rules for the copy (see below). |
| `apps/growth/` | Packages, the order form, Stripe, accounts, the customer dashboard, the API the delivery network reads. |
| `apps/growth/ui/` | The words of the order form, the dashboard and the emails. |
| `apps/pages/webplans.py` | The three website plans and their Stripe checkout. |
| `templates/`, `static/css/site.css`, `static/js/site.js` | The design. |

## The order, and why it is this short

1. On any page: pick a package, type the Instagram username, **Continue**.
2. The order page: check it, tick the terms box, **Continue to secure payment**.
3. Stripe Checkout asks for email, phone and card, once.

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

Without Stripe keys, orders are taken as requests by email (`GROWTH_PAYMENTS=False`).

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

1. **Database of its own.** The table names are the same as the other Sterr site's; the two must not share one.
2. Render → New → Blueprint → this repository (`render.yaml`). Fill in the secrets it asks for.
3. Point `sterrmarketing.com` and `www` at the service.
4. Email: verify `sterrmarketing.com` in Resend so `noreply@sterrmarketing.com` can send; create `hello@sterrmarketing.com`.
5. Stripe: `python manage.py setup_stripe --site-url https://sterrmarketing.com` creates the prices, the customer
   portal and the webhook (`/growth/stripe/webhook/`). Put the webhook secret in `STRIPE_WEBHOOK_SECRET`, then set
   `GROWTH_PAYMENTS=True`.
6. Delivery: the network reads `/growth/api/subscriptions/` with the shared token (`LINKSTERR_AGENCY_TOKEN`, the same
   value on both services). This site is a source in the network's code since 26 December 2026; it is read once
   `STERRMARKETING_URL=https://sterrmarketing.com` is set on the network's service. Set it only when this site answers:
   an address that cannot be read holds back the pausing and ending of the other sites' campaigns too. Campaigns the
   network opens for this site are named "… · Sterr Marketing #<id>", and its note to the owner has a line "Kaynak:
   Sterr Marketing (sterrmarketing.com)". The notes this site sends to the team start with `[sterrmarketing.com]`.
7. Google sign-in (optional): add `https://sterrmarketing.com/account/google/complete/` as a redirect URI.
8. Search Console: verify the domain, submit `/sitemap.xml`.
9. Cron (Render cron job or similar), daily: `python manage.py send_renewal_reminders` and `python manage.py sync_linksterr`. The email of the last day ("renews tomorrow, to cancel sign in here", `apps/growth/last_day.py`) needs no cron: the network's read of the subscriptions every 15 minutes starts it.
