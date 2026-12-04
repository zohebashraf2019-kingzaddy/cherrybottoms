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
  var linkMap = { booking: B.booking, financing: B.financing, instagram: B.instagram, facebook: B.facebook,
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
    var opts = s.options && s.options.length
      ? '<ul class="options">' + s.options.map(function (o) { return "<li><span>" + esc(o.name) + "</span><strong>" + esc(o.price) + "</strong></li>"; }).join("") + "</ul>"
      : "";
    var note = s.status === "needs-confirmation" ? '<p class="note">Please confirm current pricing and availability when you book.</p>' : "";
    var flags = reviewMode && s.flags && s.flags.length
      ? '<ul class="flags">' + s.flags.map(function (f) { return "<li>" + esc(f) + "</li>"; }).join("") + "</ul>" : "";
    return '<article class="card">' +
      "<h4>" + esc(s.name) + "</h4>" +
      '<div class="price">' + esc(s.priceLabel) + "</div>" +
      '<div class="meta">' + meta.join("") + "</div>" +
      opts + "<p>" + esc(s.description) + "</p>" + note + flags +
      '<a class="btn btn-sm" href="' + esc(B.booking) + '" target="_blank" rel="noopener">Book on GlossGenius<span class="sr"> (' + esc(s.name) + ")</span></a>" +
      "</article>";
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

  /* Hyperpigmentation table */
  var hp = CB.hyperpigmentation;
  $("#hp-note").textContent = hp.note;
  $("#hp-prices").innerHTML = hp.areas.map(function (r) {
    return "<tr><th scope=\"row\">" + esc(r.area) + "</th><td>$" + r.single + "</td><td>$" + r.three + "</td></tr>";
  }).join("");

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
