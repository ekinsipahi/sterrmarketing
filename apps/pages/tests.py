"""Every page answers in each language it has, says nothing the house rules forbid, and sells with a button."""
import csv
import itertools
import json
import re
import unittest
from html import unescape
from unittest import mock

from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone
from django.utils.html import escape

from apps.core.company import COMPANY
from apps.core.testing import Browser, pressed, stamp_from
from apps.growth import billing, limits, plan
from apps.growth.constants import TERMS_VERSION
from apps.growth.plan import NAMES
from apps.growth.testing import Shop, fields
from apps.growth.ui import ui

from . import site, validate, webplans
from .content import CHROME, LEGAL, PAGES, links
from .models import Lead

OLD_PER_METRIC = ("/instagram-followers/", "/instagram-likes/", "/instagram-comments/", "/instagram-engagement/",
                  "/tr/instagram-takipci/", "/tr/instagram-begeni/", "/tr/instagram-yorum/")


def visible(html):
    html = re.sub(r"<(script|style)\b.*?</\1>", " ", html, flags=re.S | re.I)
    return re.sub(r"<[^>]+>", " ", html)


def schema(html):
    """The page's JSON-LD as {type: [nodes]}."""
    found = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    nodes = {}
    for block in found:
        for node in json.loads(block)["@graph"]:
            nodes.setdefault(node["@type"], []).append(node)
    return nodes


def every_page():
    return [(key, code, path) for key, paths in site.PATHS.items() for code, path in paths.items()]


def google_pages():
    """The pages open to Google: in the sitemap, without noindex."""
    return [(key, code, path) for key, code, path in every_page() if site.indexed(key, code)]


FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def folded(text):
    """Lowercase with the Turkish letters folded, and every run of other characters a single space, so that
    "Instagram'da Takipçi" and "instagram-takipci" compare as words."""
    text = unescape(text).replace("İ", "i").replace("I", "ı").lower().translate(FOLD)
    return " " + re.sub(r"[^a-z0-9]+", " ", text).strip() + " "


def strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for value in node.values():
            yield from strings(value)
    elif isinstance(node, (list, tuple)):       # titles, table rows and questions are tuples in the copy
        for value in node:
            yield from strings(value)


