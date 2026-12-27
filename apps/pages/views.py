"""The public pages. Each is a key in content.PAGES; site.PATHS says where it lives in each language.

Three kinds of page share one template (pages/service.html): a package page (its buttons open the payment for
an Instagram or a TikTok package; see site.PLATFORM_OF), a website page (its buttons open the payment for a plan)
and a plain one. A guide has its own
template. The only form on the site is the contact page's."""
import json
import logging
import re
from datetime import date, timedelta

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.template.loader import render_to_string
from django.templatetags.static import static
from django.urls import reverse
from django.utils import formats, timezone, translation
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.views.decorators.http import require_POST

from apps.core import guard
from apps.core.company import COMPANY
from apps.core.net import client_ip
from apps.growth import plan
from apps.growth.views import agree_label, order_context, see_other, start_path

from . import site, webplans, week
from .content import LEGAL, PAGES
from .forms import ContactForm
from .models import Lead

logger = logging.getLogger(__name__)
TEMPLATES = {"home": "pages/home.html", "websites": "pages/websites.html", "about": "pages/about.html",
             "contact": "pages/contact.html", "guides": "pages/guides.html"}
# The bot check's limits (apps/core/guard.py). Messages an hour from one address, with the page's script and
# without it; then the whole site, past which the form pauses for an hour. Website plan presses (each opens a
# Stripe page) the same way. A message with more links than this is advertising, not a customer.
RATE_LIMIT, NO_SCRIPT_LIMIT, FLOOD = 6, 2, 40
WEB_LIMIT, WEB_NO_SCRIPT_LIMIT, WEB_FLOOD = 8, 3, 60
MAX_LINKS = 3
CONTACT_FAST = 2.0      # seconds: even with the browser filling the fields, a person takes longer
WEB_ERRORS = {"payment": "web_pay_error", "rate": "web_rate", "again": "web_again"}


def _cards(keys, lang, t, open_only=False):
    """Other pages as cards: their menu name, their headline and what they are about. On a page open to Google
    (open_only) there is no card for a page kept out of it (site.NOINDEX)."""
    return [{"key": k, "url": site.PATHS[k][lang], "label": t["nav"][k], "p": PAGES[lang][k]} for k in keys
            if site.has(k, lang) and (site.indexed(k, lang) or not open_only)]


def _crumbs(key, p, lang, t):
    """Home / the page above it, if any / this page. [(label, url)], the last without a url."""
    if key == "home":
        return []
    trail = [(t["breadcrumb_home"], site.PATHS["home"][lang])]
    parent = p.get("parent")
    if parent and site.has(parent, lang):
        trail.append((t["nav"][parent], site.PATHS[parent][lang]))
    return trail + [(t["nav"][key], "")]


LINK = re.compile(r"\[([^\[\]]+)\]\((\w+)\)")      # "[words](page key)" in a block or a guide's section: a link to that page


def _linked(node, lang):
    """The copy with the links of its sentences in place. A text with a link is escaped here, because the template then
    prints it as it stands; every other text is left alone."""
    if isinstance(node, str):
        return mark_safe(LINK.sub(lambda m: f'<a href="{site.PATHS[m[2]][lang]}">{m[1]}</a>', escape(node))) if LINK.search(node) else node
    if isinstance(node, dict):
        return {key: _linked(value, lang) for key, value in node.items()}
    if isinstance(node, (list, tuple)):
        return type(node)(_linked(value, lang) for value in node)
    return node


def _blocks(p, lang, t, open_only=False):
    """A page's sections with their links resolved. A block that only links to pages this language doesn't
    have (the trade pages, in Turkish), or only to pages kept out of Google on a page open to it, is left out."""
    out = []
    for block in p.get("blocks", []):
        block = _linked(block, lang)
        if block.get("to") and site.has(block["to"], lang):
            block["to_url"] = site.PATHS[block["to"]][lang]
        if block["kind"] == "links":
            block["cards"] = _cards(block["keys"], lang, t, open_only)
            if not block["cards"]:
                continue
        if block["kind"] == "work":
            block["items"] = PAGES[lang]["websites"]["work"]
        if block.get("months"):         # the year: what to say this month, and what fills
            now = timezone.localdate().month
            block["now"] = {"month": now, "name": block["months"][now - 1], "say": [r[0] for r in block["rows"] if now in r[2]], "full": [r[0] for r in block["rows"] if now in r[3]]}
        out.append(block)
    return out


