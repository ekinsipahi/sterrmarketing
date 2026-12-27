"""The pages' copy, per language, with prices and ranges filled in from the code that charges them."""
from apps.growth import plan
from apps.pages import webplans, week

from . import en, tr
from .links import linked
from .sources import numbered

_SOURCES = {"en": en, "tr": tr}


def _values(code):
    by = plan.PLAN_BY_KEY
    values = {f"p_{k}": plan.money(by[k]["price"]) for k in by}
    values.update({f"r_{k}": plan.span(by[k]["followers"], code) for k in by})
    values.update({f"w_{k}": webplans.amount(k, code) for k in webplans.KEYS})
    return values


def _fill(node, values):
    if isinstance(node, str):
        for key, value in values.items():
            node = node.replace("{" + key + "}", value)
        return node
    if isinstance(node, dict):
        return {k: _fill(v, values) for k, v in node.items()}
    if isinstance(node, (list, tuple)):
        return type(node)(_fill(v, values) for v in node)
    return node


def _table(code, name):
    """Rows of the likes / comments table of a page: package, typical followers, typical likes or comments."""
    from apps.growth.ui import ui

    names = ui(code)
    return [(names[f"plan_{p['key']}"], plan.span(p["followers"], code), plan.span(p[name], code)) for p in plan.PLANS]


def _calculated(pages):
    """A guide's section may carry the calculator (apps/pages/opening.py): its words get the numbers of the example."""
    from apps.pages import opening

    for page in pages.values():
        for section in page.get("sections", []):
            if "calc" in section:
                section["calc"] = opening.card(section["calc"])


def _load(code):
    source, values = _SOURCES[code], _values(code)
    pages = _fill(source.PAGES, values)
    for page in pages.values():
        for block in page.get("blocks", []):
            if block.get("rows") in ("likes_table", "comments_table"):
                block["rows"] = _table(code, block["rows"].split("_")[0])
            elif block.get("rows") == "regulars_table":
                block["rows"] = week.table(page["week"])
        # Without this a template that asks a section for its "items" gets Python's dict.items, not the list.
        for section in page.get("sections", []) if page.get("guide") else ():
            section.setdefault("items", [])
    _calculated(pages)
    pages = {key: numbered(page, code) if "sources" in page else page for key, page in pages.items()}
    return _fill(source.CHROME, values), pages, _fill(source.LEGAL, values)


CHROME, PAGES, LEGAL = {}, {}, {}
for _code in _SOURCES:
    CHROME[_code], PAGES[_code], LEGAL[_code] = _load(_code)
    PAGES[_code] = linked(PAGES[_code], _code)