class Pages(TestCase):
    def test_the_copy_follows_the_house_rules(self):
        self.assertEqual(validate.problems(), [])

    def test_every_page_renders_in_each_language_it_has(self):
        for key, code, path in every_page():
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()
                self.assertIn(f'<html lang="{code}"', html)
                self.assertEqual(len(re.findall(r"<h1[ >]", html)), 1)
                self.assertIn(f'<link rel="canonical" href="{settings.SITE_URL}{path}">', html)
                # en, tr and x-default for a page in both languages; none for a page in one, or kept out of Google in one
                both = len(site.PATHS[key]) == 2 and not any((key, c) in site.NOINDEX_IN for c in site.PATHS[key])
                self.assertEqual(html.count('<link rel="alternate" hreflang="'), 3 if both else 0)
                text = visible(html)
                for what, pattern in validate._FORBIDDEN:
                    self.assertIsNone(pattern.search(text), f"{path}: {what}")
                self.assertIsNone(re.search(r"\{[a-z]_[a-z]+\}", html))
                self.assertNotIn("{{", html)

    def test_every_page_says_who_we_are_and_what_it_answers_in_schema(self):
        for key, code, path in every_page():
            with self.subTest(path=path):
                nodes = schema(self.client.get(path).content.decode())
                self.assertEqual(nodes["Organization"][0]["founder"]["name"], COMPANY["founder"])
                page = PAGES[code].get(key, {})
                if page.get("faqs"):
                    self.assertEqual(len(nodes["FAQPage"][0]["mainEntity"]), len(page["faqs"]))
                if key != "home":
                    self.assertEqual(nodes["BreadcrumbList"][0]["itemListElement"][-1]["item"], settings.SITE_URL + path)
                if page.get("guide"):
                    article = nodes["Article"][0]
                    self.assertEqual((article["author"]["name"], article["datePublished"]), (COMPANY["founder"], page["published"]))
                elif page.get("offer"):
                    self.assertEqual(len(nodes["Service"][0]["offers"]), 3)

    def test_the_only_fields_on_the_site_are_the_contact_page_s(self):
        for key, code, path in every_page():
            found = fields(self.client.get(path).content.decode())
            if key == "contact":
                self.assertEqual(len(found), 3, path)      # name, how to answer, and the message
            else:
                self.assertEqual(found, [], path)

    def test_instagram_pages_sell_with_a_button_and_show_the_google_profile(self):
        with mock.patch.object(billing, "enabled", lambda: True):
            for key, code, path in every_page():
                page = PAGES[code].get(key, {})
                if page.get("offer") != "packages" or page.get("guide"):
                    continue
                html = self.client.get(path).content.decode()
                self.assertIn(f'action="{reverse("growth:order")}"', html, path)
                self.assertIn('name="plan" value="rising"', html, path)
                self.assertIn("g.page/r/", html, path)
                self.assertNotIn("/review", html.split("g.page/r/")[1][:40], path)   # the profile, never the write-a-review link

    def test_there_is_one_page_per_platform_not_one_per_metric(self):
        for path in OLD_PER_METRIC:
            self.assertEqual(self.client.get(path).status_code, 404, path)
        for key, anchors in (("promotion", ("package", "followers", "where", "likes", "views", "comments", "engagement", "boost")),
                             ("tiktok", ("package", "followers", "where", "likes", "views", "comments", "promote"))):
            for code in site.LANGS:
                html = self.client.get(site.PATHS[key][code]).content.decode()
                for anchor in anchors:
                    self.assertIn(f'id="{anchor}"', html, (key, code))

    def test_each_platform_page_sells_its_own_platform_and_points_to_the_other(self):
        with mock.patch.object(billing, "enabled", lambda: True):
            for key, platform, other in (("promotion", "instagram", "tiktok"), ("tiktok", "tiktok", "promotion")):
                for code in site.LANGS:
                    html = self.client.get(site.PATHS[key][code]).content.decode()
                    self.assertIn(f'name="platform" value="{platform}"', html, (key, code))
                    self.assertNotIn(f'name="platform" value="{site.PLATFORM_OF[other]}"', html, (key, code))
                    self.assertNotIn("data-pick", html, (key, code))           # no switch: the page is about one platform
                    self.assertIn(f'class="desk__switch" href="{site.PATHS[other][code]}"', html, (key, code))
            self.assertIn('href="/start/?for=tiktok"', self.client.get(site.PATHS["tiktok"]["en"]).content.decode())
            for code in site.LANGS:                                            # the creators page sells both: the switch
                both = self.client.get(site.PATHS["influencer"][code]).content.decode()
                self.assertIn('data-pick-to="tiktok"', both, code)
                self.assertIn('name="platform" value="instagram"', both, code)

    def test_the_trade_pages_are_english_only_and_linked_only_there(self):
        for key in ("plumbers", "electricians", "salons", "beauty"):
            self.assertEqual(list(site.PATHS[key]), ["en"])
            path = site.PATHS[key]["en"]
            self.assertIn(f'href="{path}"', self.client.get(site.PATHS["local"]["en"]).content.decode())
            self.assertNotIn(path, self.client.get(site.PATHS["local"]["tr"]).content.decode())
            # the language switch of a page with no Turkish version leads to the page above it
            self.assertIn(f'href="{site.PATHS["local"]["tr"]}" hreflang="tr"', self.client.get(path).content.decode())

    def test_a_guide_carries_its_author_and_its_dates(self):
        for code, when in (("en", "December 21, 2026"), ("tr", "21 Aralık 2026")):
            html = self.client.get(site.PATHS["g_followers"][code]).content.decode()
            self.assertIn(COMPANY["founder"], html)
            self.assertIn(f'<time datetime="2026-12-21">{when}</time>', html)
            self.assertIn('<meta property="og:type" content="article">', html)
            hub = self.client.get(site.PATHS["guides"][code]).content.decode().split("<footer")[0]
            for key in PAGES[code]["guides"]["list"]:          # a guide kept out of Google has no card on the hub
                self.assertEqual(f'href="{site.PATHS[key][code]}"' in hub, site.indexed(key, code), (key, code))

    def test_a_guide_shows_a_list_only_where_one_is_written(self):
        for code in PAGES:
            for key, page in PAGES[code].items():
                if page.get("guide"):
                    with self.subTest(key=key, code=code):
                        html = self.client.get(site.path(key, code)).content.decode()
                        self.assertNotIn("<b>paras</b>", html)
                        self.assertEqual(html.count('<ul class="guide__list">'), sum(bool(s["items"]) for s in page["sections"]))

    def test_a_guide_shows_its_tables_and_where_its_facts_were_read(self):
        for code in PAGES:
            for key, page in PAGES[code].items():
                if page.get("guide"):
                    with self.subTest(key=key, code=code):
                        html = self.client.get(site.path(key, code)).content.decode()
                        self.assertEqual(html.count("<table"), sum(("rows" in s) + ("calc" in s) for s in page["sections"]))
                        for s in page["sections"]:
                            self.assertEqual({len(row) for row in s.get("rows", ())} - {len(s.get("cols", ()))}, set(), s["h"])
                            for name, url in s.get("sources", ()):
                                self.assertIn(f'{page["read"]}: <a href="{escape(s["sources"][0][1])}"', html)
                                self.assertIn(f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(name)}</a>', html)

    def test_a_text_may_link_to_another_page(self):
        text = links.linked("Tom & Jo: [the map](g_maps) <b>", "tr")
        self.assertEqual(text, f'Tom &amp; Jo: <a href="{site.PATHS["g_maps"]["tr"]}">the map</a> &lt;b&gt;')
        self.assertEqual(links.plain(text), "Tom & Jo: the map <b>")
        self.assertEqual(links.linked("[Plumbers](plumbers)", "tr"), "[Plumbers](plumbers)")      # no such page there: the check reports it
        for key, code, path in every_page():
            self.assertNotIn("](", self.client.get(path).content.decode(), path)

    def test_purchase_pages_and_the_account_stay_out_of_search(self):
        for path in ("/start/", "/tr/basla/", "/order/done/", "/account/login/", "/account/signup/", "/thanks/"):
            self.assertContains(self.client.get(path), "noindex")
        robots = self.client.get("/robots.txt").content.decode()
        for line in ("Disallow: /account/", "Disallow: /order/", "Disallow: /thanks/", "Sitemap:"):
            self.assertIn(line, robots)

    def test_the_sitemap_lists_every_page_open_to_google_once(self):
        xml = self.client.get("/sitemap.xml").content.decode()
        for key, code, path in every_page():
            self.assertEqual(xml.count(f"<loc>{settings.SITE_URL}{path}</loc>"), 1 if site.indexed(key, code) else 0, path)
        self.assertEqual(xml.count("<url>"), len(google_pages()))
        for hidden in ("/start/", "/thanks/", "/account/"):
            self.assertNotIn(hidden, xml)

    def test_light_or_dark_comes_from_the_device(self):
        css = open(settings.BASE_DIR / "static" / "css" / "site.css", encoding="utf-8").read()
        light = re.findall(r'(?:\(prefers-color-scheme: light\) \{ :root:not\(\[data-theme\]\)|:root\[data-theme="light"\]) \{\n(.*?)\n\}', css, re.S)
        self.assertEqual(len(light), 2)
        self.assertEqual(light[0].strip(), light[1].strip())      # without scripts and with them: the same light theme
        js = open(settings.BASE_DIR / "static" / "js" / "site.js", encoding="utf-8").read()
        self.assertIn('addEventListener("change", followDevice)', js)   # the device changes its setting: the page follows at once
        self.assertNotIn("localStorage.setItem", js.split("light or dark")[1].split("menu (phones")[0])  # the switch lasts one visit
        for path, label in ((site.PATHS["home"]["en"], "Switch to light mode"), (site.PATHS["home"]["tr"], "Açık temaya geç")):
            html = self.client.get(path).content.decode()
            head = html.split("</head>")[0]
            self.assertIn("data-theme-toggle", html)
            self.assertIn(label, html)
            # the device's setting is read before the style sheet, so the first paint is already right
            self.assertLess(head.index('matchMedia("(prefers-color-scheme: light)")'), head.index('rel="stylesheet"'))

    def test_every_class_a_page_uses_is_styled(self):
        css = open(settings.BASE_DIR / "static" / "css" / "site.css", encoding="utf-8").read()
        styled = set(re.findall(r"\.([a-zA-Z_][\w-]*)", css))
        hooks = {"closing"}                                        # names a section, styles nothing
        for key, code, path in every_page():
            html = self.client.get(path).content.decode()
            used = {name for value in re.findall(r'class="([^"]*)"', html) for name in value.split()}
            self.assertEqual(used - styled - hooks, set(), path)

    def test_an_unknown_address_is_a_real_404(self):
        self.assertEqual(self.client.get("/instagram-followers-cheap/").status_code, 404)
        self.assertEqual(self.client.get("/tr/yok/").status_code, 404)

    def test_a_section_with_numbers_names_the_pages_they_were_read_on(self):
        for key, code, path in every_page():
            for block in PAGES[code].get(key, {}).get("blocks", []):
                html = self.client.get(path).content.decode() if block.get("sources") else ""
                for name, url in block.get("sources", ()):
                    self.assertIn(f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(name)}</a>', html, path)
                    self.assertIn(f'<p class="src">{escape(block["read"])}: <a ', html, path)


