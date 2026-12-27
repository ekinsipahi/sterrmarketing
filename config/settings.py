"""Sterr Marketing — Django settings. Every secret and deploy value comes from .env."""
import sys
from pathlib import Path

import environ
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

env = environ.Env(DEBUG=(bool, False))
environ.Env.read_env(BASE_DIR / ".env")

TESTING = "test" in sys.argv[1:2]
SECRET_KEY = env("SECRET_KEY", default="dev-insecure-change-me")
DEBUG = env("DEBUG")
# Not the live site. DEBUG alone doesn't say so: somebody may switch it on there to look for a fault, and what stands in front
# of the payment page (the bot check and its keys) must stay as it is.
ON_A_COMPUTER = DEBUG and not env("RENDER", default="")
ALLOWED_HOSTS = env.list("ALLOWED_HOSTS", default=["sterrmarketing.com", "www.sterrmarketing.com", "localhost", "127.0.0.1"])
CSRF_TRUSTED_ORIGINS = env.list("CSRF_TRUSTED_ORIGINS", default=["https://sterrmarketing.com", "https://www.sterrmarketing.com"])
# Render sets this to the service's *.onrender.com host; allow it so the deploy works before the domain is attached.
RENDER_EXTERNAL_HOSTNAME = env("RENDER_EXTERNAL_HOSTNAME", default="")
if RENDER_EXTERNAL_HOSTNAME:
    ALLOWED_HOSTS.append(RENDER_EXTERNAL_HOSTNAME)
    CSRF_TRUSTED_ORIGINS.append(f"https://{RENDER_EXTERNAL_HOSTNAME}")
if env("RENDER", default="") and not env("SECRET_KEY", default=""):
    raise ImproperlyConfigured("SECRET_KEY is empty: fill it in under Environment (a long random text of its own).")

# Canonical origin used for canonical URLs, the sitemap, OG tags and Stripe return addresses (no trailing slash).
SITE_URL = env("SITE_URL", default="https://sterrmarketing.com").rstrip("/")

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "apps.core",
    "apps.growth",
    "apps.pages",
]

MIDDLEWARE = [
    "apps.core.health.HealthCheckMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "apps.core.middleware.CanonicalHostMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "apps.core.middleware.LanguageMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "apps.core.context_processors.site",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
AUTHENTICATION_BACKENDS = ["apps.growth.backends.ConfirmedAccounts"]

# Postgres (Supabase "Session pooler": Render has no IPv6) from DB_HOST/DB_PORT/DB_NAME/DB_USER/DB_PASSWORD or from
# DATABASE_URL, otherwise SQLite. Tests always run on SQLite so they never create databases on the server.
# On the server the database is the one of another project of ours, and so are the tables of accounts and packages: one place
# for all customers, every row says which site it came from (apps/growth/models.py). This site never changes those tables;
# apps/core/tables.py checks that they fit before a new version goes live.
if TESTING:
    DATABASES = {"default": env.db_url_config(f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
elif env("DATABASE_URL", default=""):
    DATABASES = {"default": env.db("DATABASE_URL")}
elif env("DB_HOST", default=""):
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": env("DB_NAME", default="postgres"),
        "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"),
        "HOST": env("DB_HOST"),
        "PORT": env("DB_PORT", default="5432"),
    }}
elif env("RENDER", default=""):
    raise ImproperlyConfigured("There is no database: DB_HOST is empty. A SQLite file on Render is lost with every deploy, so "
                               "fill in DB_HOST, DB_PORT, DB_NAME, DB_USER and DB_PASSWORD under Environment.")
else:
    DATABASES = {"default": env.db_url_config(f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}
SHARED_TABLES = DATABASES["default"]["ENGINE"].endswith("postgresql")
# The pooler has few places and the other site needs its own: a connection goes back after every request.
DATABASES["default"]["CONN_MAX_AGE"] = env.int("CONN_MAX_AGE", default=0 if SHARED_TABLES else 60)
if SHARED_TABLES:
    DATABASES["default"]["CONN_HEALTH_CHECKS"] = False
    DATABASES["default"].setdefault("OPTIONS", {})["sslmode"] = env("DB_SSLMODE", default="require")

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
]

LANGUAGE_CODE = "en"
LANGUAGES = [("en", "English"), ("tr", "Türkçe")]
TIME_ZONE = "Europe/Istanbul"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"
        if not DEBUG and not TESTING
        else "django.contrib.staticfiles.storage.StaticFilesStorage"
    },
}
WHITENOISE_MAX_AGE = 60 * 60 * 24 * 365

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# --- Email (Resend HTTP API) ------------------------------------------------
RESEND_API_KEY = "" if TESTING else env("RESEND_API_KEY", default="")
if TESTING:
    EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
elif RESEND_API_KEY:
    EMAIL_BACKEND = "apps.core.resend_backend.ResendEmailBackend"
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"   # local dev without a key: printed
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", default="Sterr Marketing <noreply@sterrmarketing.com>")
# Who is told about a new website enquiry or plan. Comma-separated.
LEAD_NOTIFY_EMAILS = env.list("LEAD_NOTIFY_EMAILS", default=[])
# The team's inbox also gets the notes of our other sites: every note from this one names it, in the
# subject and in the first lines.
TEAM_MAIL_SITE = "sterrmarketing.com"
# Package payments always notify these as well.
GROWTH_NOTIFY_EMAILS = env.list("GROWTH_NOTIFY_EMAILS", default=["ekinsipahi8@gmail.com"])

