"""House rules for the copy, checked by `python manage.py check_copy` and by the tests.

Every string a visitor can read (pages, legal pages, shared site strings, the purchase and the account area)
is checked for words we never use and for a number of likes or comments; titles and descriptions for length; the two
languages for selling the same thing on a page they share; and every address for having a page, every link a target."""
import re

from apps.growth.ui import UI

from . import site
from .content import CHROME, LEGAL, OLD_TABLES, PAGES
from .content.links import LINK, plain

TITLE_MAX, DESCRIPTION_MAX = 60, 155

# (what it is, pattern). Case-insensitive.
FORBIDDEN = [
    ("search-engine jargon", r"\b(seo|aeo|geo)\b"),
    ("a guarantee", r"guarant|garanti"),
    ("'free'", r"\bfree\b|ücretsiz|bedava"),
    ("the delivery network's name", r"linksterr"),
    ("a reply-time promise", r"within \d+ ?(hours?|minutes?|hrs?)|\b\d+ ?saat içinde|\b\d+ ?dakika içinde|same[- ]day reply|aynı gün (dönüş|yanıt)"),
    ("instant delivery as a promise", r"instant (delivery|followers) (in|within)|anında teslim"),
    ("asking for a password", r"(enter|give us|send us|share) your (instagram |tiktok )?password|şifrenizi (girin|gönderin|paylaşın)"),
    ("gender targeting", r"\b(female|male) followers\b|kadın takipçi|erkek takipçi"),
    ("crypto", r"\b(bitcoin|crypto|kripto|usdt)\b"),
]
_FORBIDDEN = [(what, re.compile(pattern, re.I)) for what, pattern in FORBIDDEN]