# Kept on the team's computer only.
PHRASES = next((settings.BASE_DIR / "docs" / "keywords").glob("*_keywords.tsv"), settings.BASE_DIR / "docs" / "no-list")


class OneSiteOneSubject(TestCase):
    """This site does not repeat the searches of the company's other site. Every page is open to Google, and none
    carries a phrase from the local list, in what a visitor sees or in its title, descriptions and schema (skipped
    where the list is missing). Three things may stand, each for its own reason; no page is excused as a whole."""

    # What is sold is called this: the buyer picks a package by its name and meets the same name on Stripe, in the
    # account and in the emails. A name stands on the cards and in the tables, never in a title or a heading.
    PACKAGE_NAMES = {folded(name).strip() for name in NAMES.values()}

    # Addresses that were public before the rule. They stay, because a page that moves starts over; their words
    # stand in the address and nowhere on the page. No other address may carry a listed phrase.
    OLD_ADDRESSES = {("promotion", "en"), ("promotion", "tr"), ("tiktok", "en"), ("tiktok", "tr"), ("marketing", "tr"),
                     ("influencer", "en"), ("influencer", "tr"), ("g_cost", "tr")}

    # What both sites sell. Somebody who wants to buy followers, likes or comments may find either of them, each in words
    # of its own. These are the searches the page of a platform answers, and it has to keep saying them.
    SOLD_ON_BOTH = {
        ("promotion", "en"): {
            "buy ig followers", "buy instagram comments", "buy instagram followers", "buy instagram followers that",
            "buy instagram followers that engage", "buy instagram followers that like", "buy instagram likes",
            "buy real instagram followers", "can you buy instagram followers", "instagram followers",
            "instagram followers that engage", "instagram likes", "purchase instagram followers"},
        ("tiktok", "en"): {
            "buy followers on tiktok", "buy tiktok comments", "buy tiktok followers", "buy tiktok followers and likes",
            "buy tiktok likes", "can you buy tiktok followers", "get tiktok followers", "tiktok followers", "tiktok likes"},
        ("promotion", "tr"): {
            "dusmeyen takipci", "instagram begeni", "instagram begeni satin al", "instagram takipci",
            "instagram takipci fiyatlari", "instagram takipci satin al", "instagram yorum satin al", "takipci satin al"},
        ("tiktok", "tr"): {
            "takipci satin al", "tiktok begeni", "tiktok begeni satin al", "tiktok begeni ve takipci satin al",
            "tiktok takipci", "tiktok takipci fiyatlari", "tiktok takipci satin al", "tiktok yorum satin al"},
    }

    # A page that links to one of them prints its heading or its description on the card. It stands there and in no
    # title, heading or description of the page itself.
    ON_A_CARD = {
        ("marketing", "en"): {"buy instagram followers", "instagram followers"},
        ("influencer", "en"): {"buy instagram followers", "instagram followers", "buy tiktok followers", "tiktok followers"},
        ("g_influencer", "en"): {"buy tiktok followers", "tiktok followers"},
        ("marketing", "tr"): {"instagram takipci", "instagram takipci satin al", "takipci satin al"},
        ("influencer", "tr"): {"instagram takipci", "instagram takipci satin al", "takipci satin al", "tiktok takipci",
                               "tiktok takipci satin al"},
        ("g_influencer", "tr"): {"takipci satin al", "tiktok takipci", "tiktok takipci satin al"},
    }

    @classmethod
    def setUpTestData(cls):
        cls.phrases = {}
        if not PHRASES.exists():
            return
        with open(PHRASES, encoding="utf-8") as f:
            for row in csv.DictReader(f, delimiter="\t"):
                cls.phrases.setdefault(row["lang"], set()).add(folded(row["phrase"]).strip())

    def listed(self, code, texts):
        """The phrases of the list that stand in these texts. Each text is read by itself: the end of one and the
        beginning of the next make no phrase."""
        return {p for text in map(folded, texts) for p in self.phrases[code] if f" {p} " in text}

    def described(self, html):
        return re.findall(r'<meta (?:name|property)="(?:description|og:title|og:description)" content="([^"]*)"', html)

    def subject(self, html):
        """What a page is about: its title, its headings and its descriptions."""
        return [*map(visible, re.findall(r"<(?:title|h1|h2)\b.*?</(?:title|h1|h2)>", html, re.S)), *self.described(html)]

    def google_reads(self, html):
        """What a search engine reads of a page, its address aside: the title and the visible words, the descriptions
        and the schema."""
        ld = [text for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
              for text in strings(json.loads(block)) if not text.startswith(settings.SITE_URL)]
        return [visible(html), *self.described(html), *ld]

    @unittest.skipUnless(PHRASES.exists(), "the phrase list is not in the repository")
    def test_the_list_is_there_in_both_languages(self):
        self.assertGreater(len(self.phrases["en"]), 500)
        self.assertGreater(len(self.phrases["tr"]), 100)
        for code, phrase in (("en", "buy instagram followers"), ("en", "small business website design"),
                             ("tr", "instagram takipci satin al"), ("tr", "web sitesi fiyatlari")):
            self.assertIn(phrase, self.phrases[code])

    @unittest.skipUnless(PHRASES.exists(), "the phrase list is not in the repository")
    def test_no_page_open_to_google_repeats_the_other_site(self):
        for key, code, path in google_pages():
            with self.subTest(path=path):
                html = self.client.get(path).content.decode()
                sold, card = self.SOLD_ON_BOTH.get((key, code), set()), self.ON_A_CARD.get((key, code), set())
                self.assertEqual(sorted(self.listed(code, self.google_reads(html)) - self.PACKAGE_NAMES - sold - card), [])
                # what a page is about: its title, its descriptions and its headings hold no package name either
                self.assertEqual(sorted(self.listed(code, self.subject(html)) - sold), [])

    def test_the_page_of_a_platform_says_what_people_search_before_they_buy(self):
        """Every one of its searches stands on the page, and followers, likes and comments each in the title or a heading."""
        def missing(phrases, texts):
            return sorted(phrase for phrase in phrases if not any(f" {phrase} " in text for text in map(folded, texts)))

        for (key, code), sold in self.SOLD_ON_BOTH.items():
            with self.subTest(key=key, code=code):
                html = self.client.get(site.path(key, code)).content.decode()
                self.assertEqual(missing(sold, [visible(html)]), [])
                name = {"promotion": "instagram", "tiktok": "tiktok"}[key]
                heads = {"en": [f"buy {name} {what}" for what in ("followers", "likes", "comments")],
                         "tr": [f"{name} {what} satin al" for what in ("takipci", "begeni", "yorum")]}[code]
                self.assertEqual(missing(heads, self.subject(html)), [])

    @unittest.skipUnless(PHRASES.exists(), "the phrase list is not in the repository")
    def test_no_new_address_carries_a_phrase_of_the_other_site(self):
        self.assertEqual({(key, code) for key, code, path in every_page() if self.listed(code, [path])}, self.OLD_ADDRESSES)

    def test_every_page_is_open_to_google(self):
        """No page says noindex, and each stands in the sitemap."""
        self.assertEqual([(key, code) for key, code, path in every_page() if not site.indexed(key, code)], [])
        listed = re.findall(r"<loc>(.*?)</loc>", self.client.get("/sitemap.xml").content.decode())
        self.assertEqual(sorted(listed), sorted(settings.SITE_URL + path for key, code, path in every_page()))
        for key, code, path in every_page():
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                if site.indexed(key, code):
                    self.assertNotContains(response, 'name="googlebot"')
                else:
                    self.assertContains(response, '<meta name="googlebot" content="noindex, follow">')
                self.assertNotContains(response, 'name="robots"')