def _web(request, lang):
    """What the website plan cards need."""
    return {"web_plans": webplans.for_page(lang), "web_pays_online": webplans.pays_online(lang), "web_vat": lang == "tr",
            "web_checkout": reverse("pages:plan_checkout"), "agree_label": agree_label(lang),
            "web_canceled": request.GET.get("canceled") == "1", "web_error": WEB_ERRORS.get(request.GET.get("error"), "")}


def _context(request, key, lang):
    ctx = site.shell(lang, key)
    t = ctx["t"]
    p = (LEGAL if key in site.LEGAL_KEYS else PAGES)[lang][key]
    open_only = site.indexed(key, lang)
    ctx.update({
        "p": p,
        "canonical_url": settings.SITE_URL + site.PATHS[key][lang],
        "alternates": site.alternates(key),
        "lowest_price": plan.money(plan.LOWEST),
        "breadcrumbs": _crumbs(key, p, lang, t),
        "related": _cards(p.get("related", []), lang, t, open_only),
        "blocks": _blocks(p, lang, t, open_only),
        "offer": p.get("offer", ""),
    })
    if p.get("week"):
        ctx["week"] = week.card(p["week"])
    if not open_only:
        ctx["googlebot"] = "noindex, follow"     # site.NOINDEX: Google only, other search engines and AI assistants may show it
    if ctx["offer"] != "packages":
        # The header's button: "Start" opens the Instagram and TikTok packages, so it is kept for the pages that
        # sell them; everywhere else it is the way to write to us.
        ctx["top_cta"] = {"url": ctx["contact_url"], "label": t["write_to_us"]}
    if ctx["offer"] == "packages":
        platform = site.PLATFORM_OF.get(key)
        ctx.update(order_context(request, lang, platform))
        ctx["buybar"] = not p.get("guide")
        if platform:
            # The header button, the buy bar and the closing go to "Choose your package" for this platform; the
            # buy box ends with the way to the other platform's page.
            other = "tiktok" if platform == "instagram" else "instagram"
            ctx["start_url"] = start_path(lang, platform)
            ctx["other_platform"] = {"label": t["other_platform"][platform], "url": site.PATHS[site.PLATFORM_PAGE[other]][lang]}
    elif ctx["offer"] == "webplans":
        ctx.update(_web(request, lang))
    ctx["schema_json"] = _schema(ctx, key, lang)
    return ctx


def _schema(ctx, key, lang):
    """The page as schema.org JSON-LD: who we are, what is offered and at what price, the questions answered,
    the trail to the page, and for a guide the article with its author and dates."""
    p, url, origin = ctx["p"], ctx["canonical_url"], settings.SITE_URL
    org_id = f"{origin}/#org"
    founder = {"@type": "Person", "@id": f"{origin}/#founder", "name": COMPANY["founder"],
               "sameAs": [f"https://www.instagram.com/{COMPANY['founder_instagram']}/"]}
    graph = [{
        "@type": "Organization", "@id": org_id, "name": COMPANY["brand"], "legalName": COMPANY["legal_name"], "url": f"{origin}/",
        "logo": origin + static("img/apple-touch-icon.png"), "foundingDate": COMPANY["founded"], "founder": founder,
        "address": {"@type": "PostalAddress", "streetAddress": COMPANY["street"], "addressLocality": COMPANY["locality"],
                    "postalCode": COMPANY["postal_code"], "addressCountry": COMPANY["country"]},
        "sameAs": [COMPANY["google_profile"]],
    }]
    headline = "".join(p["h1"]) if isinstance(p.get("h1"), (list, tuple)) else p.get("h1", "")
    if key == "home":
        graph.append({"@type": "WebSite", "@id": f"{origin}/#site", "url": f"{origin}/", "name": COMPANY["brand"],
                      "publisher": {"@id": org_id}, "inLanguage": list(site.LANGS)})
    if p.get("guide"):
        graph.append({
            "@type": "Article", "headline": headline, "description": p["description"], "inLanguage": lang,
            "datePublished": p["published"], "dateModified": p["updated"], "mainEntityOfPage": url,
            "image": origin + static("img/og.png"), "author": founder, "publisher": {"@id": org_id},
        })
    elif ctx["offer"] == "packages":
        graph.append({
            "@type": "Service", "name": headline, "serviceType": ctx["t"]["service_type"][site.PLATFORM_OF.get(key, "both")],
            "provider": {"@id": org_id},
            "areaServed": "Worldwide", "url": url,
            "offers": [{"@type": "Offer", "name": pl["name"], "price": pl["value"], "priceCurrency": "USD"} for pl in ctx["plans"]],
        })
    elif ctx["offer"] == "webplans":
        graph.append({
            "@type": "Service", "name": headline, "serviceType": ctx["t"]["nav"]["websites"], "provider": {"@id": org_id},
            "areaServed": "Worldwide", "url": url,
            "offers": [{"@type": "Offer", "name": pl["name"], "price": pl["value"], "priceCurrency": "TRY" if lang == "tr" else "USD"}
                       for pl in ctx["web_plans"]],
        })
    if p.get("faqs"):
        graph.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faqs"]]})
    if ctx["breadcrumbs"]:
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": label, "item": (origin + link) if link else url}
            for i, (label, link) in enumerate(ctx["breadcrumbs"], 1)]})
    # "<" is escaped so no string can close the script element it is printed in.
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")