# Followers are the only number of a package. Likes and comments come along, "usually in similar numbers": nobody has
# counted them, so no text says how many we bring, in figures or in words. Reported is a sentence that speaks of likes or
# comments and of our packages, and counts. Other numbers may stand: a bot's 4,000 likes, the arithmetic of an engagement
# rate, a study with its source. In the patterns "#" is a number or a range (2,000 to 3,000; two or three).
_NUMBER = {
    "en": r"\d[\d.,]*(?: ?k\b| hundred| thousand)?|one|two|three|four|five|six|seven|eight|nine|ten|twenty|fifty|(?:hundred|thousand|dozen)s?(?: of)?",
    "tr": r"\d[\d.,]*(?: ?bin| ?yüz)?|iki|üç|dört|beş|altı|yedi|sekiz|dokuz|on|yirmi|otuz|kırk|elli|yüz|bin|onlarca|yüzlerce|binlerce",
}
_RANGE = {"en": r" ?(?:–|-|to|or|and) ?", "tr": r" ?(?:–|-|ile|ila|veya|ya da|) ?"}
_ABOUT = {"en": r"\blikes?\b|\bcomments?\b|something to say", "tr": r"beğen|yorum|söyleyecek"}
_OURS = {
    "en": r"\b(?:packages?|starter|rising|pro|months?|monthly|typical(?:ly)?|expect|new followers?|visitors?"
          r"|(?:every|each|per) (?:follower|person)|we (?:bring|send|add|deliver))\b",
    "tr": r"paket|\b(?:starter|rising|pro)\b|\bay(?:da|ın|lar)?\b|aylık|tipik|bekle|yeni takipçi|ziyaretçi"
          r"|(?:kişi|takipçi) başına|\bher (?:kişi|takipçi)|getir|bırak",
}
_HOW_MANY = {
    "en": (
        r"(?!one likes)#(?: (?!follow|people|person|visitor|account|post|video|reel|who\b|that\b|million|billion|fake|bought)[\w'’-]+){0,2}"
        r" (?:likes|comments?)\b",                                                             # 2,000 to 3,000 likes
        r"\b(?:one|1|a single) like\b",
        r"\b(?:likes|comments)\b(?: [\w+]+){0,3} ?[:=(] ?(?:(?:about|around|roughly|some) )?#\b",   # typical likes: 2,000–3,000
        r"(?<![$£€\d.,])# (?:per|(?:for|from) (?:every|each|one|a)) (?:# )?(?:new )?(?:follower|person|visitor)",  # two or three per person
        r"\blikes? (?:.{0,60} )?# (?:more|others|posts|videos)\b",                             # likes one or two more
        r"\b(?:one|1) (?:(?:new )?(?:follower|person|visitor) )?(?:in|out of) (?:every )?#\b",  # one new follower in ten
        r"\bevery (?:second|third|fourth|fifth|tenth) (?:new )?(?:follower|person|visitor)",
        r"(?:\bhalf|%|\bpercent) of (?:them|these|the|your|our)\b",
        r"\b(?:as many|(?:the same|an equal) number of|equal numbers of) (?:likes|comments)\b|\bin (?:equal|the same) numbers?\b",
    ),
    "tr": (
        r"#(?: arası(?:nda)?)?(?: bir)?(?: (?!takipçi|kişi|hesap|gönderi|video|paylaşım|ziyaretçi|saniye|dakika|saat|gün|milyon|milyar|sahte)\w+)?"
        r" (?:beğeni|yorum)",                                                                  # 2.000 ile 3.000 arası bir beğeni
        r"(?:beğeni|yorum)\w*(?: \w+){0,2} ?[:=(] ?(?:(?:yaklaşık|ortalama|kabaca) )?#\b",         # tipik beğeni: 2.000–3.000
        r"\bher (?:yeni )?(?:takipçi|kişi|ziyaretçi)\w*(?: (?:için|başına|yaklaşık|kabaca|ortalama|en az))* #\b",  # her yeni takipçi için 2–3
        r"\b(?:kişi|takipçi|ziyaretçi) başına(?: (?:yaklaşık|kabaca|ortalama|en az))? (?:bir|#)\b",
        r"\bher # (?:yeni )?(?:takipçi|kişi|ziyaretçi)",                                       # her on yeni takipçiye bir yorum
        r"#['’]?[dt][ae] (?:bir|iki|üç)",                                                      # onda biri
        r"# (?:gönderi|video|paylaşım)\w* (?:daha )?beğen",                                    # iki gönderi daha beğenir
        r"\byarısı|\byüzde #|% ?\d",
        r"\b(?:aynı sayıda|eşit sayıda|bir o kadar|takipçi (?:sayısı )?kadar) (?:beğeni|yorum)",
    ),
}


def _any(patterns, code):
    number = _NUMBER[code]
    return re.compile("|".join(patterns).replace("#", rf"\b(?:{number})(?:{_RANGE[code]}(?:{number}))?"), re.I)


_HOW_MANY = {code: _any(patterns, code) for code, patterns in _HOW_MANY.items()}
_ABOUT, _OURS = ({code: re.compile(pattern, re.I) for code, pattern in rule.items()} for rule in (_ABOUT, _OURS))
# "In similar numbers" is what we believe, not what we counted: a sentence says "usually". The short package lines needn't.
_SIMILAR = {"en": re.compile("similar numbers", re.I), "tr": re.compile("benzer sayı", re.I)}
_USUALLY = {"en": re.compile(r"\busually\b", re.I), "tr": re.compile(r"\bgenel(?:de|likle)\b|\bçoğu zaman\b", re.I)}

# The fields that name other pages. "keys" and "trades" may name pages only one language has: they
# are left out where they don't exist. The others are buttons and must lead somewhere.
MUST_EXIST, MAY_EXIST = {"parent", "to", "related", "list", "key"}, {"keys", "trades"}
# What a page has to say the same way in both languages.
SAME_IN_BOTH = ("offer", "guide", "published")