class NoTemplatedPages(TestCase):
    """Every page open to Google is written on its own: no two in one language share more than a fifth of their own
    copy, counted in runs of five words over all of it, headings, tables and questions included. The shared parts
    (menu, plans, founder, closing) are not counted."""

    LIMIT = 0.20
    COUNT = 37      # pages open to Google; a new one is a decision, not a side effect

    def test_no_two_pages_open_to_google_are_variants_of_one_another(self):
        runs = {}
        for key, code, path in google_pages():
            page = (LEGAL if key in site.LEGAL_KEYS else PAGES)[code][key]
            words = folded(" ".join(strings(page))).split()
            runs[(key, code)] = {" ".join(words[i:i + 5]) for i in range(len(words) - 4)}
        self.assertEqual(len(runs), self.COUNT)
        for a, b in itertools.combinations(runs, 2):
            if a[1] == b[1]:
                with self.subTest(a=a, b=b):
                    shared = len(runs[a] & runs[b]) / min(len(runs[a]), len(runs[b]))
                    self.assertLessEqual(shared, self.LIMIT)


class OnlyFollowersAreCounted(TestCase):
    """The only number of a package is the monthly range of its followers. Likes and comments come along, usually in
    similar numbers; nobody has counted them, so no text says how many (apps/pages/validate.py finds one that does)."""

    COUNTS = {
        "en": ("{likes} likes a month", "Likes: two or three for every new follower.", "Expect roughly one comment for every ten new followers.",
               "Roughly one new follower in ten has something to say.", "Likes come with the follow: two or three per person.",
               "A thousand new followers leave something like 2,000 to 3,000 likes behind.", "Half of the new followers like the post as well.",
               "A new follower likes the video and one or two more.", "You get as many likes as new followers.", "Starter Creator: Typical likes: 2,000–12,000"),
        "tr": ("{comments} yorum", "Beğeni: her yeni takipçi için iki üç tane.", "Her on yeni takipçiye kabaca bir yorum düşer.",
               "Yeni takipçilerin kabaca onda birinin söyleyecek bir şeyi olur.", "Beğeni takiple birlikte gelir: kişi başına iki üç tane.",
               "1.000 yeni takipçi geride 2.000 ile 3.000 arası bir beğeni bırakır.", "Yeni takipçi iki gönderi daha beğenir.",
               "Bir ayda aynı sayıda beğeni gelir.", "Starter Creator: Tipik yorum: 100–400"),
    }
    MAY_STAND = {
        "en": ("Likes and comments come along with the followers, usually in similar numbers.", "Likes in similar numbers, from the same people",
               "We ask every visitor for a follow, a like and a comment, and each one decides.", "A typical month brings 1,000–4,000 new followers, and likes and comments with them.",
               "Four thousand likes on an account with 600 followers don't add up, and people notice.", "200 likes and 10 comments on an account with 5,000 followers make 4.2%."),
        "tr": ("Takipçilerle birlikte, genelde benzer sayılarda beğeni ve yorum da gelir.", "Benzer sayılarda yorum, gerçek insanlar yazar",
               "Her ziyaretçiden bir takip, bir beğeni ve bir yorum rica ederiz.", "600 takipçili bir hesapta 4.000 beğeni hesabı tutmaz.",
               "5.000 takipçili bir hesapta 200 beğeni ve 10 yorum %4,2 eder."),
    }

    def test_the_check_finds_a_number_of_likes_or_comments_in_both_languages(self):
        for code in site.LANGS:
            for text in self.COUNTS[code]:
                self.assertTrue(validate.number_of_likes(text, code), text)
            for text in self.MAY_STAND[code]:
                self.assertEqual(validate.number_of_likes(text, code), "", text)

    def test_similar_numbers_is_said_with_usually(self):
        for code, sure, usually in (("en", "Likes come along in similar numbers.", "Likes come along, usually in similar numbers."),
                                    ("tr", "Beğeni de benzer sayılarda gelir.", "Beğeni de genelde benzer sayılarda gelir.")):
            self.assertTrue(validate.similar_without_usually(sure, code))
            self.assertFalse(validate.similar_without_usually(usually, code))

    def test_a_package_counts_its_followers_and_nothing_else(self):
        for code, stem in (("en", ("like", "comment")), ("tr", ("beğeni", "yorum"))):
            for package in plan.for_page(code, ui(code)):
                self.assertIn(package["followers"], package["items"][0])
                said = [line for line in package["items"] if any(word in line.lower() for word in stem)]
                self.assertEqual(len(said), 2, said)
                for line in said:
                    self.assertNotRegex(line, r"\d")

    def test_the_days_and_the_cents_on_the_pages_follow_from_the_packages(self):
        """How long 1,000 and 10,000 followers take and what one costs: the monthly ranges over thirty days, and the prices."""
        def days(number, followers):
            return f"{round(number * 30 / followers[1])} to {round(number * 30 / followers[0])} days"

        table = {key: {block.get("id"): block for block in PAGES["en"][key]["blocks"]} for key in ("promotion", "tiktok")}
        cost, thousand = table["promotion"]["cost"], table["tiktok"]["thousand"]
        self.assertIn(f"needs {days(1000, plan.PLANS[0]['followers'])} for the first thousand", cost["lead"])
        for package, instagram, tiktok in zip(plan.PLANS, cost["rows"], thousand["rows"][1:], strict=True):
            price, followers = plan.money(package["price"]), package["followers"]
            dearest, cheapest = (f"{float(package['price']) * 100 / count:.2g}" for count in followers)
            self.assertEqual(instagram, (f"{price} a month", days(1000, followers), days(10000, followers), f"{cheapest} to {dearest} cents"))
            self.assertEqual(tiktok, (f"At {price} a month", f"After {days(1000, followers)}", f"After {days(10000, followers)}"))


