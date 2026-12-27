"""Links inside a sentence. In a page's texts, [words](page key) becomes a link to that page in the page's own language:

    "Read [how to become an influencer](g_influencer) first."

The rest of such a text is escaped here, so the templates print it as it is. `plain` is the text without the link, for
schema.org. A key without a page in this language is left as it was written, and validate.py reports it."""
import re

from django.utils.html import escape
from django.utils.safestring import SafeString

from apps.pages import site

LINK = re.compile(r"\[([^\[\]]+)\]\((\w+)\)")


class Linked(SafeString):
    """A text with links in it, ready to print."""
    plain = ""


def _linked_text(text, code):
    if not all(site.has(key, code) for _, key in LINK.findall(text)):
        return text
    out = Linked(LINK.sub(lambda m: f'<a href="{site.PATHS[m[2]][code]}">{m[1]}</a>', str(escape(text))))
    out.plain = LINK.sub(r"\1", text)
    return out


def linked(node, code):
    if isinstance(node, str):
        return _linked_text(node, code) if LINK.search(node) else node
    if isinstance(node, dict):
        return {key: linked(value, code) for key, value in node.items()}
    if isinstance(node, (list, tuple)):
        return type(node)(linked(value, code) for value in node)
    return node


def plain(text):
    """The text as a reader sees it: without the links' markup."""
    return getattr(text, "plain", text)
