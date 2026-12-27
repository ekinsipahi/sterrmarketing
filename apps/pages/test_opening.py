"""The Turkish guide to opening a beauty salon: its sums, its sources, its lists, and the way to it."""
import csv
import json
import random
import re
import shutil
import subprocess
import unittest
from datetime import date
from html import unescape
from pathlib import Path
from urllib.parse import urlsplit

from django.conf import settings
from django.test import SimpleTestCase, TestCase
from django.utils.html import escape

from . import opening, site, validate
from .content import PAGES, links
from .content.sources import numbered
from .tests import fields, folded, schema, visible

GUIDE, PATH = PAGES["tr"]["g_salon"], site.PATHS["g_salon"]["tr"]
SEARCHES = settings.BASE_DIR / "docs" / "keywords" / "beauty-salons-2026-12-27.tsv"      # kept on the team's computer only
NODE = shutil.which("node") or next(map(str, Path.home().glob(".nvm/versions/node/*/bin/node")), "")
EXAMPLE = {name: row[0] for name, row in opening.ROWS.items()}
# Whose word counts for what the guide says about law, fees and rules.
OFFICIAL = (".gov.tr", "support.google.com")


class Sums(SimpleTestCase):
    def test_the_example_by_hand(self):
        found = opening.sums(EXAMPLE)
        self.assertEqual(found["once"], 3 * 25000 + 100000 + 100000 + 25000 + 25000)      # two rents down, the first month, the rest
        self.assertEqual(found["capital"], 325000 + 300000)
        self.assertEqual(found["monthly"], 25000 + 13212 + 0 + 40000 + 20000)
        # a visit of 1,000 with the tax in it leaves 1,000 / 1.2 - 100 = 733.33; 98,212 / 733.33 = 133.9
        self.assertEqual(found["visits"], 134)
        self.assertEqual((found["day"], found["months"]), (52, 30))                       # 134 / 26 = 5.15, 300,000 / 98,212 = 3.05
        self.assertEqual(opening.answers(EXAMPLE), {"once": "325.000 ₺", "capital": "625.000 ₺", "monthly": "98.212 ₺", "visits": "134",
                                                    "day": "5,2", "months": "3"})

    def test_the_visits_pay_the_month_and_one_less_does_not(self):
        for price, supplies, staff in ((1000, 100, 0), (650, 80, 2), (50, 0, 0), (2500, 2000, 5)):
            found = opening.sums({**EXAMPLE, "price": price, "supplies": supplies, "staff": staff})
            left = price / 1.2 - supplies
            self.assertGreaterEqual(found["visits"] * left + 1e-6, found["monthly"])
            self.assertLess((found["visits"] - 1) * left, found["monthly"])

    def test_a_price_below_its_supplies_pays_nothing(self):
        self.assertEqual(opening.answers({**EXAMPLE, "price": 120, "supplies": 100})["visits"], "")
        self.assertIsNone(opening.sums({**EXAMPLE, "price": 50, "supplies": 100})["day"])

    @unittest.skipUnless(NODE, "node is not installed here")
    def test_the_script_does_the_same_sums(self):
        js = (settings.BASE_DIR / "static" / "js" / "site.js").read_text(encoding="utf-8")
        found = re.search(r"var salonAnswers = (function .*?\n  \});?\n", js, re.S).group(1).rstrip(";")
        pick = random.Random(1)
        cases = [EXAMPLE, {**EXAMPLE, "price": 50}] + [
            {name: min(high, low + step * pick.randrange(0, 60)) for name, (start, step, low, high) in opening.ROWS.items()} for _ in range(400)]
        cases += [{name: row[end] for name, row in opening.ROWS.items()} for end in (2, 3)]        # every number at its end
        known = {"vat": str(opening.VAT), "insurance": str(opening.INSURANCE), "wage": str(opening.WAGE), "days": str(opening.DAYS)}
        script = f"const f = {found}; console.log(JSON.stringify({json.dumps(cases)}.map(v => f(v, {json.dumps(known)}))))"
        run = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60, check=True)
        for case, got in zip(cases, json.loads(run.stdout), strict=True):
            self.assertEqual(got, opening.answers(case), case)


