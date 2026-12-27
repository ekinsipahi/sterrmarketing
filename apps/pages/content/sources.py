"""The sources of a guide, numbered. In the copy a statement names its source, "…kapatılır.[^ruhsat]" (several:
"[^ruhsat, myk]"), and the page's "sources" say what each name stands for:

    {"title": …, "read": the day they were read, "items": {"ruhsat": (title, address), …}}

When the copy is loaded the names become numbers, in the order a reader meets them, each a small link to the list at the
end of the page (templates/partials/_sources.html), and the list stands in that order. So the keys of a section stand in
the order the template prints them. A name without a source, and a source nobody names, are reported by validate.py."""
import re

from django.utils.html import conditional_escape

from .links import Linked, linked, plain

MARK = re.compile(r"\[\^([\w-]+(?:, [\w-]+)*)\]")
SPOKEN = {"en": "Source", "tr": "Kaynak"}        # what a screen reader says before the number


def numbered(page, code):
    known, order = page["sources"]["items"], []

    def number(name):
        if name not in order:
            order.append(name)
        return order.index(name) + 1

    def links(mark):
        names = mark[1].split(", ")
        if not set(names) <= set(known):
            return mark[0]
        numbers = sorted([number(name) for name in names])
        return '<sup class="cite">' + ", ".join(f'<a href="#k{n}" aria-label="{SPOKEN[code]} {n}">{n}</a>' for n in numbers) + "</sup>"

    def walk(node):
        if isinstance(node, dict):
            return {key: walk(value) for key, value in node.items()}
        if isinstance(node, (list, tuple)):
            return type(node)(walk(value) for value in node)
        if not isinstance(node, str) or not MARK.search(node):
            return node
        text = Linked(MARK.sub(links, str(conditional_escape(node))))
        text.plain = MARK.sub("", plain(node))        # what schema.org gets
        return text

    words = walk({key: value for key, value in linked(page, code).items() if key != "sources"})
    return {**words, "sources": {**page["sources"], "items": [known[name] for name in order],
                                 "unused": [name for name in known if name not in order]}}
