"""The sums on the page for beauty salons (content/en_beauty.py): what the empty appointments of a week are worth, how
many regulars fill them, and what one regular brings in a year. Arithmetic on the numbers a visitor sets, nothing we
know about the market: the prices and weeks below are the examples the buttons start with.

static/js/site.js does the same sums while the buttons are pressed (weekSums); a test holds the two together."""
from . import webplans

# The treatments on the buttons: example price of a visit in dollars, weeks between two visits.
TREATMENTS = {"gel": (55, 3), "lash": (65, 3), "brows": (30, 4), "facial": (90, 4), "wax": (50, 5)}
START, EMPTY = "gel", 8                     # what the card shows first; appointments that stay empty in a week
LIMITS = {"price": (10, 400), "weeks": (2, 12), "empty": (2, 20)}
PLAN = webplans.PRICES["spark"]["usd"]      # our smallest plan: how many visits pay for it


def whole(n):
    """The nearest whole number, halves up: Math.round in the browser."""
    return int(n + 0.5)


def money(n):
    return f"${whole(n):,}"


def sums(price, weeks, empty):
    """Everything the sentences say, ready to print."""
    return {
        "price": money(price), "weeks": weeks, "empty": empty,
        "month": money(price * empty * 52 / 12),
        "regulars": empty * weeks,
        "year": money(52 / weeks * price),
        "visits": -(-PLAN // price),
        "open": whole(empty * 52 / 12),
    }


def say(sentence, values):
    for name, value in values.items():
        sentence = sentence.replace("{" + name + "}", str(value))
    return sentence


def pays(values):
    """Whether the empty visits of a month could pay for the plan at all."""
    return values["visits"] <= values["open"]


def table(words):
    """The worked examples, for everybody and for browsers without scripts: one row per treatment, EMPTY gaps a week."""
    rows = []
    for key, name in words["treatments"]:
        s = sums(*TREATMENTS[key], EMPTY)
        rows.append((say(words["example"], {"name": name, **s}), s["month"], s["regulars"], s["year"]))
    return rows


def card(words):
    """The card before anybody presses a button: the first treatment, EMPTY gaps, every sentence filled in.
    `words`: the page's "week" (its sentences, treatments and days)."""
    price, weeks = TREATMENTS[START]
    now = {"price": price, "weeks": weeks, "empty": EMPTY}
    values = sums(**now)
    return {
        "plan": PLAN, "empty": EMPTY, "price": values["price"],
        "treatments": [{"name": name, "price": TREATMENTS[key][0], "weeks": TREATMENTS[key][1], "on": key == START}
                       for key, name in words["treatments"]],
        "steps": [{"what": what, "name": name, "less": less, "more": more, "value": now[what], "shown": values[what],
                   "min": LIMITS[what][0], "max": LIMITS[what][1]} for what, name, less, more in words["steps"]],
        "answers": [{"what": what, "value": values[what], "say": sentence, "text": say(sentence, values)}
                    for what, sentence in words["answers"]],
        "pays": say(words["pays"] if pays(values) else words["pays_not"], values),
    }