class Sources(SimpleTestCase):
    def test_names_become_numbers_in_the_order_they_are_read(self):
        page = {"note": "A & B.[^b]", "sections": [{"h": "x", "paras": ["[Map](g_maps), then.[^a, b]", "No source."]}], "faqs": [("q", "Yes.[^c]")],
                "sources": {"title": "S", "items": {"a": ("A", "https://a"), "b": ("B", "https://b"), "c": ("C", "https://c"), "d": ("D", "https://d")}}}
        found = numbered(page, "tr")
        one = '<a href="#k1" aria-label="Kaynak 1">1</a>'
        self.assertEqual(found["note"], f'A &amp; B.<sup class="cite">{one}</sup>')
        self.assertEqual(found["sections"][0]["paras"][0], f'<a href="{site.PATHS["g_maps"]["tr"]}">Map</a>, then.<sup class="cite">{one}, '
                                                           '<a href="#k2" aria-label="Kaynak 2">2</a></sup>')
        self.assertEqual(links.plain(found["sections"][0]["paras"][0]), "Map, then.")
        self.assertEqual(found["sections"][0]["paras"][1], "No source.")
        self.assertEqual(([title for title, url in found["sources"]["items"]], found["sources"]["unused"]), (["B", "A", "C"], ["d"]))

    def test_a_name_that_stands_for_nothing_stays_and_is_reported(self):
        page = {"note": "A.[^a] B.[^a, nobody]", "sources": {"items": {"a": ("A", "https://a")}}}
        self.assertIn("[^a, nobody]", numbered(page, "tr")["note"])
        PAGES["tr"]["test"] = {**numbered(page, "tr"), "sources": {"items": [], "unused": ["a"]}}
        self.addCleanup(PAGES["tr"].pop, "test")
        found = "\n".join(validate.problems())
        self.assertIn("tr pages test.note: a source that is not in the list", found)
        self.assertIn("tr test: no sentence names the source 'a'", found)

    def test_law_and_fees_come_from_official_texts(self):
        for title, address, *seller in GUIDE["sources"]["items"]:
            host = urlsplit(address)
            self.assertEqual(host.scheme, "https", title)
            self.assertEqual(host.netloc.endswith(OFFICIAL), not seller, title)      # a seller's price is marked as a seller's


