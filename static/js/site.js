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
     A token works once: back on the page after a press, the widget makes a new one.
     Sign-up and login have a place for it in the form (data-ts-slot): there it loads with the page and is always seen. */
  var tsKey = body.dataset.turnstile, tsBox = $("[data-ts]"), tsSlot = $("[data-ts-slot]"), TS_FIELD = 'input[name="cf-turnstile-response"]';
  if (tsKey && tsBox && $(TS_FIELD)) {
    var ts = { id: null, token: "", asked: false, broken: false, ticking: false, waiting: null, spent: false };
    var tsText = $("[data-ts-text]", tsBox);
    var showTs = function (mode) {
      if (tsSlot && mode !== "error") { tsSlot.scrollIntoView({ block: "center" }); return; }   // it is in the form already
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
        ts.id = window.turnstile.render(tsSlot || $("[data-ts-widget]", tsBox), {
          sitekey: tsKey, action: $(TS_FIELD).dataset.action, appearance: tsSlot ? "always" : "interaction-only",
          size: !tsSlot ? "normal" : tsSlot.clientWidth < 300 ? "compact" : "flexible", "response-field": false, "refresh-expired": "auto",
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
    if (tsSlot) onMove(); else setTimeout(onMove, 4000);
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

  /* ---------- beauty salons: the appointment book ----------
     A treatment and three numbers. The sums are those of apps/pages/week.py, the sentences stand in the page. */
  var weekSums = function (price, weeks, empty, plan) {
    var money = function (n) { return "$" + String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, ","); };
    return { price: money(price), weeks: weeks, empty: empty, month: money(price * empty * 52 / 12), regulars: empty * weeks,
      year: money(52 / weeks * price), visits: Math.ceil(plan / price), open: Math.round(empty * 52 / 12) };
  };
  $$("[data-week]").forEach(function (card) {
    var now = {}, spoken = $("[data-spoken]", card), wait = 0;
    var steps = $$("[data-step]", card), treats = $$("[data-treat]", card), pays = $("[data-say-not]", card);
    var limit = function (step, by) { return Number(by < 0 ? step.dataset.min : step.dataset.max); };
    var show = function () {
      var v = weekSums(now.price, now.weeks, now.empty, Number(card.dataset.plan));
      var say = function (text) { return text.replace(/\{(\w+)\}/g, function (all, name) { return name in v ? v[name] : all; }); };
      steps.forEach(function (step) {
        var what = step.dataset.step;
        $("[data-now]", step).textContent = v[what];
        $$("[data-by]", step).forEach(function (btn) { btn.setAttribute("aria-disabled", now[what] === limit(step, btn.dataset.by) ? "true" : "false"); });
      });
      $$("[data-turn]", card).forEach(function (slot) {
        slot.classList.toggle("is-empty", Number(slot.dataset.turn) <= now.empty);
        $("[data-tag]", slot).textContent = v.price;
      });
      $$("[data-answer]", card).forEach(function (b) { b.textContent = v[b.dataset.answer]; });
      $$("[data-say]", card).forEach(function (el) { el.textContent = say(el.dataset.say); });
      if (v.visits > v.open) pays.textContent = say(pays.dataset.sayNot);
      // a screen reader hears one sentence once the pressing stops
      clearTimeout(wait);
      wait = setTimeout(function () { spoken.textContent = say(spoken.dataset.spoken); }, 700);
    };
    steps.forEach(function (step) {
      var what = step.dataset.step;
      now[what] = Number(step.dataset.value);
      $$("[data-by]", step).forEach(function (btn) {
        btn.addEventListener("click", function () {
          var by = Number(btn.dataset.by), end = limit(step, by);
          if (now[what] === end) return;
          // money moves in fives, from a hundred in tens
          var next = now[what] + by * (what !== "price" ? 1 : now.price + by < 100 ? 5 : 10);
          now[what] = by < 0 ? Math.max(next, end) : Math.min(next, end);
          show();
        });
      });
    });
    treats.forEach(function (btn) {
      btn.addEventListener("click", function () {
        now.price = Number(btn.dataset.price); now.weeks = Number(btn.dataset.weeks);
        treats.forEach(function (other) { other.setAttribute("aria-pressed", other === btn ? "true" : "false"); });
        show();
      });
    });
  });
  /* the twelve weeks: what is ticked off stays on this device; the list prints by itself; an ad's words can be copied */
  var ticks = $$("[data-done]");
  if (ticks.length) {
    var ticked = function () { return ticks.filter(function (b) { return b.getAttribute("aria-pressed") === "true"; }).map(function (b) { return b.closest("li").dataset.weekN; }); };
    var tick = function (btn, on) { btn.setAttribute("aria-pressed", on ? "true" : "false"); btn.closest("li").classList.toggle("is-done", on); };
    var saved = "";
    try { saved = localStorage.getItem("weeks") || ""; } catch (e) {}
    ticks.forEach(function (btn) {
      if (saved.split(",").indexOf(btn.closest("li").dataset.weekN) > -1) tick(btn, true);
      btn.addEventListener("click", function () {
        tick(btn, btn.getAttribute("aria-pressed") !== "true");
        try { localStorage.setItem("weeks", ticked().join(",")); } catch (e) {}
      });
    });
  }
  $$("[data-print]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var part = doc.getElementById(btn.dataset.print);
      var only = function (on) { root.classList.toggle("only-this", on); part.classList.toggle("is-this", on); };
      only(true);
      window.addEventListener("afterprint", function () { only(false); }, { once: true });      // some phones go on before the sheet is drawn
      window.print();
    });
  });
  $$("[data-copy]").forEach(function (btn) {
    if (!navigator.clipboard) { btn.hidden = true; return; }
    var label = btn.textContent;
    btn.addEventListener("click", function () {
      var words = $$("[data-words]", btn.closest("figure")).map(function (el) { return el.textContent.trim(); }).join("\n");
      navigator.clipboard.writeText(words).then(function () { btn.textContent = btn.dataset.copy; setTimeout(function () { btn.textContent = label; }, 1800); });
    });
  });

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

  /* ---------- the guide to opening a salon ----------
     The calculator: the answers are those of apps/pages/opening.py; the start values, steps and constants stand in the page. */
  var salonAnswers = function (v, set) {
    var dots = function (n) { return String(n).replace(/\B(?=(\d{3})+$)/g, "."); };
    var tenths = function (n) { return dots(Math.floor(n / 10)) + (n % 10 ? "," + n % 10 : ""); };
    var vat = 100 + Number(set.vat), left = v.price * 100 - v.supplies * vat;
    var monthly = v.rent + Number(set.insurance) + v.staff * set.wage + v.own + v.other;
    var once = v.rent * (v.deposit + 1) + v.fitout + v.devices + v.stock + v.papers;
    var visits = left > 0 ? Math.ceil(monthly * vat / left) : 0;
    return { once: dots(once) + " ₺", capital: dots(once + v.reserve) + " ₺", monthly: dots(monthly) + " ₺", visits: visits ? dots(visits) : "",
      day: visits ? tenths(Math.ceil(visits * 10 / set.days)) : "", months: tenths(Math.floor(v.reserve * 10 / monthly)) };
  };
  $$("[data-till]").forEach(function (card) {
    var rows = $$("[data-row]", card), broke = $("[data-broke]", card), day = $("[data-day]", card), said = $("[data-said]", card), wait = 0;
    var limits = function () {
      $$("[data-by]", card).forEach(function (btn) {
        var row = btn.closest("[data-row]").dataset;
        btn.setAttribute("aria-disabled", row.value === (btn.dataset.by < 0 ? row.low : row.high) ? "true" : "false");
      });
    };
    var show = function () {
      var v = {};
      rows.forEach(function (row) {
        var n = v[row.dataset.row] = Number(row.dataset.value);
        $("[data-now]", row).textContent = row.hasAttribute("data-count") ? n : String(n).replace(/\B(?=(\d{3})+$)/g, ".") + " ₺";
      });
      var found = salonAnswers(v, card.dataset);
      $$("[data-out]", card).forEach(function (el) { el.textContent = found[el.dataset.out] || "–"; });
      broke.hidden = !!found.visits; day.hidden = !found.visits;
      limits();
      // a screen reader hears one sentence once the pressing stops
      clearTimeout(wait);
      wait = setTimeout(function () {
        said.textContent = (found.visits ? said.dataset.said : said.dataset.saidBroke).replace(/\{(\w+)\}/g, function (all, name) { return found[name]; });
      }, 700);
    };
    rows.forEach(function (row) { row.dataset.start = row.dataset.value; });
    limits();
    // a click, by hand or by key, is one step; holding a button goes on, and faster after a while
    $$("[data-by]", card).forEach(function (btn) {
      var row = btn.closest("[data-row]").dataset, timer = 0, held = 0;
      var press = function (times) {
        row.value = Math.min(Math.max(Number(row.value) + btn.dataset.by * row.step * times, row.low), row.high);
        show();
      };
      var hold = function () { held += 1; press(held > 12 ? 5 : 1); timer = setTimeout(hold, 90); };
      btn.addEventListener("pointerdown", function (e) { held = 0; if (!e.button) timer = setTimeout(hold, 450); });
      btn.addEventListener("pointerup", function () { clearTimeout(timer); });
      ["pointerleave", "pointercancel"].forEach(function (name) { btn.addEventListener(name, function () { clearTimeout(timer); held = 0; }); });
      btn.addEventListener("click", function () { if (!held) press(1); held = 0; });
    });
    $("[data-reset]", card).addEventListener("click", function () { rows.forEach(function (row) { row.dataset.value = row.dataset.start; }); show(); });
  });
  /* The lists: a drawn box becomes a button, and what is ticked off stays on this device. */
  var boxes = $$("[data-todo] .todo__box"), ticked = {}, ticksKey = "todo " + location.pathname;
  if (boxes.length) {
    try { (localStorage.getItem(ticksKey) || "").split(" ").forEach(function (id) { if (id) ticked[id] = true; }); } catch (e) {}
    boxes.forEach(function (box) {
      var li = box.closest("li"), id = li.parentNode.dataset.todo + "." + ($$("li", li.parentNode).indexOf(li) + 1);
      var btn = doc.createElement("button");
      btn.type = "button"; btn.className = box.className; btn.textContent = box.textContent;
      btn.setAttribute("aria-label", $("b", li).textContent);
      var paint = function () { btn.setAttribute("aria-pressed", ticked[id] ? "true" : "false"); li.classList.toggle("is-done", !!ticked[id]); };
      btn.addEventListener("click", function () {
        if (ticked[id]) delete ticked[id]; else ticked[id] = true;
        paint();
        try { localStorage.setItem(ticksKey, Object.keys(ticked).join(" ")); } catch (e) {}
      });
      paint();
      li.replaceChild(btn, box);
    });
  }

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