class Contact(TestCase):
    """The one form on the pages: a name, one way to answer, and optionally what it is about."""
    client_class = Browser

    def setUp(self):
        cache.clear()

    def send(self, code="en", **data):
        headers = {k: data.pop(k) for k in list(data) if k.startswith("HTTP_")}
        return self.client.post(site.PATHS["contact"][code], {"name": "Ada", "contact": "ada@example.com", **pressed(), **data}, **headers)

    @override_settings(LEAD_NOTIFY_EMAILS=["team@example.com"], GROWTH_NOTIFY_EMAILS=[])
    def test_a_message_is_saved_and_the_team_is_told(self):
        response = self.send(message="Boilers in Leeds", plan="spark")
        self.assertEqual(response.status_code, 302)
        lead = Lead.objects.get()
        self.assertEqual((lead.name, lead.email, lead.phone, lead.plan, lead.amount, lead.paid), ("Ada", "ada@example.com", "", "spark", "$749", False))
        self.assertEqual(mail.outbox[0].to, ["team@example.com"])
        self.assertTrue(mail.outbox[0].subject.startswith("[sterrmarketing.com] "))      # which site the message came from
        self.assertIn("Site: sterrmarketing.com", mail.outbox[0].body)
        self.assertContains(self.client.get(response["Location"]), escape(PAGES["en"]["contact"]["done_title"]))

    def test_a_phone_number_is_as_good_as_an_email(self):
        self.send(code="tr", contact="+90 555 000 00 00")
        lead = Lead.objects.get()
        self.assertEqual((lead.email, lead.phone, lead.lang, lead.message), ("", "+90 555 000 00 00", "tr", ""))

    def test_a_form_with_gaps_comes_back_with_its_errors(self):
        response = self.send(name="", contact="")
        self.assertEqual(response.status_code, 400)
        self.assertContains(response, "data-form-errors", status_code=400)
        self.assertEqual(Lead.objects.count(), 0)

    @override_settings(TURNSTILE_SITE_KEY="0x-site-key", TURNSTILE_SECRET_KEY="0x-secret-key")
    def test_a_page_from_before_a_sign_in_keeps_the_message(self):
        """Its CSRF token is an old one (apps/core/guard.old_form)."""
        browser = Browser(enforce_csrf_checks=True)
        for code in ("en", "tr"):
            for cookie, words in ((False, ui(code)["err_cookies"]), (True, PAGES[code]["contact"]["form"]["again"])):
                if cookie:
                    browser.get(site.PATHS["contact"][code])
                answer = browser.post(site.PATHS["contact"][code], {"name": "Ada", "contact": "ada@example.com", "message": "Boilers in Leeds", "csrfmiddlewaretoken": "x" * 64, **pressed()})
                for shown in (words, "Boilers in Leeds", ui(code)["err_no_script"]):
                    self.assertContains(answer, escape(shown), status_code=400)
                browser.cookies.clear()
        self.assertEqual((Lead.objects.count(), len(mail.outbox)), (0, 0))

    def test_the_trap_drops_a_robot_quietly(self):
        self.assertEqual(self.send(fax="1").status_code, 302)
        self.assertEqual(Lead.objects.count(), 0)

    @override_settings(LEAD_NOTIFY_EMAILS=["team@example.com"], GROWTH_NOTIFY_EMAILS=[])
    def test_bots_are_dropped_quietly_and_nobody_is_mailed(self):
        for data in ({"stamp": "made-up"}, {"message": "Visit http://a.example http://b.example http://c.example www.d.example"}):
            self.assertEqual(self.send(**data)["Location"], f"{reverse('pages:done')}?lang=en", data)
        self.assertEqual(self.client.post(site.PATHS["contact"]["en"], {"name": "Ada", "contact": "ada@example.com", **pressed()},
                                          HTTP_USER_AGENT="curl/8.5").status_code, 302)
        self.assertEqual((Lead.objects.count(), len(mail.outbox)), (0, 0))

    def test_a_message_sent_too_quickly_comes_back_with_what_was_typed(self):
        response = self.send(message="A site for my bakery", stamp=stamp_from(0.5))
        self.assertContains(response, escape(PAGES["en"]["contact"]["form"]["again"]), status_code=400)
        self.assertContains(response, "A site for my bakery", status_code=400)
        self.assertEqual(Lead.objects.count(), 0)
        self.assertEqual(self.send(message="A site for my bakery").status_code, 302)   # the next press goes through

    def test_messages_from_one_address_are_limited(self):
        from . import views
        for _ in range(views.RATE_LIMIT):
            self.assertEqual(self.send(HTTP_CF_CONNECTING_IP="203.0.113.9").status_code, 302)
        response = self.send(HTTP_CF_CONNECTING_IP="203.0.113.9", HTTP_X_FORWARDED_FOR="10.1.2.3")
        self.assertContains(response, escape(PAGES["en"]["contact"]["form"]["rate"]), status_code=400)
        self.assertEqual(Lead.objects.count(), views.RATE_LIMIT)

    def test_a_plan_s_ask_button_says_what_the_message_is_about(self):
        html = self.client.get(site.contact_url("en", "momentum")).content.decode()
        self.assertIn(escape(PAGES["en"]["contact"]["about_plan"].replace("{name}", "Momentum")), html)
        self.assertIn('name="plan" value="momentum"', html)