# --- Stripe -----------------------------------------------------------------
# The same Stripe account as our other sites. Package prices live in apps/growth/plan.py, website plans in
# apps/pages/webplans.py. `python manage.py setup_stripe` creates this site's prices, its customer portal
# configuration and its webhook endpoint.
STRIPE_SECRET_KEY = "" if TESTING else env("STRIPE_SECRET_KEY", default="")
STRIPE_WEBHOOK_SECRET = "" if TESTING else env("STRIPE_WEBHOOK_SECRET", default="")
# Off: the buy buttons lead to the contact page. On: they lead to Stripe Checkout, through an account with a confirmed
# address (apps/growth/purchase.py) and only while the live site has both Turnstile keys (see below).
GROWTH_PAYMENTS = env.bool("GROWTH_PAYMENTS", default=False)
# 3-D Secure on the payment page. "any": the card's bank is asked whenever the card can do it. "automatic": Stripe
# decides. "challenge": the buyer is asked to confirm every time.
STRIPE_3DS = env("STRIPE_3DS", default="any").strip().lower()
if STRIPE_3DS not in ("any", "automatic", "challenge"):
    STRIPE_3DS = "any"
# The circuit breaker: how many payment pages nobody paid may be opened on the whole site in an hour. The team gets an email
# when it is reached; raise it when the rush is real. The limits of an account and a visitor: apps/growth/limits.py.
PAYMENT_PAGES_AN_HOUR = int(env("PAYMENT_PAGES_AN_HOUR", default="") or 40)
# An account opened with an email address starts with a six-digit code sent to it. Off: no code, and nobody has to confirm an
# address before paying. For a computer; leave it on where money is taken.
VERIFY_EMAIL = env.bool("VERIFY_EMAIL", default=True)
LOGIN_URL = "growth:login"
# Sign in with Google (Google Cloud → OAuth client, Web application). Authorized redirect URI:
# https://sterrmarketing.com/account/google/complete/
GOOGLE_OAUTH_CLIENT_ID = env("GOOGLE_OAUTH_CLIENT_ID", default="")
GOOGLE_OAUTH_CLIENT_SECRET = env("GOOGLE_OAUTH_CLIENT_SECRET", default="")
# Bearer token for the growth API (/growth/api/...). Unset = that caller is off.
GROWTH_API_TOKEN = env("GROWTH_API_TOKEN", default="")
# The delivery network: it reads this site's paid packages and this site reads the delivery numbers back,
# both with one shared token. Unset = no sync. Tests never call it.
LINKSTERR_API_URL = env("LINKSTERR_API_URL", default="https://linksterr.com")
LINKSTERR_AGENCY_TOKEN = "" if TESTING else env("LINKSTERR_AGENCY_TOKEN", default="")

# --- Bot check: Cloudflare Turnstile -----------------------------------------
# A widget made on Cloudflare (Turnstile → Add widget: domain sterrmarketing.com, mode Managed). With both keys set,
# every guarded button and form also needs a Turnstile token (apps/core/turnstile.py). The live site takes no payment
# without them: the buy buttons then lead to the contact page, as with GROWTH_PAYMENTS off. On a computer (DEBUG=True) the
# live keys are ignored, because they only work on the site's own address; Cloudflare's public test keys do work there
# (they begin with 1x, 2x or 3x: site 1x00000000000000000000AA, secret 1x0000000000000000000000000000000AA). Tests
# never call Cloudflare.
TURNSTILE_TEST_KEYS = ("1x", "2x", "3x")


def _turnstile_key(name):
    key = "" if TESTING else env(name, default="").strip(" \t\r\n\"'")
    return "" if ON_A_COMPUTER and not key.startswith(TURNSTILE_TEST_KEYS) else key


TURNSTILE_SITE_KEY = _turnstile_key("TURNSTILE_SITE_KEY")
TURNSTILE_SECRET_KEY = _turnstile_key("TURNSTILE_SECRET_KEY")
# The site key stands in every page. Pasted the wrong way round, the secret (always the longer one) would.
if TURNSTILE_SITE_KEY == TURNSTILE_SECRET_KEY:
    TURNSTILE_SITE_KEY = ""
elif len(TURNSTILE_SITE_KEY) > len(TURNSTILE_SECRET_KEY) > 0:
    TURNSTILE_SITE_KEY, TURNSTILE_SECRET_KEY = TURNSTILE_SECRET_KEY, TURNSTILE_SITE_KEY

# --- Contact ----------------------------------------------------------------
WHATSAPP_NUMBER = env("WHATSAPP_NUMBER", default="905414487561")
WHATSAPP_DISPLAY = env("WHATSAPP_DISPLAY", default="+90 541 448 75 61")
CONTACT_EMAIL = env("CONTACT_EMAIL", default="hello@sterrmarketing.com")

# --- Analytics (optional; nothing loads until the visitor agrees) -----------
GA4_ID = env("GA4_ID", default="")
GA4_API_SECRET = env("GA4_API_SECRET", default="")
GOOGLE_SITE_VERIFICATION = env("GOOGLE_SITE_VERIFICATION", default="")

# This worker's memory. It also holds the counts of the limits (apps/core/guard.py), one entry per address: with Django's
# own ceiling of 300 entries a few hundred visitors would push those counts out.
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "OPTIONS": {"MAX_ENTRIES": 20000}}}
SESSION_COOKIE_AGE = 60 * 60 * 24 * 60   # a buyer stays signed in on their device for two months
CSRF_FAILURE_VIEW = "apps.core.guard.old_form"

if not DEBUG and not TESTING:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env.bool("SECURE_SSL_REDIRECT", default=True)
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
    SECURE_CONTENT_TYPE_NOSNIFF = True

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "INFO"},
}