class Page(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.html = cls.client_class().get(PATH).content.decode()

    def test_every_number_leads_to_its_source(self):
        items = re.findall(r'<li id="k(\d+)"><a href="([^"]+)" target="_blank" rel="([^"]+)">(.*?)</a></li>', self.html)
        self.assertEqual([int(n) for n, *_ in items], list(range(1, len(GUIDE["sources"]["items"]) + 1)))
        for (n, url, rel, title), (name, address, *seller) in zip(items, GUIDE["sources"]["items"], strict=True):
            self.assertEqual((unescape(url), unescape(title), rel), (address, name, "noopener nofollow" if seller else "noopener"))
        named = [int(n) for n in re.findall(r'href="#k(\d+)"', self.html)]
        self.assertEqual(list(dict.fromkeys(named)), list(range(1, len(items) + 1)))      # first met in the order of the list
        self.assertIn(escape(GUIDE["sources"]["read"]), self.html)
        self.assertNotIn("[^", self.html)

    def test_the_calculator_is_a_worked_example_without_fields(self):
        card = self.html.split('class="till"')[1].split('class="till__note"')[0]
        self.assertEqual(fields(self.html), [])
        rows = re.findall(r'<tr data-row="(\w+)" data-value="(\d+)" data-step="(\d+)" data-low="(\d+)" data-high="(\d+)"', card)
        self.assertEqual({name: tuple(map(int, numbers)) for name, *numbers in rows}, opening.ROWS)
        self.assertEqual(len(re.findall(r'<button type="button" data-by="-?1" aria-label="[^"]+">', card)), 2 * len(rows))
        shown = dict(re.findall(r'data-out="(\w+)">([^<]+)<', card))
        self.assertEqual(shown, opening.answers(EXAMPLE))
        for name, value in (("vat", opening.VAT), ("insurance", opening.INSURANCE), ("wage", opening.WAGE), ("days", opening.DAYS)):
            self.assertIn(f'data-{name}="{value}"', self.html)
        # what the table above it and the notes say is what the sums use
        text = visible(self.html).replace("\u00a0", " ")
        for words in (f"{opening.dots(opening.INSURANCE)} ₺", f"{opening.dots(opening.WAGE)} ₺", f"yüzde {opening.VAT} KDV", f"ayda {opening.DAYS} iş günü"):
            self.assertIn(words, text)

    def test_the_lists_can_be_ticked_and_printed(self):
        lists = [s["todo"] for s in GUIDE["sections"] if "todo" in s]
        self.assertEqual(self.html.count('class="todo__box"'), sum(len(todo["items"]) for todo in lists))
        self.assertEqual(self.html.count("data-print="), sum("print" in todo for todo in lists))
        for word, items in (("on adımdır", lists[1]["items"]), ("beş soruda", lists[3]["items"])):      # the text says how many
            self.assertIn(word, visible(self.html))
            self.assertEqual(len(items), {"on": 10, "beş": 5}[word.split()[0]])

    def test_what_machines_read_is_the_text_without_its_marks(self):
        nodes = schema(self.html)
        for question, (asked, answer) in zip(nodes["FAQPage"][0]["mainEntity"], GUIDE["faqs"], strict=True):
            self.assertEqual((question["name"], question["acceptedAnswer"]["text"]), (asked, links.plain(answer)))
            self.assertNotRegex(question["acceptedAnswer"]["text"], r"[<\[]|\w\d+$")
        self.assertEqual(nodes["Article"][0]["dateModified"], GUIDE["updated"])
        self.assertLessEqual(date.fromisoformat(GUIDE["published"]), date.fromisoformat(GUIDE["updated"]))

    def test_the_way_to_it(self):
        """The first card of the guides, the footer of every Turkish page, and a sentence on the three pages next to it."""
        hub = self.client.get(site.PATHS["guides"]["tr"]).content.decode().split("<main")[1].split("<footer")[0]
        self.assertEqual(re.findall(r'<a href="(/tr/rehber/[^"]+)"', hub)[0], PATH)
        for key in ("g_maps", "g_cost", "local"):
            text = self.client.get(site.PATHS[key]["tr"]).content.decode().split("<main")[1].split("<footer")[0]
            self.assertIn(f'<a href="{PATH}">güzellik salonu', text, key)
        self.assertIn(f'href="{PATH}"', self.client.get(site.PATHS["home"]["tr"]).content.decode().split("<footer")[1])
        # Turkish only: no English page names it, and the switch leads to the English guides
        self.assertIn(f'href="{site.PATHS["guides"]["en"]}" hreflang="en"', self.html)
        self.assertNotIn(PATH, self.client.get(site.PATHS["guides"]["en"]).content.decode())

    @unittest.skipUnless(SEARCHES.exists(), "the searches are not in the repository")
    def test_the_searches_stand_word_for_word(self):
        with open(SEARCHES, encoding="utf-8") as f:
            rows = [row for row in csv.DictReader(f, delimiter="\t") if row["page"] == PATH]
        self.assertGreater(len(rows), 20)
        text = folded(visible(self.html.split("<main")[1].split("<footer")[0]))
        self.assertEqual([row["search"] for row in rows if folded(row["search"]) not in text], [])
        main = next(row["search"] for row in rows if row["role"] == "main")
        for place in ("".join(GUIDE["h1"]), GUIDE["title"]):
            self.assertIn(folded(main), folded(place))
