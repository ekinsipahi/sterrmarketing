"""What opening a salon costs, on the reader's own numbers: the calculator in the Turkish guide. The page prints the
worked example with its answers; when a button is pressed the script (static/js/site.js) does the same sums with the start
values, steps and constants the page carries. Whole numbers only, so the two always agree."""

VAT = 20                # percent, inside the price of a visit
INSURANCE = 13212       # lira a month: the owner's lowest premium in 2027, paid on time (law 5510, article 81)
WAGE = 52311            # lira a month: what an employee on the minimum wage costs the employer in 2027
DAYS = 26               # working days a month

# name: (the example, one press, smallest, largest)
ROWS = {
    "deposit": (2, 1, 0, 3), "fitout": (100000, 5000, 0, 5000000), "devices": (100000, 10000, 0, 5000000),
    "stock": (25000, 1000, 0, 1000000), "papers": (25000, 1000, 0, 1000000),
    "rent": (25000, 1000, 0, 1000000), "staff": (0, 1, 0, 20), "own": (40000, 1000, 0, 1000000), "other": (20000, 1000, 0, 1000000),
    "price": (1000, 50, 50, 50000), "supplies": (100, 10, 0, 50000), "reserve": (300000, 10000, 0, 10000000),
}
COUNTED = ("deposit", "staff")      # a number of something; the others are lira


def sums(v):
    """The answers for one set of numbers. `visits` is None when a visit does not pay for its own supplies; `day` and
    `months` are in tenths."""
    monthly = v["rent"] + INSURANCE + v["staff"] * WAGE + v["own"] + v["other"]
    once = v["rent"] * (v["deposit"] + 1) + v["fitout"] + v["devices"] + v["stock"] + v["papers"]
    left = v["price"] * 100 - v["supplies"] * (100 + VAT)
    visits = -(-monthly * (100 + VAT) // left) if left > 0 else None
    return {"once": once, "capital": once + v["reserve"], "monthly": monthly, "visits": visits,
            "day": -(-visits * 10 // DAYS) if visits else None, "months": v["reserve"] * 10 // monthly}


def dots(n):
    return f"{n:,}".replace(",", ".")


def tenths(n):
    """52 → "5,2", 30 → "3"."""
    return dots(n // 10) + (f",{n % 10}" if n % 10 else "")


def answers(v):
    """The same, as they stand on the page."""
    found = sums(v)
    return {name: "" if n is None else tenths(n) if name in ("day", "months") else dots(n) if name == "visits" else f"{dots(n)} ₺"
            for name, n in found.items()}


def card(words):
    """The calculator of a page: its words with the numbers of the example filled in."""
    example = {name: row[0] for name, row in ROWS.items()}
    out, groups = answers(example), []
    for title, rows, total in words["groups"]:
        lines = []
        for name, label in rows:
            if name == "insurance":         # a fact, not a choice: no buttons
                lines.append({"label": label, "shown": f"{dots(INSURANCE)} ₺"})
                continue
            start, step, low, high = ROWS[name]
            lines.append({"name": name, "label": label, "start": start, "step": step, "low": low, "high": high,
                          "counted": name in COUNTED, "shown": str(start) if name in COUNTED else f"{dots(start)} ₺"})
        groups.append({"title": title, "rows": lines, "total": {"name": total[0], "label": total[1], "shown": out[total[0]]} if total else None})
    return {**words, "groups": groups, "out": out, "vat": VAT, "insurance": INSURANCE, "wage": WAGE, "days": DAYS}
