"""The words of the order form, the account area and the package cards, per language.

Strings that name the platform say {platform} ("Instagram", "TikTok") or {platform_gen} (its possessive:
"TikTok's", "TikTok'un"). ui(code, platform) fills them in for one platform; without a platform (a page that
sells both, like the home page) they read "Instagram or TikTok". UI holds the raw strings, for the copy checks."""
from ..constants import PLATFORMS
from . import en, tr

UI = {"en": en.UI, "tr": tr.UI}

# (name, possessive) of each platform, and of both together, per language.
NAMES = {
    "en": {"instagram": ("Instagram", "Instagram's"), "tiktok": ("TikTok", "TikTok's"),
           None: ("Instagram or TikTok", "Instagram's or TikTok's")},
    "tr": {"instagram": ("Instagram", "Instagram'ın"), "tiktok": ("TikTok", "TikTok'un"),
           None: ("Instagram ya da TikTok", "Instagram'ın ya da TikTok'un")},
}
_FILLED = {}


def _fill(node, name, possessive):
    if isinstance(node, str):
        return node.replace("{platform_gen}", possessive).replace("{platform}", name)
    if isinstance(node, dict):
        return {k: _fill(v, name, possessive) for k, v in node.items()}
    if isinstance(node, (list, tuple)):
        return type(node)(_fill(v, name, possessive) for v in node)
    return node


def ui(code, platform=None):
    """The strings of a language with the platform named: one platform, or both when `platform` is None."""
    code = code if code in UI else "en"
    platform = platform if platform in PLATFORMS else None
    key = (code, platform)
    if key not in _FILLED:
        _FILLED[key] = _fill(UI[code], *NAMES[code][platform])
    return _FILLED[key]
