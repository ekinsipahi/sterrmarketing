"""The page for beauty salons (its sums, its buttons, its ads, its sources) and the page for hair: two subjects that
stay apart."""
import csv
import datetime
import json
import re
import shutil
import subprocess
import unittest
from html import unescape
from pathlib import Path
from unittest import mock
from urllib.parse import urlsplit

from django.conf import settings
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from apps.growth.views import agree_label

from . import site, validate, views, week
from .content import CHROME, PAGES
from .tests import fields, folded, strings, visible

BEAUTY, HAIR = PAGES["en"]["beauty"], PAGES["en"]["salons"]
SEARCHES = settings.BASE_DIR / "docs" / "keywords" / "beauty-salons-2026-12-27.tsv"      # kept on the team's computer only
NODE = shutil.which("node") or next(map(str, Path.home().glob(".nvm/versions/node/*/bin/node")), "")
REFUND = "No customers in 90 days? Your money back."
# Whose word counts for what the page says about rules.
OFFICIAL = {"support.google.com", "transparency.meta.com", "www.fcc.gov", "barbercosmo.ca.gov"}


def block(page, name):
    return next(b for b in page["blocks"] if b.get("id") == name)


def static_file(*path):
    return settings.BASE_DIR.joinpath("static", *path).read_text(encoding="utf-8")


class Sums(SimpleTestCase):
    def test_the_sums_are_the_ones_the_page_explains(self):
        # 8 gaps at $55: 440 a week, 52 weeks in 12 months; a regular comes 52 / 3 times a year
        self.assertEqual(week.sums(55, 3, 8), {"price": "$55", "weeks": 3, "empty": 8, "month": "$1,907", "regulars": 24,
                                               "year": "$953", "visits": 14, "open": 35})
        self.assertEqual(week.sums(400, 12, 20)["month"], "$34,667")
        self.assertEqual((week.whole(97.5), week.whole(97.49)), (98, 97))         # halves up, like the browser
        self.assertGreaterEqual(14 * 55, week.PLAN)
        self.assertLess(13 * 55, week.PLAN)
        self.assertTrue(week.pays(week.sums(55, 3, 8)))
        self.assertFalse(week.pays(week.sums(30, 4, 4)))                          # 25 visits for the plan, 17 empty: do it yourself

    def test_the_words_carry_the_same_numbers(self):
        told = block(BEAUTY, "numbers")
        self.assertIn(f"you need {week.EMPTY * 52} new people a year", told["lead"])
        self.assertIn(f"you need {week.sums(*week.TREATMENTS['gel'], week.EMPTY)['regulars']}.", told["lead"])
        self.assertTrue(told["cols"][1].startswith(f"{week.EMPTY} empty a week"))
        self.assertEqual(told["rows"][0], ("Gel nails, $55 every 3 weeks", "$1,907", 24, "$953"))
        self.assertEqual(len(told["rows"]), len(week.TREATMENTS))
        self.assertEqual({key for key, name in BEAUTY["week"]["treatments"]}, set(week.TREATMENTS))

    def test_the_week_is_whole_and_its_gaps_open_one_by_one(self):
        turns = []
        for day, blocks in BEAUTY["week"]["days"]:
            self.assertEqual(sum(hours for what, hours, turn in blocks), len(BEAUTY["week"]["hours"]), day)
            turns += [turn for what, hours, turn in blocks if turn]
            self.assertFalse([b for b in blocks if b[2] and (b[1] != 1 or not b[0])], day)       # a gap is one appointment
        self.assertEqual(sorted(turns), list(range(1, week.LIMITS["empty"][1] + 1)))

    @unittest.skipUnless(NODE, "node is not installed here")
    def test_the_script_does_the_same_sums(self):
        found = re.search(r"var weekSums = (function .*?\n  \});", static_file("js", "site.js"), re.S).group(1)
        cases = [(price, weeks, empty) for price in (10, 15, 30, 55, 65, 90, 95, 100, 110, 250, 400)
                 for weeks in range(2, 13) for empty in range(2, 21)]
        script = f"const f = {found}; console.log(JSON.stringify({json.dumps(cases)}.map(c => f(c[0], c[1], c[2], {week.PLAN}))))"
        run = subprocess.run([NODE, "-e", script], capture_output=True, text=True, timeout=60, check=True)
        for case, got in zip(cases, json.loads(run.stdout), strict=True):
            self.assertEqual(got, week.sums(*case), case)


