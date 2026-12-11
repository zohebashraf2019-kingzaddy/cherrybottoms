/* CherryBottoms Aesthetics: renders the catalog from services.js. No tracking, no forms. */
(function () {
  "use strict";
  var CB = window.CB;
  if (!CB) return;
  var B = CB.business;
  var reviewMode = /[?&]review=1\b/.test(location.search);
  var today = new Date().toISOString().slice(0, 10);
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }

  /* Auto-archive anything whose end date has passed */
  CB.services.forEach(function (s) {
    if (s.endsOn && s.endsOn < today && s.status !== "archived") {
      s.status = "archived";
      (s.flags = s.flags || []).push("Auto-archived: ended " + s.endsOn);
    }
  });
  var live = CB.services.filter(function (s) { return s.status !== "archived"; });

  /* Bind links and text from the catalog so they are edited in one place */
  var linkMap = { booking: B.booking, portal: B.portal || B.booking, financing: B.financing, instagram: B.instagram, facebook: B.facebook, yelp: B.yelp, giftcards: (CB.giftCards || {}).url,
    reviews: B.reviews, maps: B.maps, press: B.press, phone: B.phoneHref, sms: B.sms, email: "mailto:" + B.email };
  $$("[data-link]").forEach(function (a) { var u = linkMap[a.dataset.link]; if (u) a.href = u; });
  $$("[data-text]").forEach(function (el) { var t = B[el.dataset.text]; if (t) el.textContent = t; });
  var y = $("#year"); if (y) y.textContent = new Date().getFullYear();

  /* Filters */
  var state = { cat: "all", q: "" };
  var filters = $("#filters");
  var chips = [{ id: "all", label: "All" }].concat(CB.categories);
  filters.innerHTML = chips.map(function (c) {
    return '<button type="button" class="chip" data-cat="' + esc(c.id) + '" aria-pressed="' + (c.id === "all") + '">' + esc(c.label) + "</button>";
  }).join("");
  filters.addEventListener("click", function (e) {
    var b = e.target.closest(".chip"); if (!b) return;
    setCat(b.dataset.cat, false);
  });

  function setCat(cat, scroll) {
    state.cat = cat;
    $$(".chip", filters).forEach(function (c) { c.setAttribute("aria-pressed", String(c.dataset.cat === cat)); });
    render();
    if (scroll) {
      var target = cat === "all" ? $("#services") : document.getElementById(cat) || $("#services");
      target.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
    }
  }

  $("#search").addEventListener("input", function (e) { state.q = e.target.value.trim().toLowerCase(); render(); });

  function card(s) {
    var meta = [];
    if (s.duration) meta.push("<span>" + esc(s.duration) + "</span>");
    else meta.push("<span>Duration confirmed at booking</span>");
    if (s.deposit) meta.push("<span>" + esc(s.deposit) + "</span>");
    var was = s.compareAt ? ' <s class="was">' + esc(s.compareAt) + '</s>' : "";
    var cta = s.purchase
      ? '<a class="btn btn-sm" href="' + esc(s.buyUrl || B.booking) + '" target="_blank" rel="noopener">Buy package<span class="sr"> (' + esc(s.name) + ', opens GlossGenius)</span> <span aria-hidden="true">↗</span></a>'
      : '<a class="btn btn-sm" href="' + esc((B.portal || B.booking) + "?service=" + encodeURIComponent(s.id)) + '">Book this<span class="sr"> (' + esc(s.name) + ")</span></a>";
    var opts = s.options && s.options.length
      ? '<ul class="options">' + s.options.map(function (o) { return "<li><span>" + esc(o.name) + "</span><strong>" + esc(o.price) + "</strong></li>"; }).join("") + "</ul>"
      : "";
    var note = s.status === "needs-confirmation" ? '<p class="note">Please confirm current pricing and availability when you book.</p>' : "";
    var flags = reviewMode && s.flags && s.flags.length
      ? '<ul class="flags">' + s.flags.map(function (f) { return "<li>" + esc(f) + "</li>"; }).join("") + "</ul>" : "";
    return '<article class="card' + (s.purchase ? " card-package" : "") + '">' + (s.purchase ? '<span class="ribbon">Package · save</span>' : "") +
      "<h4>" + esc(s.name) + "</h4>" +
      '<div class="price">' + esc(s.priceLabel) + was + "</div>" +
      '<div class="meta">' + meta.join("") + "</div>" +
      opts + "<p>" + esc(s.description) + "</p>" + note + flags +
      cta + "</article>";
  }

  function matches(s) {
    if (!state.q) return true;
    var hay = [s.name, s.description, s.priceLabel].concat((s.options || []).map(function (o) { return o.name; }))
      .concat(s.categories.map(function (id) { var c = CB.categories.find(function (x) { return x.id === id; }); return c ? c.label : id; }))
      .join(" ").toLowerCase();
    if (/hyperpig|lighten|bright|underarm|knee|elbow|neck|thigh|perianal|buttock|scar|hand/.test(state.q) && s.id === "hyperpigmentation") return true;
    return state.q.split(/\s+/).every(function (w) { return hay.indexOf(w) > -1; });
  }

  function render() {
    var shown = {};
    var html = CB.categories.map(function (c) {
      var list = live.filter(function (s) { return s.categories.indexOf(c.id) > -1 && matches(s); });
      var hide = (state.cat !== "all" && state.cat !== c.id) || !list.length;
      if (!hide) list.forEach(function (s) { shown[s.id] = 1; });
      return '<section class="cat-block" id="' + esc(c.id) + '" aria-labelledby="h-' + esc(c.id) + '"' + (hide ? " hidden" : "") + ">" +
        '<div class="cat-head"><h3 id="h-' + esc(c.id) + '">' + esc(c.label) + "</h3><p>" + esc(c.blurb) + "</p></div>" +
        '<div class="cards">' + list.map(card).join("") + "</div></section>";
    }).join("");
    var n = Object.keys(shown).length;
    if (!n) html += '<p class="empty">No treatments match that search. Try another word, or <a href="' + esc(B.booking) + '" target="_blank" rel="noopener">browse the full booking menu</a>.</p>';
    $("#catalog").innerHTML = html;
    $("#result-count").textContent = n + (n === 1 ? " treatment" : " treatments") + " shown";
  }
  render();

  /* Hash and in-page links to categories (#waxing, #vajacials, #facials, #hyperpigmentation, #mens-waxing) */
  function fromHash() {
    var id = location.hash.slice(1);
    if (CB.categories.some(function (c) { return c.id === id; })) setCat(id, true);
  }
  window.addEventListener("hashchange", fromHash);
  fromHash();
  $$("[data-filter-link]").forEach(function (a) {
    a.addEventListener("click", function (e) { e.preventDefault(); setCat(a.dataset.filterLink, true); });
  });

  /* Brightening plan builder (estimate only) */
  var hp = CB.hyperpigmentation;
  var plan = { mode: "single", picked: {} };
  function money(n) { return "$" + Math.round(n).toLocaleString("en-US"); }
  $("#plan-groups").innerHTML = hp.groups.map(function (g) {
    return '<div class="plan-group"><h4>' + esc(g) + '</h4><div class="tiles">' +
      hp.areas.map(function (r, i) {
        if (r.group !== g) return "";
        return '<button type="button" class="tile" data-i="' + i + '" aria-pressed="false">' +
          '<span class="tile-name">' + esc(r.area) + '</span>' +
          '<span class="tile-price" data-single="' + r.single + '" data-three="' + r.three + '">$' + r.single + '</span>' +
          '<span class="tile-check" aria-hidden="true"></span></button>';
      }).join("") + "</div></div>";
  }).join("");

  function renderPlan() {
    var key = plan.mode;
    $$(".tile").forEach(function (t) {
      var r = hp.areas[t.dataset.i], on = !!plan.picked[t.dataset.i];
      t.setAttribute("aria-pressed", String(on));
      $(".tile-price", t).textContent = money(r[key]) + (key === "three" ? " / 3" : "");
    });
    $$(".mode").forEach(function (m) { m.setAttribute("aria-pressed", String(m.dataset.mode === key)); });

    var ids = Object.keys(plan.picked), sub = 0;
    var rows = ids.map(function (i) {
      var r = hp.areas[i]; sub += r[key];
      return '<div class="plan-row"><span>' + esc(r.area) + (key === "three" ? " <em>× 3 sessions</em>" : "") + '</span><span>' + money(r[key]) +
        '</span><button type="button" class="plan-remove" data-i="' + i + '" aria-label="Remove ' + esc(r.area) + '">×</button></div>';
    });
    var n = ids.length, min = hp.multiAreaMin, disc = n >= min ? sub * hp.multiAreaDiscount : 0;
    if (disc) rows.push('<div class="plan-row plan-disc"><span>' + Math.round(hp.multiAreaDiscount * 100) + '% off · ' + n + ' areas</span><span>−' + money(disc) + "</span><span></span></div>");
    if (key === "three" && n) {
      var saved = ids.reduce(function (s, i) { return s + hp.areas[i].single * 3 - hp.areas[i].three; }, 0);
      rows.push('<div class="plan-row plan-disc"><span>Package savings included</span><span>' + money(saved) + "</span><span></span></div>");
    }
    $("#plan-list").innerHTML = n ? rows.join("") : '<p class="plan-empty">Tap an area to start your plan.</p>';
    $("#plan-total").textContent = money(sub - disc);
    var pb = $("#plan-book");
    if (pb) pb.href = (B.portal || "book.html") + "?service=hyperpigmentation" + (n ? "&areas=" + ids.join(",") : "") + (key === "three" ? "&pkg=three" : "");

    var prog = $("#plan-progress");
    if (!n) prog.innerHTML = '<p class="small">Choose ' + min + ' or more areas and save ' + Math.round(hp.multiAreaDiscount * 100) + '% on your total.</p>';
    else if (n < min) prog.innerHTML = '<div class="bar"><span style="width:' + (n / min * 100) + '%"></span></div><p class="small">Add <strong>' + (min - n) + ' more area' + (min - n > 1 ? "s" : "") + "</strong> to unlock " + Math.round(hp.multiAreaDiscount * 100) + "% off.</p>";
    else prog.innerHTML = '<div class="bar full"><span style="width:100%"></span></div><p class="small"><strong>Multi-area discount unlocked.</strong></p>';
  }
  $("#plan-groups").addEventListener("click", function (e) {
    var t = e.target.closest(".tile"); if (!t) return;
    var i = t.dataset.i; if (plan.picked[i]) delete plan.picked[i]; else plan.picked[i] = 1;
    renderPlan();
  });
  $("#plan-list").addEventListener("click", function (e) {
    var b = e.target.closest(".plan-remove"); if (!b) return;
    delete plan.picked[b.dataset.i]; renderPlan();
  });
  $$(".mode").forEach(function (m) { m.addEventListener("click", function () { plan.mode = m.dataset.mode; renderPlan(); }); });
  renderPlan();

  /* Portfolio: consented images only */
  var pf = (CB.portfolio || []).filter(function (p) { return p.consent === true; });
  $("#portfolio-grid").innerHTML = pf.length
    ? pf.map(function (p) { return '<figure><img loading="lazy" src="' + esc(p.src) + '" alt="' + esc(p.alt) + '"><figcaption class="small muted">' + esc(p.caption || "") + "</figcaption></figure>"; }).join("")
    : '<div class="portfolio-empty"><h3>Results gallery coming soon</h3><p class="muted">We only share before-and-after photos with each client\'s written consent. Individual results vary.</p><a class="btn btn-ghost btn-sm" href="' + esc(B.instagram) + '" target="_blank" rel="noopener">See recent work on Instagram</a></div>';

  /* Mobile nav */
  var toggle = $(".nav-toggle"), nav = $("#site-nav");
  function closeNav() { nav.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); }
  toggle.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(open));
    if (open) { var first = nav.querySelector("a"); if (first) first.focus(); }
  });
  nav.addEventListener("click", function (e) { if (e.target.closest("a")) closeNav(); });
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("open")) { closeNav(); toggle.focus(); } });

  /* Studio clip: plays only on request, or automatically in view when motion is allowed */
  $$(".rebook").forEach(function (box) {
    var v = $("video", box), btn = $(".reel-toggle", box);
    function sync() { var p = !v.paused; btn.textContent = p ? "Pause clip" : "Play clip"; btn.setAttribute("aria-pressed", String(p)); }
    btn.addEventListener("click", function () { if (v.paused) v.play(); else v.pause(); });
    v.addEventListener("play", sync); v.addEventListener("pause", sync);
    if (!reduceMotion && "IntersectionObserver" in window) {
      var userPaused = false;
      btn.addEventListener("click", function () { userPaused = v.paused; });
      new IntersectionObserver(function (es) {
        es.forEach(function (en) {
          if (en.isIntersecting && !userPaused) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
          else if (!en.isIntersecting) v.pause();
        });
      }, { threshold: 0.5 }).observe(v);
    }
  });

  /* Reveal on scroll */
  if (!reduceMotion && "IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
    }, { threshold: 0.12 });
    $$(".reveal").forEach(function (el) { io.observe(el); });
  } else {
    $$(".reveal").forEach(function (el) { el.classList.add("in"); });
  }

  /* Owner review panel (?review=1): lists every open flag and the archived promos */
  if (reviewMode) {
    var items = [];
    (B.flags || []).forEach(function (f) { items.push("<li><strong>Business:</strong> " + esc(f) + "</li>"); });
    ((CB.bookingPortal || {}).flags || []).forEach(function (f) { items.push("<li><strong>Booking portal:</strong> " + esc(f) + "</li>"); });
    (hp.flags || []).forEach(function (f) { items.push("<li><strong>Brightening plan:</strong> " + esc(f) + "</li>"); });
    CB.services.forEach(function (s) { (s.flags || []).forEach(function (f) { items.push("<li><strong>" + esc(s.name) + ":</strong> " + esc(f) + "</li>"); }); });
    var arch = (CB.archive || []).map(function (a) {
      return "<li>" + esc(a.name) + " · " + esc(a.priceLabel) + (a.duration ? " · " + esc(a.duration) : "") + " · ran " + esc(a.ran) +
        ((a.flags || []).length ? " <em>(" + esc(a.flags.join(" ")) + ")</em>" : "") + "</li>";
    }).join("");
    var panel = $("#review-panel");
    panel.innerHTML = "<h2>Owner review</h2><p>Confirm these items before launch. Visitors never see this panel.</p><ul>" + items.join("") +
      "</ul><h3>Archived promotions</h3><ul>" + arch + '</ul><button class="btn btn-sm" type="button">Close</button>';
    panel.hidden = false;
    $("button", panel).addEventListener("click", function () { panel.hidden = true; });
  }
})();