def page(request, key, lang):
    if key == "contact":
        return contact(request, lang)
    ctx = _context(request, key, lang)
    p, t = ctx["p"], ctx["t"]
    if key in site.LEGAL_KEYS:
        reach = f"{settings.CONTACT_EMAIL} · WhatsApp {settings.WHATSAPP_DISPLAY}"
        ctx["sections"] = [(title, [para.replace("{contact}", reach) for para in paras]) for title, paras in p["sections"]]
        return render(request, "pages/legal.html", ctx)
    if key == "home":
        # Local businesses first; the plans are on the local business page.
        ctx.update(doors=[{**door, "url": site.PATHS[door["key"]][lang]} for door in p["doors"]],
                   plans_url=site.PATHS["local"][lang] + "#plans", closing_web=True, work=PAGES[lang]["websites"]["work"])
    if key == "websites":
        ctx["trades"] = _cards(p["trades"], lang, t)
    if key == "guides":
        ctx["guides"] = _cards(p["list"], lang, t, open_only=True)
    if p.get("guide"):
        ctx["p"] = {**p, "sections": _linked(p["sections"], lang)}
        cta = dict(p["cta"])
        cta["url"] = site.PATHS[cta["to"]][lang]
        ctx.update(cta=cta, guides_url=site.PATHS["guides"][lang])
        with translation.override(lang):
            for when in ("published", "updated"):
                ctx[when] = formats.date_format(date.fromisoformat(p[when]), "F j, Y" if lang == "en" else "j F Y")
        return render(request, "pages/guide.html", ctx)
    return render(request, TEMPLATES.get(key, "pages/service.html"), ctx)


# --- the contact page: the only form on the site --------------------------------------------------

def contact(request, lang):
    ctx = _context(request, "contact", lang)
    p = ctx["p"]
    about = request.POST.get("plan") or request.GET.get("about") or ""
    about = about if about in webplans.KEYS else ""
    form = ContactForm(request.POST or None, t=p["form"], initial={"plan": about})
    status = 200
    if request.method == "POST":
        verdict = guard.check(request, fast=CONTACT_FAST)
        if verdict == guard.BOT or _advert(request.POST.get("message", "")):
            return redirect(_done_url(lang))      # quietly: it looks sent, nothing is saved or mailed
        ip = client_ip(request)
        limit = RATE_LIMIT if guard.pressed(request) else NO_SCRIPT_LIMIT
        if verdict == guard.AGAIN:
            form.add_error(None, p["form"]["again"])
        elif guard.count(f"lead:{ip}") >= limit or _flooded():
            form.add_error(None, p["form"]["rate"])
        if not form.errors and form.is_valid():
            guard.tally(f"lead:{ip}")
            item = Lead(lang=lang, ip=ip, source_page=request.POST.get("source_page", "")[:300], **form.lead_fields())
            item.amount = webplans.amount(item.plan, lang) if item.plan else ""
            item.save()
            webplans.notify(item)
            request.session["lead_event"] = {"lead_id": f"msg-{item.pk}", "form_id": "contact", "language": lang, "plan": item.plan}
            return redirect(_done_url(lang))
        status = 400
    ctx.update(form=form, form_failed=status == 400,
               about_plan=p["about_plan"].replace("{name}", PAGES[lang]["websites"]["plans"][about]["name"]) if about else "")
    return render(request, "pages/contact.html", ctx, status=status)


