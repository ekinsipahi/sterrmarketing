"""Names shared by the growth app. This site sells the packages for Instagram and TikTok (the same packages and
prices on both); the delivery network and the subscriptions API speak the same language as our other site."""
from datetime import timedelta

# This site's name in the tables it shares with another site of ours on the same database (models.OwnSite).
SITE_KEY = "sterrmarketing.com"

PLATFORMS = ("instagram", "tiktok")
DEFAULT_PLATFORM = "instagram"
PLATFORM_NAMES = {"instagram": "Instagram", "tiktok": "TikTok"}
PROFILE_URL = {"instagram": "https://www.instagram.com/{}/", "tiktok": "https://www.tiktok.com/@{}"}
AUDIENCE = {"instagram": "followers", "tiktok": "followers"}
WORDS = {"followers": {"audience": "followers", "one": "follower", "follow": "follow", "profile": "profile", "account": "account"}}


def platform_or_default(value):
    """A platform this site sells, from a form or an address; anything else is Instagram."""
    return value if value in PLATFORMS else DEFAULT_PLATFORM


def words(platform):
    """{audience, one, follow, profile, account} as this platform calls them, in English."""
    return WORDS[AUDIENCE[platform]]


# Version of the terms a customer accepts by pressing a package button; bump it when the package terms change.
TERMS_VERSION = "2026-12-26"

# The two emails before a renewal (last_day.py): the reminder the terms promise goes out this long ahead,
# "renews tomorrow" in the last stretch.
AHEAD = timedelta(days=3)
LAST_DAY = timedelta(hours=24)