/* Sticky header: compact state + current-section highlight */
(function () {
  var header = document.querySelector(".site-header");
  if (!header) return;
  var onScroll = function () { header.classList.toggle("scrolled", window.scrollY > 40); };
  window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  var links = Array.prototype.slice.call(document.querySelectorAll('.site-nav a[href^="#"]'));
  if (!("IntersectionObserver" in window) || !links.length) return;
  var byId = {};
  links.forEach(function (a) { byId[a.getAttribute("href").slice(1)] = a; });
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (!e.isIntersecting) return;
      links.forEach(function (a) { a.classList.remove("is-current"); a.removeAttribute("aria-current"); });
      var a = byId[e.target.id];
      if (a) { a.classList.add("is-current"); a.setAttribute("aria-current", "location"); }
    });
  }, { rootMargin: "-45% 0px -50% 0px" });
  Object.keys(byId).forEach(function (id) { var el = document.getElementById(id); if (el) io.observe(el); });
})();

/* Logo always returns to the very top of the page */
(function () {
  var logo = document.querySelector('.brand-logo[href="#top"]');
  if (!logo) return;
  logo.addEventListener("click", function (e) {
    e.preventDefault();
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: reduce ? "auto" : "smooth" });
    if (history.replaceState) history.replaceState(null, "", location.pathname + location.search);
    var nav = document.getElementById("site-nav"), t = document.querySelector(".nav-toggle");
    if (nav && nav.classList.contains("open")) { nav.classList.remove("open"); if (t) t.setAttribute("aria-expanded", "false"); }
  });
})();