def _advert(text):
    """A message that is mostly links: advertising, not someone asking about a website."""
    return len(re.findall(r"https?://|www\.", text, re.I)) > MAX_LINKS


def _flooded():
    """True when the whole site took FLOOD messages in the last hour: bots, not customers."""
    since = timezone.now() - timedelta(hours=1)
    if Lead.objects.filter(paid=False, created_at__gte=since).count() >= FLOOD:
        logger.warning("Bot check: %s messages in the last hour; the contact form paused", FLOOD)
        return True
    return False


def _done_url(lang):
    return f"{reverse('pages:done')}?lang={lang}"


def done(request):
    """After a message is sent, and where Stripe returns a buyer of a website plan (?paid=1)."""
    lang = request.GET.get("lang") if request.GET.get("lang") in site.LANGS else "en"
    ctx = site.shell(lang, "contact")
    ctx.update(p=PAGES[lang]["contact"], robots="noindex, nofollow", paid=request.GET.get("paid") == "1",
               lead_event=request.session.pop("lead_event", None), back_url=site.PATHS["home"][lang])
    return render(request, "pages/done.html", ctx)


# --- website plans: a button, then Stripe ---------------------------------------------------------

def _back(request, lang):
    """The page the button was on (one of ours), where a buyer who leaves Stripe without paying returns."""
    asked = request.POST.get("back", "")
    account = reverse("growth:account")
    if asked.split("?")[0] == account:
        return f"{account}?lang={lang}"
    known = {path for paths in site.PATHS.values() for path in paths.values()}
    return asked if asked in known else site.PATHS["websites"][lang]


@require_POST
def plan_checkout(request):
    """'Start' on a website plan: straight to Stripe Checkout. Where plans are not paid online (Turkish: lira
    and an invoice; or payments switched off) the button's place is taken by a link to the contact page, and
    a stray post is sent there too."""
    lang = request.POST.get("lang") if request.POST.get("lang") in site.LANGS else "en"
    key = request.POST.get("plan")
    back = _back(request, lang)
    join = "&" if "?" in back else "?"
    verdict = guard.check(request)
    if verdict == guard.BOT:
        return redirect(back)                    # quietly: no payment page
    if verdict == guard.AGAIN:
        return redirect(f"{back}{join}error=again#plans")
    if key not in webplans.KEYS or not webplans.pays_online(lang):
        return redirect(site.contact_url(lang, key if key in webplans.KEYS else ""))
    ip = client_ip(request)
    limit = WEB_LIMIT if guard.pressed(request) else WEB_NO_SCRIPT_LIMIT
    if guard.tally(f"web:{ip}") > limit:
        return redirect(f"{back}{join}error=rate#plans")
    if guard.tally("web:all") > WEB_FLOOD:
        logger.warning("Bot check: more than %s website plan presses in the last hour; the buttons paused", WEB_FLOOD)
        return redirect(f"{back}{join}error=rate#plans")
    email = customer = ""
    if request.user.is_authenticated:
        from apps.growth.accounts import stripe_customer
        email, customer = request.user.email, stripe_customer(request.user)
    try:
        return see_other(webplans.create_session(key, source=request.POST.get("source_page", ""), back=back,
                                                 email=email, customer=customer))
    except Exception:
        logger.exception("Stripe checkout failed for website plan %s", key)
        return redirect(f"{back}{join}error=payment#plans")


def sitemap(request):
    urls = [{"loc": settings.SITE_URL + path, "alternates": site.alternates(key)}
            for key, paths in site.PATHS.items() for code, path in paths.items() if site.indexed(key, code)]
    return HttpResponse(render_to_string("sitemap.xml", {"urls": urls}), content_type="application/xml")


def robots(request):
    lines = ["User-agent: *", "Disallow: /account/", "Disallow: /order/", "Disallow: /growth/", "Disallow: /admin/",
             "Disallow: /thanks/", "", f"Sitemap: {settings.SITE_URL}/sitemap.xml", ""]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def not_found(request, exception=None):
    lang = "tr" if request.path.startswith("/tr/") else "en"
    ctx = site.shell(lang, None)
    ctx.update(robots="noindex, follow", links=site.links(("home", "local", "g_maps", "guides", "promotion", "contact"), lang, ctx["t"]["nav"]))
    return render(request, "404.html", ctx, status=404)
