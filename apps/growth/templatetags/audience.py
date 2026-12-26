from django import template

from apps.growth import audience

register = template.Library()


@register.inclusion_tag("growth/_audience.html")
def audience_chart(gu, notice=False):
    """The chart of who is in the network, by language. `notice`: with the red sentence above it (the order page)."""
    names, pct = gu["audience_langs"], gu["audience_pct"].replace(" ", "\u00a0")   # "56 %" never breaks in two
    rows = audience.slices(names, gu["audience_other"], pct)
    return {"rows": rows, "gu": gu, "top": rows[0], "notice": notice,
            "note": gu["audience_note"].replace("{max}", audience.biggest_hidden(names, pct))}