def _strings(node, path=""):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for key, value in node.items():
            yield from _strings(value, f"{path}.{key}" if path else str(key))
    elif isinstance(node, (list, tuple)):
        for i, value in enumerate(node):
            yield from _strings(value, f"{path}[{i}]")


def _read_together(node, path=""):
    """Every text as a reader takes it in: a title in two parts, a list item with its text and a question with its answer
    as one line, a table's cell with its row and its column."""
    if isinstance(node, str):
        yield path, plain(node)
    elif isinstance(node, dict):
        if node.get("cols") and isinstance(node.get("rows"), (list, tuple)):
            for i, row in enumerate(node["rows"]):
                for col, cell in list(zip(node["cols"], row))[1:]:
                    yield f"{path}.rows[{i}]", f"{plain(row[0])}: {col}: {plain(cell)}"
        for key, value in node.items():
            yield from _read_together(value, f"{path}.{key}" if path else str(key))
    elif isinstance(node, (list, tuple)):
        if isinstance(node, tuple) and len(node) == 2 and all(isinstance(value, str) for value in node):
            yield path, f"{plain(node[0]).rstrip(' ?:')}: {plain(node[1])}"
        for i, value in enumerate(node):
            yield from _read_together(value, f"{path}[{i}]")


def _sentences(text):
    return re.split(r"(?<=[.!?]) ", " ".join(text.split()))


def number_of_likes(text, code):
    """The words that say how many likes or comments we bring, or "" when a text doesn't."""
    if re.search(r"\{(?:likes|comments)\}", text):          # a figure that the code would fill in
        return text
    for sentence in _sentences(text):
        if _ABOUT[code].search(sentence) and _OURS[code].search(sentence):
            counted = _HOW_MANY[code].search(sentence)
            if counted:
                return counted[0].strip()
    return ""


def similar_without_usually(text, code):
    return any(_SIMILAR[code].search(s) and not _USUALLY[code].search(s) for s in _sentences(text))


def _shape(node):
    """The structure of a text without its words: what must match between the languages."""
    if isinstance(node, dict):
        return {key: _shape(value) for key, value in node.items()}
    if isinstance(node, (list, tuple)):
        return [_shape(value) for value in node]
    return type(node).__name__ if not isinstance(node, str) else "str"