class WebsitePlans(Shop):
    """The website plans' buttons. The way through the account is the same as for a package (apps/growth/test_purchase.py)."""

    def test_the_website_buttons_check_for_bots_too(self):
        local = site.PATHS["local"]["en"]
        self.member()
        self.assertEqual(self.order_plan(back=local, fax="1")["Location"], local)                               # the trap: quietly back
        self.assertEqual(self.order_plan(back=local, HTTP_USER_AGENT="Go-http-client/1.1")["Location"], local)  # a program
        for data in ({"stamp": stamp_from(0.1)}, {"cf-turnstile-response": ""}, {"cf-turnstile-response": self.web.token("contact")}):
            self.assertEqual(self.order_plan(back=local, **data)["Location"], local + "?error=again#plans", data)
        self.assertEqual(self.stripe.calls, [])
        self.assertSays(self.client.get(local + "?error=again"), "err_again", whatsapp=False)
        self.web.down = True
        with self.assertLogs("apps.core.turnstile", "WARNING"):
            self.assertEqual(self.order_plan(back=local)["Location"], local + "?error=later#plans")
        self.web.down = False
        for _ in range(limits.PRESSES_AN_HOUR):
            self.order_plan(back=local, client=self.client_class())
        self.assertEqual(self.order_plan(back=local)["Location"], local + "?error=rate#plans")
        self.assertSays(self.client.get(local + "?error=rate"), "err_rate")
        self.assertEqual(self.stripe.calls, [])

    def test_a_signed_in_customer_goes_straight_to_stripe(self):
        for key in ("websites", "local", "plumbers"):
            html = self.client.get(site.PATHS[key]["en"]).content.decode()
            self.assertIn(f'action="{reverse("pages:plan_checkout")}"', html, key)
            self.assertEqual(fields(html), [], key)
        self.member()
        local = site.PATHS["local"]["en"]
        response = self.order_plan(plan="momentum", back=local, source_page="/guides/")
        asked = self.stripe.pages[-1]
        self.assertEqual((response.status_code, response["Location"]), (303, asked.url))
        self.assertEqual((asked.metadata["plan"], asked.metadata["source_page"], asked.cancel_url), ("momentum", "/guides/", f"{settings.SITE_URL}{local}?canceled=1#plans"))
        self.assertTrue(asked.metadata["terms"].startswith(TERMS_VERSION))
        # a return address that is not a page of ours is not trusted
        self.order_plan(back="https://elsewhere.example/")
        self.assertEqual(self.stripe.pages[-1].cancel_url, f"{settings.SITE_URL}{site.PATHS['websites']['en']}?canceled=1#plans")
        # an unknown plan, and Turkish (lira and an invoice), go to the contact page
        self.assertEqual(self.order_plan(plan="nope")["Location"], site.PATHS["contact"]["en"])
        self.assertEqual(self.order_plan(lang="tr")["Location"], site.contact_url("tr", "spark"))
        self.assertEqual(len(self.stripe.pages), 2)
        # nothing of ours is written for a plan before it is paid: Stripe brings it back in the webhook
        self.assertFalse(Lead.objects.exists())
        self.event("checkout.session.completed", self.stripe.pay(asked).to_dict())
        lead = Lead.objects.get()
        self.assertEqual((lead.paid, lead.plan, lead.email, lead.stripe_customer_id, lead.source_page), (True, "momentum", "buyer@example.com", asked.customer, "/guides/"))

    def test_where_plans_are_not_paid_online_each_card_leads_to_the_contact_page(self):
        html = self.client.get(site.PATHS["websites"]["tr"]).content.decode()
        self.assertNotIn(f'action="{reverse("pages:plan_checkout")}"', html)
        for key in webplans.KEYS:
            self.assertIn(f'href="{site.contact_url("tr", key)}"', html)
        self.assertIn("+ KDV", html)

    def test_a_buyer_who_left_stripe_is_told_nothing_was_charged(self):
        from .content import CHROME
        self.assertContains(self.client.get(site.PATHS["websites"]["en"] + "?canceled=1"), escape(CHROME["en"]["web_canceled"]))

    def test_a_plan_is_sold_under_this_sites_name(self):
        self.member()
        for price in ("price_web_1", ""):                     # the price setup_stripe made; before it has run, an inline one
            with mock.patch.object(billing, "price_by_key", return_value=price) as by_key:
                self.order_plan()
            by_key.assert_called_once_with("sterrmarketing_website_spark_monthly_usd", 74900)
            asked = self.stripe.pages[-1]
            self.assertEqual(asked.branding_settings, {"display_name": "Sterr Marketing"})
            line = asked.line_items[0]
            self.assertEqual(line.get("price", ""), price)
            if not price:
                self.assertEqual(line["price_data"]["unit_amount"], 74900)

    def test_notified_means_that_an_email_left(self):
        lead = Lead.objects.create(name="Ada", email="ada@example.com", plan="spark", lang="en", paid=True, amount="$749 / ay")
        for change in ({"EMAIL_BACKEND": "django.core.mail.backends.console.EmailBackend", "LEAD_NOTIFY_EMAILS": ["owner@example.com"]},
                       {"LEAD_NOTIFY_EMAILS": [], "GROWTH_NOTIFY_EMAILS": []}):
            with override_settings(**change), mock.patch("sys.stdout"):
                self.assertFalse(webplans.notify(lead))
            lead.refresh_from_db()
            self.assertFalse(lead.notified, change)
        with override_settings(LEAD_NOTIFY_EMAILS=["owner@example.com"]):
            self.assertTrue(webplans.notify(lead))
        lead.refresh_from_db()
        self.assertTrue(lead.notified)
        self.assertEqual(mail.outbox[-1].reply_to, ["ada@example.com"])

    def test_the_team_hears_when_a_card_fails_and_when_a_plan_is_cancelled_or_ends(self):
        from apps.growth import views as growth
        lead = Lead.objects.create(name="Ada", email="ada@example.com", plan="spark", lang="en", paid=True, amount="$749 / ay",
                                   stripe_subscription_id="sub_web_1")
        end = int(timezone.now().timestamp()) + 86400
        at_stripe = {"id": "sub_web_1", "status": "active", "current_period_end": end}

        def event(**changes):
            at_stripe.update(changes)
            growth._on_subscription(dict(at_stripe))

        with override_settings(LEAD_NOTIFY_EMAILS=["owner@example.com"], GROWTH_NOTIFY_EMAILS=[]), \
                mock.patch.object(billing, "retrieve_subscription", lambda sub_id: dict(at_stripe)):
            event()                                          # nothing changed that the team must hear
            self.assertFalse(mail.outbox)
            growth._on_invoice_failed({"subscription": "sub_web_1"})
            event(cancel_at=end)                             # in Stripe's portal
            event()                                          # the same news a second time
            event(cancel_at=None)
            event(status="canceled")
            growth._on_subscription({"id": "sub_of_another_site", "status": "canceled"})
        self.assertEqual([m.subject.split("Web sitesi planı ")[1] for m in mail.outbox],
                         ["ÖDEME ALINAMADI: Ada", "iptal edildi, dönem sonunda biter: Ada", "iptal geri alındı: Ada", "BİTTİ: Ada"])
        lead.refresh_from_db()
        self.assertEqual(len(lead.note.splitlines()), 4)

    def test_a_paid_plan_is_recorded_once(self):
        session = {"id": "cs_web_1", "payment_status": "paid", "subscription": "sub_web_1", "customer": "cus_web_1",
                   "metadata": {"app": webplans.APP, "plan": "spark"},
                   "customer_details": {"name": "Ada", "email": "ada@example.com", "phone": "+447700900123"},
                   "custom_fields": [{"key": "business", "text": {"value": "Ada Plumbing"}}]}
        webplans.on_paid(session)
        webplans.on_paid(session)
        lead = Lead.objects.get()
        self.assertEqual((lead.paid, lead.plan, lead.business, lead.stripe_customer_id), (True, "spark", "Ada Plumbing", "cus_web_1"))
        self.assertContains(self.client.get(reverse("pages:done") + "?paid=1"), escape(PAGES["en"]["contact"]["paid_title"]))