class BeautyPage(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.html = cls.client_class().get(site.PATHS["beauty"]["en"]).content.decode()
        cls.text = " ".join(unescape(visible(cls.html)).split())

    def test_the_card_stands_without_a_script(self):
        card = self.html.split("data-week ")[1].split("data-spoken")[0]
        self.assertEqual(card.count("is-empty"), week.EMPTY + 1)                  # the gaps, and one in the key
        for words in ("$1,907 a month is what 8 empty appointments a week are worth at $55.",
                      "24 regulars, each back every 3 weeks, would fill them.",
                      "$953 a year is what one of those regulars is worth to you.",
                      "costs as much as 14 of these visits. You have about 35 empty a month."):
            self.assertIn(words, self.text)
        self.assertEqual(fields(self.html), [])
        for button in re.findall(r"<button[^>]*>", card):
            self.assertIn('type="button"', button)
        self.assertEqual(len(re.findall(r'data-by="-?1" aria-label="[^"]+"', card)), 6)
        self.assertEqual(card.count('aria-pressed="true"'), 1)
        self.assertIn('role="status"', card)                                      # the sums are spoken, politely

    def test_twelve_weeks_say_what_to_do_what_it_takes_and_how_to_tell(self):
        weeks = [w for when, what, some in block(BEAUTY, "weeks")["phases"] for w in some]
        self.assertEqual([w[0] for w in weeks], list(range(1, 13)))
        for n, title, text, takes, worked in weeks:
            self.assertTrue(all((title, text, takes, worked)), n)
        self.assertEqual(self.html.count("data-done>"), 12)

    def test_the_ads_fit_where_they_run_and_the_salon_is_invented(self):
        ads = block(BEAUTY, "ads")
        for head in ads["search"]["heads"]:
            self.assertLessEqual(len(head), 30, head)
        for line in ads["search"]["lines"]:
            self.assertLessEqual(len(line), 90, line)
        self.assertRegex(ads["search"]["url"], r"^[\w-]+\.example/")              # an address nobody can own
        self.assertEqual({ads["search"]["name"], ads["text"]["name"], block(BEAUTY, "screen")["phone"]["name"]}, {"Your Salon"})
        self.assertIn("invented", ads["lead"])
        self.assertIn("invented", block(BEAUTY, "screen")["lead"])

    def test_every_rule_has_its_official_source(self):
        for name in ("weeks", "screen", "ads", "refused"):
            part = block(BEAUTY, name)
            self.assertIn(f"{part['read']}:", self.text)
            for title, url in part["sources"]:
                self.assertEqual(urlsplit(url).scheme, "https")
                self.assertIn(urlsplit(url).hostname, OFFICIAL)
                self.assertIn(f'<a href="{url}" target="_blank" rel="noopener">{title}</a>', self.html)

    def test_the_year_says_what_to_do_this_month(self):
        with mock.patch.object(timezone, "localdate", lambda: datetime.date(2027, 1, 9)):
            html = self.client.get(site.PATHS["beauty"]["en"]).content.decode()
        now = unescape(visible(html.split('class="year__now"')[1].split('class="year"')[0]))
        self.assertIn("January", now)
        self.assertIn("Say it now Valentine's Day and Mother's Day, Weddings", " ".join(now.split()))
        self.assertIn("It fills Courses of facials and waxing", " ".join(now.split()))
        for what, how, say, full in block(BEAUTY, "year")["rows"]:
            self.assertTrue(say and full and not set(say) & set(full), what)

    def test_the_parts_named_at_the_top_are_there(self):
        for name, label in BEAUTY["jump"]:
            self.assertIn(f'id="{name}"', self.html)
        self.assertIn(f'id="{BEAUTY["hero_link"][0][1:]}"', self.html)

    @override_settings(GROWTH_PAYMENTS=True, STRIPE_SECRET_KEY="sk_test_x", STRIPE_WEBHOOK_SECRET="whsec_x")
    def test_the_plan_buttons_say_what_a_press_means(self):
        """Elsewhere the terms stand in the hero, beside the first plan buttons. Here the appointment book has that place."""
        html = self.client.get(site.PATHS["beauty"]["en"]).content.decode()
        plans = html.split('id="plans"')[1].split("</section>")[0]
        self.assertEqual(plans.count("data-buy"), 3)
        for words in (CHROME["en"]["web_start_note"], agree_label("en")):
            self.assertIn(words, plans)

    def test_both_themes_come_from_the_variables(self):
        part = static_file("css", "site.css").split("/* ---------- beauty salons:")[1].split("/* ----------")[0]
        self.assertEqual(re.findall(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgb|hsl)a?\([^)]*\)", part), [])


class Drawings(SimpleTestCase):
    def test_the_day_is_whole_and_its_room_is_where_the_words_say(self):
        part = block(HAIR, "chairs")
        room = []
        for who, say, blocks in part["day"]["chairs"]:
            at = 0
            for what, quarters, kind in blocks:
                if kind == "is-empty":       # a slot with room shows the time it begins, and the day begins at nine
                    self.assertEqual(what, f"{(9 + at // 4 - 1) % 12 + 1}" + (f":{at % 4 * 15}" if at % 4 else ""))
                    room.append((who, what, quarters))
                at += quarters
            self.assertEqual(at, 4 * len(part["day"]["hours"]), who)
        self.assertEqual([(who, what) for who, what, quarters in room], [("Joined in spring", time) for time in ("10", "12", "4:30")])
        self.assertEqual(sum(quarters for who, what, quarters in room), 14)                # three and a half hours
        self.assertEqual([say for who, say, blocks in part["day"]["chairs"]], ["full", "full", "3½ hours of room"])
        self.assertIn("room at ten, at noon and at half past four", part["paras"][0])

    def test_every_number_on_a_drawn_phone_has_its_note(self):
        for part in (block(BEAUTY, "screen"), block(HAIR, "barber")):
            self.assertEqual([line[4] for line in part["phone"]["lines"] if line[4]], [str(n + 1) for n in range(len(part["notes"]))])
            self.assertIn("invented", part["lead"])


class TwoSalonPages(TestCase):
    def test_no_sentence_stands_on_both(self):
        def sentences(page):
            return {folded(s).strip() for text in strings(page) for s in re.split(r"(?<=[.?:;])\s", text.replace(REFUND, "")) if len(s.split()) > 3}
        self.assertEqual(sentences(BEAUTY) & sentences(HAIR), set())

    def test_each_keeps_to_its_own_searches(self):
        def subject(page):
            return folded(" ".join([page["title"], page["description"], "".join(page["h1"]), page["lede"],
                                    *("".join(b["title"]) for b in page["blocks"] if isinstance(b.get("title"), tuple))]))
        for word in (" hair ", " barber ", " barbers "):
            self.assertNotIn(word, subject(BEAUTY))
        for word in (" beauty ", " nail ", " nails ", " lash ", " lashes ", " brow ", " brows ", " esthetician "):
            self.assertNotIn(word, subject(HAIR))

    def test_each_leads_to_the_other_and_other_pages_lead_to_both(self):
        beauty, hair = site.PATHS["beauty"]["en"], site.PATHS["salons"]["en"]
        body = lambda path: self.client.get(path).content.decode().split("<footer")[0]
        self.assertIn(f'href="{hair}"', body(beauty))
        self.assertIn(f'href="{beauty}"', body(hair))
        self.assertIn(f'<a href="{beauty}">beauty salon</a>', body(site.PATHS["local"]["en"]))        # from a sentence
        self.assertIn(f'<a href="{beauty}">beauty salons</a>', body(site.PATHS["g_maps"]["en"]))
        self.assertIn(f'href="{beauty}"', body(site.PATHS["websites"]["en"]))

    @unittest.skipUnless(SEARCHES.exists(), "the list of searches is not in the repository")
    def test_every_search_stands_word_for_word_on_its_page(self):
        with open(SEARCHES, encoding="utf-8") as f:
            rows = [r for r in csv.DictReader(f, delimiter="\t") if r["role"] in ("main", "must", "keeps", "new, must")]
        pages = {site.PATHS[key]["en"]: key for key in ("beauty", "salons")}
        for row in rows:
            if row["page"] in pages:
                page = PAGES["en"][pages[row["page"]]]
                with self.subTest(search=row["search"]):
                    self.assertIn(folded(row["search"]), folded(" ".join(strings(page))))
                    if row["role"] == "main":
                        self.assertIn(folded(row["search"]), folded(page["title"]))
                        self.assertIn(folded(row["search"]), folded("".join(page["h1"])))


class LinksInSentences(SimpleTestCase):
    def test_words_in_brackets_become_a_link_and_the_rest_is_escaped(self):
        out = views._linked({"a": ["5 < 6, see [hair & beards](salons)"], "b": "Hi [name], (call) me", "n": 3}, "en")
        self.assertEqual(out["a"][0], f'5 &lt; 6, see <a href="{site.PATHS["salons"]["en"]}">hair &amp; beards</a>')
        self.assertEqual((out["b"], out["n"]), ("Hi [name], (call) me", 3))
        self.assertFalse(hasattr(out["b"], "__html__"))                          # left to the template to escape

    def test_a_link_to_nowhere_is_found(self):
        broken = {**HAIR, "blocks": [{"kind": "prose", "title": ("a", "b"), "paras": ["[x](nowhere)", "[y](beauty)"]}], "lede": "[z](beauty)"}
        with mock.patch.dict(PAGES["en"], {"salons": broken}):
            found = [p for p in validate.problems() if p.startswith("en salons")]
        self.assertEqual(len(found), 2, found)
        self.assertIn("'nowhere'", " ".join(found))
        self.assertIn("lede", " ".join(found))