def _targets(node):
    """Every page another page points to: (the key that points, the page it names)."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in MUST_EXIST | MAY_EXIST and isinstance(value, (str, list, tuple)):
                for target in ([value] if isinstance(value, str) else value):
                    yield key, target
            else:
                yield from _targets(value)
    elif isinstance(node, (list, tuple)):
        for value in node:
            yield from _targets(value)


def _diff(a, b, path):
    if isinstance(a, dict) and isinstance(b, dict):
        for key in sorted(set(a) | set(b)):
            if key not in a or key not in b:
                yield f"{path}.{key}: only in {'tr' if key not in a else 'en'}"
            else:
                yield from _diff(a[key], b[key], f"{path}.{key}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            yield f"{path}: {len(a)} items in en, {len(b)} in tr"
        else:
            for i, (x, y) in enumerate(zip(a, b)):
                yield from _diff(x, y, f"{path}[{i}]")
    elif a != b:
        yield f"{path}: {a} in en, {b} in tr"


def problems():
    """Every broken rule as a line of text. Empty when the copy is clean."""
    found = []
    sources = {}
    for code in PAGES:
        sources[f"{code} pages"] = PAGES[code]
        sources[f"{code} legal"] = LEGAL[code]
        sources[f"{code} site"] = CHROME[code]
        sources[f"{code} ui"] = UI[code]
    for name, tree in sources.items():
        for path, text in _strings(tree):
            for what, pattern in _FORBIDDEN:
                m = pattern.search(text)
                if m:
                    found.append(f"{name} {path}: {what} ({m.group(0)!r})")
            if re.search(r"\{[a-z]_[a-z]+\}", text):
                found.append(f"{name} {path}: an unfilled placeholder in {text[:60]!r}")
            if LINK.search(text):
                found.append(f"{name} {path}: a link to a page that is not there ({LINK.search(text).group(0)!r})")
            if "[^" in text:
                found.append(f"{name} {path}: a source that is not in the list, in {text[-60:]!r}")
    for code in PAGES:
        for name in (f"{code} {part}" for part in ("pages", "legal", "site", "ui")):
            told = set()
            for path, text in _read_together(sources[name]):
                number = number_of_likes(text, code)
                if number and number not in told:
                    told.add(number)
                    found.append(f"{name} {path}: a number of likes or comments ({number!r}); only followers are counted")
                if name == f"{code} pages" and similar_without_usually(text, code):
                    found.append(f"{name} {path}: 'similar numbers' without 'usually': nobody has counted the likes and comments")
        for key, page in PAGES[code].items():
            for i, block in enumerate(page.get("blocks", [])):
                if block.get("rows") in OLD_TABLES:
                    found.append(f"{code} {key}.blocks[{i}]: {block['rows']!r} is gone, only followers are counted")
    for code in PAGES:
        for group in (PAGES[code], LEGAL[code]):
            for key, page in group.items():
                title, description = page.get("title", ""), page.get("description", "")
                if not title or len(title) > TITLE_MAX:
                    found.append(f"{code} {key}: title is {len(title)} characters (1-{TITLE_MAX})")
                if not description or len(description) > DESCRIPTION_MAX:
                    found.append(f"{code} {key}: description is {len(description)} characters (1-{DESCRIPTION_MAX})")
        titles = [p.get("title") for g in (PAGES[code], LEGAL[code]) for p in g.values()]
        for title in {t for t in titles if titles.count(t) > 1}:
            found.append(f"{code}: the title {title!r} is used on more than one page")
    # Every address has a page and every page an address; every link names a page that exists.
    for key, paths in site.PATHS.items():
        for code in paths:
            if key not in PAGES[code] and key not in LEGAL[code]:
                found.append(f"{code}: no page is written for the address of {key!r}")
    for code in PAGES:
        for key in set(CHROME[code]["nav"]) ^ set(site.PATHS):
            found.append(f"{code} site: the menu names and the addresses disagree about {key!r}")
        for key, page in PAGES[code].items():
            if not site.has(key, code):
                found.append(f"{code} {key}: a page without an address")
            for path, text in _strings(page):
                for target in re.findall(r"\]\((\w+)\)", text):
                    if not re.match(r"(blocks|sections)\[", path):
                        found.append(f"{code} {key} {path}: a link in a sentence works only in a block or a guide's section")
                    elif not site.has(target, code):
                        found.append(f"{code} {key} {path}: a sentence links to {target!r}, which has no {code} page")
            for via, target in _targets(page):
                if target not in site.PATHS:
                    found.append(f"{code} {key}: {via!r} names {target!r}, which is not a page")
                elif via in MUST_EXIST and not site.has(target, code):
                    found.append(f"{code} {key}: {via!r} leads to {target!r}, which has no {code} page")
            for source in page.get("sources", {}).get("unused", ()):
                found.append(f"{code} {key}: no sentence names the source {source!r}")
    # A page is its language's own: its own searches, so its own number of sections and questions. What both languages
    # must agree on is what a page sells and where its buttons lead (the trade pages are English only).
    for key in PAGES["en"]:
        if site.has(key, "tr"):
            for field in SAME_IN_BOTH:
                a, b = PAGES["en"][key].get(field), PAGES["tr"][key].get(field)
                if a != b:
                    found.append(f"{key}: {field!r} is {a!r} in en and {b!r} in tr")
    for name, en, tr in (("legal", LEGAL["en"], LEGAL["tr"]), ("site", CHROME["en"], CHROME["tr"]), ("ui", UI["en"], UI["tr"])):
        found.extend(_diff(_shape(en), _shape(tr), name))
    return found
