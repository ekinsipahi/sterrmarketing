"""The influencer packages: monthly subscriptions, the same on Instagram and TikTok, each
spread over 30 days. Real people choose to follow, so the numbers are typical monthly
ranges, never a count we promise. The base: 1,000–4,000 followers a month; bigger packages
scale that up. Followers are the only number of a package. Likes and comments come along,
usually in similar numbers, because the same visitors are asked for them; nobody has counted
them, so there is no figure for them here and none on the site (see apps/pages/validate.py)."""
from decimal import Decimal

from django.utils import formats, translation

PLANS = (
    {"key": "starter", "price": Decimal("79.99"), "followers": (1000, 4000)},
    {"key": "rising", "price": Decimal("149.99"), "followers": (2000, 8000), "popular": True},
    {"key": "pro", "price": Decimal("279.99"), "followers": (4000, 16000)},
)
PLAN_BY_KEY = {p["key"]: p for p in PLANS}
DEFAULT_PLAN = "rising"
NAMES = {"starter": "Starter Creator", "rising": "Rising Influencer", "pro": "Pro Influencer"}
CHOICES = [(p["key"], NAMES[p["key"]]) for p in PLANS]
LOWEST = PLANS[0]["price"]


def cents(p):
    return int(p["price"] * 100)


def count(n, code):
    """1000 -> '1,000' / '1.000' / '1 000' in the page language."""
    with translation.override("nb" if code == "no" else code):
        return formats.number_format(n, use_l10n=True, force_grouping=True)


def span(pair, code):
    return f"{count(pair[0], code)}–{count(pair[1], code)}"


def money(amount):
    return f"${amount:.2f}"


def for_page(code, ui):
    """The packages with their display strings for one language (ui: that language's UI)."""
    out = []
    for p in PLANS:
        followers = span(p["followers"], code)

        def fill(text, followers=followers):
            return text.replace("{followers}", followers)

        out.append({**p, "followers": followers, "name": ui[f"plan_{p['key']}"], "for": ui[f"plan_{p['key']}_for"],
                    "amount": money(p["price"]), "value": f"{p['price']:.2f}",
                    "items": [fill(t) for t in ui["plan_items"]] + list(ui.get(f"plan_{p['key']}_extra", [])),
                    "headline": fill(ui["plan_followers"])})
    return out
