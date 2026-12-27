/* Sterr Marketing: small, no dependencies. Every page reads the same without it; only Cloudflare's bot check needs it. */
(function () {
  "use strict";
  var doc = document, body = doc.body;
  var $ = function (sel, root) { return (root || doc).querySelector(sel); };
  var $$ = function (sel, root) { return Array.prototype.slice.call((root || doc).querySelectorAll(sel)); };
  var keep = function (key, value) {
    try { if (value === undefined) return sessionStorage.getItem(key); sessionStorage.setItem(key, value); } catch (e) { return null; }
  };
  var params = new URLSearchParams(location.search);

  /* ---------- analytics: nothing loads before the visitor agrees ---------- */
  var gaId = body.dataset.ga, queue = [];
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  var track = function (name, data) { if (gaId) { if (window.__ga) gtag("event", name, data || {}); else queue.push([name, data || {}]); } };
  function loadGa() {
    if (!gaId || window.__ga) return;
    window.__ga = true;
    var s = doc.createElement("script"); s.async = true; s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(gaId); doc.head.appendChild(s);
    gtag("js", new Date()); gtag("config", gaId, { language: body.dataset.lang });
    queue.forEach(function (e) { gtag("event", e[0], e[1]); }); queue = [];
  }
  var banner = $("[data-consent]");
  if (gaId) {
    var choice = null;
    try { choice = localStorage.getItem("consent"); } catch (e) {}
    if (choice === "yes") loadGa(); else if (choice !== "no" && banner) banner.hidden = false;
    if (banner) {
      var decide = function (v) { try { localStorage.setItem("consent", v); } catch (e) {} banner.hidden = true; if (v === "yes") loadGa(); };
      $("[data-consent-yes]", banner).addEventListener("click", function () { decide("yes"); });
      $("[data-consent-no]", banner).addEventListener("click", function () { decide("no"); });
    }
  }
  ["purchase", "lead", "signup"].forEach(function (kind) {
    var node = doc.getElementById(kind + "-event");
    if (!node) return;
    var data = JSON.parse(node.textContent), user = data.user_data; delete data.user_data;
    if (user && gaId) gtag("set", "user_data", user);
    track({ purchase: "purchase", lead: "generate_lead", signup: "sign_up" }[kind], data);
  });

  /* ---------- light or dark: the device decides ----------
     The script in <head> sets data-theme from the device before the page paints. The switch in the header
     overrides it for this visit only (sessionStorage "theme" = "<chosen>:<device then>"): a new visit, or the
     device changing its own setting (an evening switch, a settings change), brings the device's choice back. */
  var root = doc.documentElement, themeBtn = $("[data-theme-toggle]");
  var lightQuery = window.matchMedia ? window.matchMedia("(prefers-color-scheme: light)") : null;
  var device = function () { return lightQuery && lightQuery.matches ? "light" : "dark"; };
  var paintTheme = function () {
    var now = root.getAttribute("data-theme") === "light" ? "light" : "dark";
    if (themeBtn) themeBtn.setAttribute("aria-label", now === "light" ? themeBtn.dataset.toDark : themeBtn.dataset.toLight);
    // the browser bar follows the page, also when the switch differs from the device
    $$('meta[name="theme-color"]').forEach(function (m) { m.setAttribute("content", now === "light" ? "#f5f5f3" : "#0a0a0b"); });
  };
  var setTheme = function (theme) { root.setAttribute("data-theme", theme); paintTheme(); };
  var forget = function () { try { sessionStorage.removeItem("theme"); } catch (e) {} };
  if (themeBtn) themeBtn.addEventListener("click", function () {
    var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
    if (next === device()) forget();
    else { try { sessionStorage.setItem("theme", next + ":" + device()); } catch (e) {} }
    setTheme(next);
  });
  var followDevice = function () { forget(); setTheme(device()); };
  if (lightQuery) {
    if (lightQuery.addEventListener) lightQuery.addEventListener("change", followDevice);
    else if (lightQuery.addListener) lightQuery.addListener(followDevice);
  }
  if (!root.hasAttribute("data-theme")) root.setAttribute("data-theme", device());
  if (window.MutationObserver) new MutationObserver(paintTheme).observe(root, { attributes: true, attributeFilter: ["data-theme"] });
  paintTheme();

  /* ---------- menu (phones and tablets) ---------- */
  var menuBtn = $("[data-menu]"), nav = doc.getElementById("nav");
  if (menuBtn && nav) {
    var setMenu = function (open) {
      nav.classList.toggle("is-open", open);
      menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
      menuBtn.textContent = open ? menuBtn.dataset.close : menuBtn.dataset.open;
    };
    menuBtn.addEventListener("click", function () { setMenu(!nav.classList.contains("is-open")); });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("is-open")) { setMenu(false); menuBtn.focus(); } });
  }

  /* ---------- where a visitor came from: kept for the purchase ---------- */
  var SRC = ["utm_source", "utm_medium", "utm_campaign", "gclid"];
  SRC.forEach(function (k) { if (params.get(k)) keep(k, params.get(k)); });
  if (!keep("landing")) keep("landing", location.pathname);

  /* ---------- the bot check (apps/core/guard.py): a real press marks the form it sends ----------
     The form also takes the newest CSRF token: signing in changes it, and this page may be older (Back from the
     payment page, another tab). */
  doc.addEventListener("submit", function (e) {
    var find = function (name) { return e.target && e.target.querySelector ? e.target.querySelector('input[name="' + name + '"]') : null; };
    var mark = find("touch"), token = find("csrfmiddlewaretoken"), newest = /(?:^|; )csrftoken=([^;]+)/.exec(doc.cookie);
    if (mark && e.isTrusted) mark.value = "1";
    if (token && newest) token.value = newest[1];
  }, true);

  /* ---------- a buy button (data-buy): say where the visitor came from, count the start, go on ----------
     A form of the account pages (data-once) shares the first part: one press sends one code, not two. */
  $$("[data-buy], [data-once]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      // one press is enough: a second would open a second payment page
      if (form.hasAttribute("data-sent")) { e.preventDefault(); return; }
      form.setAttribute("data-sent", "");
      SRC.forEach(function (k) { var input = $('[name="' + k + '"]', form); if (input && !input.value) input.value = keep(k) || ""; });
      var src = $('[name="source_page"]', form);
      if (src && !src.value) src.value = keep("landing") || location.pathname;
      var btn = e.submitter;
      if (!btn) return;
      btn.setAttribute("aria-busy", "true");
      if (btn.dataset.price) {
        var platform = $('[name="platform"]', form);
        var id = (btn.dataset.kind === "website" ? "website" : (platform && platform.value) || "instagram") + "_" + btn.value;
        track("begin_checkout", { currency: "USD", value: Number(btn.dataset.price), items: [{ item_id: id, item_name: btn.dataset.name, price: Number(btn.dataset.price) }] });
      }
    });
  });
  // back from the next page: the buttons work again
  window.addEventListener("pageshow", function () {
    $$("[data-sent]").forEach(function (form) { form.removeAttribute("data-sent"); });
    $$('[data-buy] [aria-busy="true"], [data-once] [aria-busy="true"]').forEach(function (btn) { btn.removeAttribute("aria-busy"); });
  });

  /* ---------- Instagram or TikTok: the switch sets every package button on the page ----------
     Without the script each choice is a link to "Choose your package" for that platform. */
  var picks = $$("[data-pick]");
  var choose = function (to) {
    picks.forEach(function (pick) {
      $$("[data-pick-to]", pick).forEach(function (a) {
        if (a.dataset.pickTo === to) a.setAttribute("aria-current", "true"); else a.removeAttribute("aria-current");
      });
    });
    $$('[data-buy] input[name="platform"]').forEach(function (input) { input.value = to; });
  };
  picks.forEach(function (pick) {
    pick.addEventListener("click", function (e) {
      var link = e.target.closest ? e.target.closest("[data-pick-to]") : null;
      if (!link || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      choose(link.dataset.pickTo);
    });
  });

  /* ---------- Cloudflare Turnstile: the second bot check, when the site has keys (apps/core/turnstile.py) ----------
     One widget for the page, in the box at its foot; it tells Cloudflare what the page's forms are for (data-action),
     and the server takes the token for nothing else. It loads at the visitor's first move on a page with a
     guarded form and nearly always finishes unseen. A press puts the token into its form; a press before the
     token is ready waits for it (the box says so), and when Cloudflare wants a tick the box shows the widget:
     only to somebody who pressed, never to a reader. Its focus closes the keyboard of a phone, which covers it.
     A token works once: back on the page after a press, the widget makes a new one. */
  var tsKey = body.dataset.turnstile, tsBox = $("[data-ts]"), TS_FIELD = 'input[name="cf-turnstile-response"]';
  if (tsKey && tsBox && $(TS_FIELD)) {
    var ts = { id: null, token: "", asked: false, broken: false, ticking: false, waiting: null, spent: false };
    var tsText = $("[data-ts-text]", tsBox);
    var showTs = function (mode) {
      tsText.textContent = tsText.dataset[mode] || "";
      tsBox.classList.add("is-on");
      tsBox.classList.toggle("is-error", mode === "error");
      tsBox.setAttribute("aria-hidden", "false");
      if (mode !== "wait") tsBox.focus({ preventScroll: true });
    };
    var hideTs = function () { tsBox.classList.remove("is-on", "is-error"); tsBox.setAttribute("aria-hidden", "true"); };
    var resume = function () {
      var w = ts.waiting;
      ts.waiting = null;
      hideTs();
      if (!w) return;
      if (w.submitter) w.submitter.removeAttribute("aria-busy");
      if (w.form.requestSubmit) { w.form.requestSubmit(w.submitter || undefined); return; }
      if (w.submitter && w.submitter.name) {
        var keepBtn = doc.createElement("input");
        keepBtn.type = "hidden"; keepBtn.name = w.submitter.name; keepBtn.value = w.submitter.value;
        w.form.appendChild(keepBtn);
      }
      w.form.submit();
    };
    var failTs = function () {
      ts.broken = true; ts.token = "";
      if (ts.waiting) showTs("error");
    };
    window.sterrTurnstile = function () {
      try {
        ts.id = window.turnstile.render($("[data-ts-widget]", tsBox), {
          sitekey: tsKey, action: $(TS_FIELD).dataset.action, appearance: "interaction-only", "response-field": false, "refresh-expired": "auto",
          theme: root.getAttribute("data-theme") === "light" ? "light" : "dark", language: body.dataset.lang || "auto",
          callback: function (token) { ts.token = token; ts.broken = false; ts.ticking = false; if (ts.waiting) resume(); else hideTs(); },
          "expired-callback": function () { ts.token = ""; },
          "timeout-callback": function () { ts.token = ""; },
          "before-interactive-callback": function () { ts.ticking = true; if (ts.waiting) showTs("ask"); },
          "after-interactive-callback": function () { ts.ticking = false; },
          "error-callback": function () { failTs(); return false; },
          "unsupported-callback": failTs
        });
      } catch (e) { failTs(); }
    };
    var loadTs = function () {
      if (ts.asked) return;
      ts.asked = true;
      var s = doc.createElement("script");
      s.src = "https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=sterrTurnstile";
      s.async = true;
      s.onerror = failTs;
      doc.head.appendChild(s);
    };
    // the visitor's first move, or a few quiet seconds, starts it (not the page load: it stays light)
    var MOVES = ["pointerdown", "pointermove", "keydown", "scroll", "touchstart", "focusin"];
    var onMove = function () { MOVES.forEach(function (m) { window.removeEventListener(m, onMove, true); }); loadTs(); };
    MOVES.forEach(function (m) { window.addEventListener(m, onMove, { capture: true, passive: true }); });
    setTimeout(onMove, 4000);
    doc.addEventListener("submit", function (e) {
      var form = e.target, field = form && form.querySelector ? form.querySelector(TS_FIELD) : null;
      if (!field || form.hasAttribute("data-sent")) return;
      if (ts.token) { field.value = ts.token; ts.token = ""; ts.spent = true; return; }
      // no token yet: hold the press until there is one
      e.preventDefault();
      e.stopPropagation();
      ts.waiting = { form: form, submitter: e.submitter || null };
      if (e.submitter) e.submitter.setAttribute("aria-busy", "true");
      showTs(ts.broken ? "error" : ts.ticking ? "ask" : "wait");
      loadTs();
    }, true);
    window.addEventListener("pageshow", function (e) {
      hideTs();
      if (ts.waiting && ts.waiting.submitter) ts.waiting.submitter.removeAttribute("aria-busy");
      ts.waiting = null;
      if (e.persisted && ts.spent && window.turnstile && ts.id !== null) {
        ts.spent = false; ts.token = "";
        try { window.turnstile.reset(ts.id); } catch (err) {}
      }
    });
  }

  /* ---------- a form that came back with errors: go to the list of what to fix ---------- */
  var failed = $("[data-form-errors]");
  if (failed) {
    var summary = $("[data-error-summary]", failed), first = $(".errorlist", failed);
    $$(".errorlist", failed).forEach(function (list) {
      var input = $("input, textarea", list.closest(".field") || list.parentNode.parentNode);
      if (input) input.setAttribute("aria-invalid", "true");
    });
    var target = summary || first;
    if (target) { target.scrollIntoView({ block: "center" }); if (summary) summary.focus({ preventScroll: true }); }
  }

  /* ---------- a note the visitor has to see: nothing was charged, or why the press did not lead on ----------
     Back from the payment page the browser goes to where the page before it stood, and the note is elsewhere. */
  var see = $("[data-see]");
  if (see) window.addEventListener("load", function () {
    setTimeout(function () {
      var box = see.getBoundingClientRect();
      if (box.top < 70 || box.bottom > window.innerHeight) see.scrollIntoView({ block: "center", behavior: "instant" });
    }, 60);
  });

  /* ---------- the buy bar appears once the buy box has scrolled away ---------- */
  var bar = $("[data-buybar]"), desk = $("[data-hero-desk]");
  if (bar && desk && "IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) { bar.classList.toggle("is-on", !entries[0].isIntersecting); }, { rootMargin: "-80px 0px 0px 0px" }).observe(desk);
  } else if (bar) { bar.classList.add("is-on"); }

  /* ---------- audience ring: a slice or its legend row, pointed at or focused, shows in the middle ---------- */
  $$("[data-audience]").forEach(function (root) {
    var value = $("[data-audience-value]", root), label = $("[data-audience-name]", root);
    var rows = $$(".aud__legend li", root), parts = $$(".aud__slice", root);
    var pick = function (i) {
      root.classList.toggle("is-active", i !== null);
      rows.forEach(function (r, n) { r.classList.toggle("is-on", n === i); });
      parts.forEach(function (p, n) { p.classList.toggle("is-on", n === i); });
      value.textContent = i === null ? value.dataset.default : rows[i].dataset.value;
      label.textContent = i === null ? label.dataset.default : rows[i].dataset.name;
    };
    $$("[data-i]", root).forEach(function (el) {
      var i = Number(el.dataset.i);
      el.addEventListener("pointerenter", function () { pick(i); });
      el.addEventListener("pointerleave", function () { pick(null); });
      el.addEventListener("focus", function () { pick(i); });
      el.addEventListener("blur", function () { pick(null); });
      el.addEventListener("click", function () { pick(i); });
    });
  });

  /* ---------- small helpers ---------- */
  $$("[data-show-more]").forEach(function (btn) {
    btn.addEventListener("click", function () { var more = $("[data-more]", btn.parentNode); if (more) more.hidden = false; btn.remove(); });
  });
  $$("[data-show-password]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = $("input", btn.parentNode), on = input.type === "password";
      input.type = on ? "text" : "password"; btn.textContent = on ? btn.dataset.hide : btn.dataset.show; btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
  });
  if (window.Intl && Intl.DisplayNames) {
    var regions = new Intl.DisplayNames([body.dataset.lang || "en"], { type: "region" });
    $$("[data-region]").forEach(function (el) { try { el.textContent = regions.of(el.dataset.region) || el.dataset.region; } catch (e) {} });
  }
})();
