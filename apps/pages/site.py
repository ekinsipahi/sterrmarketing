"""The map of the site: every public page, its address in each language, and the chrome (menu, footer,
language switch) around a page. A handful of pages, each written by hand: no page sets generated from lists.

A page may exist in one language only (the trade pages are English: nobody searches for them in Turkish; the guide to
opening a beauty salon is Turkish: it is about the law there)."""
from django.conf import settings
from django.urls import reverse

from apps.core.company import COMPANY

LANGS = ("en", "tr")
DEFAULT = "en"
LANG_NAMES = {"en": "English", "tr": "Türkçe"}

# key: {language: path}. The order is the order of the sitemap.
PATHS = {
    "home": {"en": "/", "tr": "/tr/"},
    # Instagram and TikTok: one page per platform for the packages and everything inside them (named for what
    # people search: buying followers), one for businesses on Instagram, one for creators on either.
    "promotion": {"en": "/buy-instagram-followers/", "tr": "/tr/instagram-takipci-satin-al/"},
    "tiktok": {"en": "/buy-tiktok-followers/", "tr": "/tr/tiktok-takipci-satin-al/"},
    "marketing": {"en": "/instagram-marketing-service/", "tr": "/tr/sosyal-medya-ajansi/"},
    "influencer": {"en": "/influencer-agency/", "tr": "/tr/influencer-ajansi/"},
    # Websites: the offer, local businesses, and the trades with real search demand.
    "websites": {"en": "/websites/", "tr": "/tr/web-sitesi/"},
    "local": {"en": "/local-business-websites/", "tr": "/tr/yerel-isletme-web-sitesi/"},
    "plumbers": {"en": "/websites/plumbers/"},
    "electricians": {"en": "/websites/electricians/"},
    "salons": {"en": "/websites/salons-and-barbers/"},
    "beauty": {"en": "/websites/beauty-salons/"},
    "guides": {"en": "/guides/", "tr": "/tr/rehber/"},
    "g_followers": {"en": "/guides/how-to-get-more-followers-on-instagram/", "tr": "/tr/rehber/instagramda-takipci-nasil-arttirilir/"},
    "g_influencer": {"en": "/guides/how-to-become-an-influencer/", "tr": "/tr/rehber/influencer-nasil-olunur/"},
    "g_maps": {"en": "/guides/how-to-get-your-business-on-google-maps/", "tr": "/tr/rehber/google-isletme-profili/"},
    "g_cost": {"en": "/guides/how-much-does-a-website-cost/", "tr": "/tr/rehber/web-sitesi-fiyatlari/"},
    "g_salon": {"tr": "/tr/rehber/guzellik-salonu-nasil-acilir/"},
    "about": {"en": "/about/", "tr": "/tr/hakkimizda/"},
    "contact": {"en": "/contact/", "tr": "/tr/iletisim/"},
    "terms": {"en": "/terms/", "tr": "/tr/kosullar/"},
    "privacy": {"en": "/privacy/", "tr": "/tr/gizlilik/"},
}
# Pages to keep out of Google (noindex for Googlebot, not in the sitemap). None since 26 December 2026: the owner wants
# every page found. The mechanism stays, so one page can be taken out again without touching a template.
NOINDEX = ()
# The same in one language only: {(key, language)}.
NOINDEX_IN = set()
# "Choose your package": the three buttons, the notices and the chart, and nothing to wander off to. Not in the sitemap.
START = {"en": "/start/", "tr": "/tr/basla/"}
LEGAL_KEYS = ("terms", "privacy")
# Local businesses first.
NAV = ("local", "g_maps", "guides", "promotion", "tiktok")
FOOTER = (
    ("footer_websites", ("local", "beauty", "salons", "g_maps", "websites", "plumbers", "electricians", "g_cost", "g_salon")),
    ("footer_social", ("promotion", "tiktok", "marketing", "influencer", "g_followers", "g_influencer")),
    ("footer_company", ("about", "guides", "contact", "terms", "privacy")),
)


# The pages that sell one platform's packages (their buttons and words name it). Other package pages sell both,
# with the Instagram/TikTok switch above the buttons.
PLATFORM_OF = {"promotion": "instagram", "marketing": "instagram", "tiktok": "tiktok"}
PLATFORM_PAGE = {"instagram": "promotion", "tiktok": "tiktok"}


def path(key, code):
    """Where a page lives in a language, or None when it has no version there."""
    return START[code] if key == "start" else PATHS.get(key, {}).get(code)


def has(key, code):
    return code in PATHS.get(key, {})


def indexed(key, code):
    """Open to Google in this language: in the sitemap, without noindex."""
    return code in PATHS.get(key, {}) and key not in NOINDEX and (key, code) not in NOINDEX_IN


def contact_url(code, topic=""):
    """The contact page, optionally saying what the message is about (a website plan's key)."""
    return PATHS["contact"][code] + (f"?about={topic}" if topic else "")


def alternates(key):
    """hreflang links of a page: one per language it exists in. A page in one language has none, and so has a
    page kept out of Google in only one of its languages (NOINDEX_IN): the other stands on its own."""
    codes = [code for code in LANGS if code in PATHS[key] and (key, code) not in NOINDEX_IN]
    if len(codes) < 2:
        return []
    found = [{"hreflang": code, "href": settings.SITE_URL + PATHS[key][code]} for code in codes]
    return found + [{"hreflang": "x-default", "href": settings.SITE_URL + PATHS[key][DEFAULT]}]


def links(keys, code, labels):
    return [{"key": k, "label": labels[k], "url": PATHS[k][code]} for k in keys if has(k, code)]


def shell(code, key=None):
    """What every page needs around its content, in one language. `key`: the page being shown."""
    from apps.growth.ui import ui
    from .content import CHROME, PAGES

    t = CHROME[code]
    other = "tr" if code == "en" else "en"
    here = key if key in PATHS else "home"
    if key == "start":
        switch = START[other]
    else:
        # A page without a version in the other language sends the switch to its parent there, then home.
        parent = PAGES[code].get(here, {}).get("parent")
        switch = path(here, other) or (parent and path(parent, other)) or PATHS["home"][other]
    return {
        "lang": code, "t": t, "gu": ui(code), "key": key, "company": COMPANY,
        "home_url": PATHS["home"][code],
        "start_url": START[code],
        "contact_url": PATHS["contact"][code],
        "account_url": f"{reverse('growth:account')}?lang={code}",
        "nav": [{**item, "here": item["key"] == key} for item in links(NAV, code, t["nav"])],
        "footer": [{"title": t[title], "links": links(keys, code, t["nav"])} for title, keys in FOOTER],
        "switch": {"code": other, "name": LANG_NAMES[other], "url": switch},
        "whatsapp_url": f"https://wa.me/{settings.WHATSAPP_NUMBER}",
        "whatsapp_display": settings.WHATSAPP_DISPLAY,
        "contact_email": settings.CONTACT_EMAIL,
        "og_locale": "tr_TR" if code == "tr" else "en_US",
    }
