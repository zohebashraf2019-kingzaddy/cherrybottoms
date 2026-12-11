/* CherryBottoms booking portal (request mode).
 * Clients choose a service, date, time and payment preference, then send the request
 * to Diane by text or email. Nothing is booked or charged on this site until a live
 * calendar and payment provider are connected (see README → "Booking portal").
 */
(function () {
  "use strict";
  var CB = window.CB; if (!CB) return;
  var B = CB.business, P = CB.bookingPortal, HP = CB.hyperpigmentation;
  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function money(n) { return "$" + Math.round(n).toLocaleString("en-US"); }
  function pad(n) { return (n < 10 ? "0" : "") + n; }
  function ymd(d) { return d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()); }
  function toMin(hm) { var p = hm.split(":"); return +p[0] * 60 + +p[1]; }
  function fmtTime(m) { var h = Math.floor(m / 60), mm = m % 60, ap = h >= 12 ? "PM" : "AM"; return ((h % 12) || 12) + ":" + pad(mm) + " " + ap; }
  function fmtDate(d) { return d.toLocaleDateString("en-US", { weekday: "long", month: "long", day: "numeric" }); }
  function priceNum(str) { var m = String(str || "").match(/\d+/); return m ? +m[0] : null; }

  /* Bind shared links/text */
  var linkMap = { booking: B.booking, phone: B.phoneHref, email: "mailto:" + B.email, financing: B.financing };
  $$("[data-link]").forEach(function (a) { var u = linkMap[a.dataset.link]; if (u) a.href = u; });
  $$("[data-text]").forEach(function (el) { if (B[el.dataset.text]) el.textContent = B[el.dataset.text]; });

  var today = new Date(); today.setHours(0, 0, 0, 0);
  var bookable = CB.services.filter(function (s) {
    return s.status !== "archived" && !s.purchase && !(s.endsOn && s.endsOn < ymd(today)) && P.addOns.indexOf(s.id) === -1;
  });
  var addOnSvcs = CB.services.filter(function (s) { return P.addOns.indexOf(s.id) > -1 && s.status !== "archived"; });

  /* items: one entry per selected service, in the order the client added them */
  var st = { step: 1, items: [], date: null, time: null, pay: "visit", cat: "all", month: new Date(today.getFullYear(), today.getMonth(), 1) };
  function svcById(id) { return bookable.find(function (x) { return x.id === id; }); }
  function itemFor(id) { return st.items.find(function (it) { return it.svc.id === id; }); }

  /* ---------- Pricing / duration ---------- */
  function itemLines(it) {
    var s = it.svc, lines = [], price = 0, minutes = 0, known = true;
    if (s.id === "hyperpigmentation") {
      it.areas.forEach(function (i) { var a = HP.areas[i], p = a[it.pkg]; price += p; lines.push(["Lightening: " + a.area + (it.pkg === "three" ? " (3-session pkg)" : ""), money(p)]); });
      minutes = (s.minutes || 30) * Math.max(1, it.areas.length);
      if (it.areas.length >= HP.multiAreaMin) { var d = price * HP.multiAreaDiscount; price -= d; lines.push([Math.round(HP.multiAreaDiscount * 100) + "% multi-area discount", "−" + money(d)]); }
      if (!it.areas.length) { known = false; lines.push([s.name + " (choose areas)", "—"]); }
    } else {
      var p = it.option ? priceNum(it.option.price) : s.priceFrom;
      if (p == null) known = false; else price += p;
      minutes = s.minutes || 60;
      lines.push([s.name + (it.option ? " · " + it.option.name : ""), p == null ? "Confirmed by Diane" : money(p)]);
    }
    it.addOns.forEach(function (id) {
      var a = addOnSvcs.find(function (x) { return x.id === id; }); if (!a) return;
      price += a.priceFrom || 0; minutes += a.minutes || 15; lines.push([a.name.replace(" (add-on)", "") + " add-on", a.priceLabel]);
    });
    return { price: price, minutes: minutes, lines: lines, known: known };
  }
  function calc() {
    var out = { price: 0, minutes: 0, lines: [], deposits: [], known: true };
    st.items.forEach(function (it) {
      var r = itemLines(it);
      out.price += r.price; out.minutes += r.minutes; out.lines = out.lines.concat(r.lines);
      if (!r.known) out.known = false;
      if (it.svc.deposit) out.deposits.push(it.svc.name + ": " + it.svc.deposit);
    });
    out.partial = !out.known && out.price > 0;
    if (!st.items.length) out.price = null;
    else if (!out.known && !out.price) out.price = null;
    return out;
  }

  /* ---------- Step 1: services ---------- */
  var cats = [{ id: "all", label: "All" }].concat(CB.categories);
  $("#svc-filter").innerHTML = cats.map(function (c) { return '<button type="button" class="chip" data-cat="' + c.id + '" aria-pressed="' + (c.id === "all") + '">' + esc(c.label) + "</button>"; }).join("");
  $("#svc-filter").addEventListener("click", function (e) {
    var b = e.target.closest(".chip"); if (!b) return; st.cat = b.dataset.cat;
    $$(".chip", this).forEach(function (c) { c.setAttribute("aria-pressed", String(c === b)); }); renderServices();
  });

  function renderServices() {
    var list = bookable.filter(function (s) { return st.cat === "all" || s.categories.indexOf(st.cat) > -1; });
    $("#svc-list").innerHTML = list.map(function (s) {
      var on = !!itemFor(s.id);
      return '<button type="button" role="checkbox" class="svc" data-id="' + s.id + '" aria-checked="' + on + '">' +
        '<span class="svc-top"><span class="svc-name">' + esc(s.name) + '</span><span class="svc-price">' + esc(s.priceLabel) + "</span></span>" +
        '<span class="svc-meta">' + esc(s.duration || (s.minutes ? "About " + s.minutes + " min" : "")) + (s.deposit ? " · " + esc(s.deposit) : "") + "</span>" +
        '<span class="svc-desc">' + esc(s.description) + "</span>" +
        '<span class="svc-add" aria-hidden="true">' + (on ? "✓ Added" : "+ Add") + "</span></button>";
    }).join("");
  }
  $("#svc-list").addEventListener("click", function (e) {
    var b = e.target.closest(".svc"); if (!b) return;
    var added = toggleService(b.dataset.id);
    var live = $("#svc-live"); if (live) live.textContent = (added ? "Added " : "Removed ") + svcById(b.dataset.id).name + ". " + st.items.length + " selected.";
    if (added && window.innerWidth < 960) {
      var blk = $('.opt-block[data-item="' + b.dataset.id + '"]');
      (blk || $("#svc-options")).scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "center" });
    }
  });
  $("#svc-list").addEventListener("keydown", function (e) {
    if (["ArrowDown", "ArrowUp", "ArrowRight", "ArrowLeft"].indexOf(e.key) < 0) return;
    var items = $$(".svc", this), i = items.indexOf(document.activeElement); if (i < 0) return;
    e.preventDefault(); items[(i + (e.key === "ArrowDown" || e.key === "ArrowRight" ? 1 : items.length - 1)) % items.length].focus();
  });

  function addService(id) {
    var s = svcById(id); if (!s || itemFor(id)) return;
    st.items.push({ svc: s, option: s.options && s.options.length ? s.options[0] : null, areas: [], pkg: "single", addOns: [] });
  }
  function toggleService(id) {
    var it = itemFor(id), added;
    if (it) { st.items.splice(st.items.indexOf(it), 1); added = false; } else { addService(id); added = true; }
    st.time = null;
    renderServices(); renderOptions(); updateSummary(); validateStep1();
    return added;
  }

  function renderOptions() {
    var box = $("#svc-options");
    var html = st.items.map(function (it) {
      var s = it.svc, id = s.id, inner = "";
      if (s.options && s.options.length) {
        inner += '<fieldset><legend>Choose an option</legend><div class="opt-row">' + s.options.map(function (o, i) {
          return '<label class="opt"><input type="radio" name="opt-' + id + '" data-item="' + id + '" data-kind="opt" value="' + i + '"' + (it.option === o ? " checked" : "") + "><span>" + esc(o.name) + "<strong>" + esc(o.price) + "</strong></span></label>";
        }).join("") + "</div></fieldset>";
      }
      if (id === "hyperpigmentation") {
        inner += '<fieldset><legend>Session type</legend><div class="opt-row">' +
          '<label class="opt"><input type="radio" name="pkg-' + id + '" data-item="' + id + '" data-kind="pkg" value="single"' + (it.pkg === "single" ? " checked" : "") + "><span>Single session</span></label>" +
          '<label class="opt"><input type="radio" name="pkg-' + id + '" data-item="' + id + '" data-kind="pkg" value="three"' + (it.pkg === "three" ? " checked" : "") + "><span>3-session package<strong>save 10%</strong></span></label></div></fieldset>" +
          '<fieldset><legend>Areas <span class="muted small">(choose ' + HP.multiAreaMin + "+ for " + Math.round(HP.multiAreaDiscount * 100) + "% off)</span></legend><div class=\"area-grid\">" +
          HP.areas.map(function (a, i) {
            return '<label class="opt"><input type="checkbox" name="area-' + id + '" data-item="' + id + '" data-kind="area" value="' + i + '"' + (it.areas.indexOf(i) > -1 ? " checked" : "") + "><span>" + esc(a.area) + "<strong>" + money(a[it.pkg]) + "</strong></span></label>";
          }).join("") + "</div></fieldset>";
      }
      if (s.categories.indexOf("facials") > -1 && id !== "skincare-consult" && addOnSvcs.length) {
        inner += '<fieldset><legend>Add-ons</legend><div class="opt-row">' + addOnSvcs.map(function (a) {
          return '<label class="opt"><input type="checkbox" name="addon-' + id + '" data-item="' + id + '" data-kind="addon" value="' + a.id + '"' + (it.addOns.indexOf(a.id) > -1 ? " checked" : "") + "><span>" + esc(a.name.replace(" (add-on)", "")) + "<strong>+" + esc(a.priceLabel) + "</strong></span></label>";
        }).join("") + "</div></fieldset>";
      }
      var r = itemLines(it);
      return '<div class="opt-block" data-item="' + id + '"><div class="opt-head"><h3>' + esc(s.name) + '</h3><span class="opt-sub">' +
        (r.known ? money(r.price) : esc(s.priceLabel)) + " · about " + r.minutes + ' min</span>' +
        '<button type="button" class="opt-remove" data-remove="' + id + '">Remove<span class="sr"> ' + esc(s.name) + "</span></button></div>" + inner + "</div>";
    }).join("");
    box.innerHTML = st.items.length ? '<p class="opt-title">Your selection <span>(' + st.items.length + ")</span></p>" + html +
      '<p class="small muted add-more">Want to add another treatment? Tap it above. Everything is booked as one appointment.</p>' : "";
    box.hidden = !st.items.length;
  }
  $("#svc-options").addEventListener("change", function (e) {
    var t = e.target, it = itemFor(t.dataset.item); if (!it) return;
    var k = t.dataset.kind, blk = t.closest(".opt-block");
    if (k === "opt") it.option = it.svc.options[+t.value];
    if (k === "pkg") it.pkg = t.value;
    if (k === "area") it.areas = $$('input[data-kind="area"]:checked', blk).map(function (c) { return +c.value; });
    if (k === "addon") it.addOns = $$('input[data-kind="addon"]:checked', blk).map(function (c) { return c.value; });
    st.time = null;
    var keep = t.name + "|" + t.value; renderOptions();
    var again = $$("#svc-options input").find(function (i) { return i.name + "|" + i.value === keep; }); if (again) again.focus();
    updateSummary(); validateStep1();
  });
  $("#svc-options").addEventListener("click", function (e) {
    var b = e.target.closest("[data-remove]"); if (!b) return;
    toggleService(b.dataset.remove);
    var first = $(".svc"); if (first) first.focus();
  });
  function validateStep1() {
    var missing = st.items.filter(function (it) { return it.svc.id === "hyperpigmentation" && !it.areas.length; });
    var ok = st.items.length > 0 && !missing.length, btn = $('[data-next="2"]');
    btn.disabled = !ok;
    btn.textContent = !st.items.length ? "Choose a date" : missing.length ? "Pick your lightening areas" : "Choose a date (" + st.items.length + (st.items.length > 1 ? " services" : " service") + ")";
    return ok;
  }

  /* ---------- Step 2: calendar ---------- */
  var lastDay = new Date(today); lastDay.setDate(lastDay.getDate() + P.daysAhead);

  function slotsFor(d) {
    var hrs = P.hours[d.getDay()]; if (!hrs || P.closedDates.indexOf(ymd(d)) > -1) return [];
    var open = toMin(hrs[0]), close = toMin(hrs[1]), dur = calc().minutes || 60, out = [];
    var earliest = new Date(Date.now() + P.leadHours * 3600e3);
    for (var m = open; m + dur <= close; m += P.slotStep) {
      var t = new Date(d); t.setHours(0, m, 0, 0);
      if (t >= earliest) out.push(m);
    }
    return out;
  }
  function dayOpen(d) { return d >= today && d <= lastDay && slotsFor(d).length > 0; }

  function renderCalendar(focusDate) {
    var m = st.month, y = m.getFullYear(), mo = m.getMonth();
    $("#cal-month").textContent = m.toLocaleDateString("en-US", { month: "long", year: "numeric" });
    $("#cal-prev").disabled = y === today.getFullYear() && mo === today.getMonth();
    $("#cal-next").disabled = new Date(y, mo + 1, 1) > lastDay;
    var first = new Date(y, mo, 1).getDay(), days = new Date(y, mo + 1, 0).getDate(), html = "";
    for (var i = 0; i < first; i++) html += '<span class="cal-blank" aria-hidden="true"></span>';
    for (var dd = 1; dd <= days; dd++) {
      var d = new Date(y, mo, dd), open = dayOpen(d), sel = st.date && ymd(st.date) === ymd(d), isToday = ymd(d) === ymd(today);
      html += '<button type="button" class="cal-day' + (open ? " open" : "") + (isToday ? " today" : "") + '" data-date="' + ymd(d) + '"' +
        (open ? "" : " disabled") + ' aria-pressed="' + !!sel + '" aria-label="' + esc(fmtDate(d)) + (open ? "" : ", unavailable") + '">' + dd + "</button>";
    }
    $("#cal-grid").innerHTML = html;
    if (focusDate) { var f = $('.cal-day[data-date="' + focusDate + '"]'); if (f && !f.disabled) f.focus(); }
  }
  $("#cal-prev").addEventListener("click", function () { st.month = new Date(st.month.getFullYear(), st.month.getMonth() - 1, 1); renderCalendar(); });
  $("#cal-next").addEventListener("click", function () { st.month = new Date(st.month.getFullYear(), st.month.getMonth() + 1, 1); renderCalendar(); });
  $("#cal-grid").addEventListener("click", function (e) {
    var b = e.target.closest(".cal-day.open"); if (!b) return;
    var p = b.dataset.date.split("-"); st.date = new Date(+p[0], +p[1] - 1, +p[2]); st.time = null;
    renderCalendar(); renderSlots(); updateSummary(); validateStep2();
    var firstSlot = $(".slot"); if (firstSlot && window.innerWidth < 960) firstSlot.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "center" });
  });
  $("#cal-grid").addEventListener("keydown", function (e) {
    var map = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }; if (!(e.key in map)) return;
    var cur = document.activeElement.dataset && document.activeElement.dataset.date; if (!cur) return;
    e.preventDefault();
    var p = cur.split("-"), d = new Date(+p[0], +p[1] - 1, +p[2]);
    for (var tries = 0; tries < 60; tries++) {
      d.setDate(d.getDate() + map[e.key]);
      if (d < today || d > lastDay) return;
      if (dayOpen(d)) break;
    }
    if (d.getMonth() !== st.month.getMonth()) { st.month = new Date(d.getFullYear(), d.getMonth(), 1); }
    renderCalendar(ymd(d));
  });

  function renderSlots() {
    var box = $("#slot-list");
    if (!st.date) { $("#slots-title").textContent = "Select a day"; box.innerHTML = '<p class="slot-empty">Choose an open day on the calendar to see times.</p>'; return; }
    $("#slots-title").textContent = fmtDate(st.date);
    var slots = slotsFor(st.date);
    var groups = [["Morning", 0, 720], ["Afternoon", 720, 1020], ["Evening", 1020, 1440]];
    box.innerHTML = groups.map(function (g) {
      var s = slots.filter(function (m) { return m >= g[1] && m < g[2]; }); if (!s.length) return "";
      return '<div class="slot-group"><p class="slot-label">' + g[0] + '</p><div class="slot-row">' + s.map(function (m) {
        return '<button type="button" role="radio" class="slot" data-m="' + m + '" aria-checked="' + (st.time === m) + '">' + fmtTime(m) + "</button>";
      }).join("") + "</div></div>";
    }).join("") || '<p class="slot-empty">No times left this day. Try another date.</p>';
  }
  $("#slot-list").addEventListener("click", function (e) {
    var b = e.target.closest(".slot"); if (!b) return;
    st.time = +b.dataset.m; renderSlots(); updateSummary(); validateStep2();
    var nb = $('[data-next="3"]'); if (window.innerWidth < 960) nb.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "center" });
  });
  function validateStep2() { var ok = !!st.date && st.time != null; $('[data-next="3"]').disabled = !ok; return ok; }

  /* ---------- Step 3: details ---------- */
  function readDetails() {
    return {
      first: $("#d-first").value.trim(), last: $("#d-last").value.trim(),
      phone: $("#d-phone").value.trim(), email: $("#d-email").value.trim(),
      visit: ($('input[name="visit"]:checked') || {}).value || "", notes: $("#d-notes").value.trim()
    };
  }
  function validateDetails() {
    var d = readDetails(), errs = [];
    function mark(id, bad) { var el = $(id); if (bad) el.setAttribute("aria-invalid", "true"); else el.removeAttribute("aria-invalid"); }
    mark("#d-first", !d.first); if (!d.first) errs.push("Add your first name.");
    mark("#d-last", !d.last); if (!d.last) errs.push("Add your last name.");
    var phoneBad = d.phone.replace(/\D/g, "").length < 10; mark("#d-phone", phoneBad); if (phoneBad) errs.push("Add a 10-digit mobile number so Diane can text you.");
    var emailBad = d.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(d.email); mark("#d-email", emailBad); if (emailBad) errs.push("Check your email address.");
    var box = $("#d-errors");
    if (errs.length) { box.innerHTML = "<ul>" + errs.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>"; box.hidden = false; var f = $('#details [aria-invalid="true"]'); if (f) f.focus(); return false; }
    box.hidden = true; return true;
  }

  /* ---------- Step 4: review & pay ---------- */
  function payOptions() {
    var opts = [];
    if (P.payment.onlineDeposits && P.payment.checkoutUrl) opts.push({ id: "deposit", title: "Pay deposit online", desc: "Secure checkout. Your deposit is applied to your service." });
    if (P.payment.payAtVisit) opts.push({ id: "visit", title: "Pay at your appointment", desc: "Card or cash in the studio after your service." });
    if (P.payment.cherry) opts.push({ id: "cherry", title: "Monthly payments with Cherry", desc: "Apply in minutes. Approval and terms are set by Cherry and its lending partners.", link: B.financing });
    return opts;
  }
  function renderReview() {
    var c = calc(), d = readDetails();
    var dep = c.deposits.length ? '<p class="deposit-note"><strong>Deposit:</strong> ' + esc(c.deposits.join("; ")) + ". Diane sends a secure payment link when she confirms your time.</p>" : "";
    $("#review").innerHTML =
      '<div class="review-card"><div><p class="eyebrow">Treatment</p>' + c.lines.map(function (l) { return "<p><span>" + esc(l[0]) + "</span><strong>" + esc(l[1]) + "</strong></p>"; }).join("") +
      (c.price != null ? '<p class="review-total"><span>Estimated total' + (c.partial ? " (some prices confirmed by Diane)" : "") + "</span><strong>" + money(c.price) + "</strong></p>" : "") + "</div>" +
      '<div><p class="eyebrow">When</p><p>' + esc(fmtDate(st.date)) + "<br>" + fmtTime(st.time) + "–" + fmtTime(st.time + c.minutes) + "<br>about " + c.minutes + " min total</p></div>" +
      '<div><p class="eyebrow">Client</p><p>' + esc(d.first + " " + d.last) + "<br>" + esc(d.phone) + (d.email ? "<br>" + esc(d.email) : "") + "<br>" + esc(d.visit) + "</p></div></div>" + dep;
    var opts = payOptions(); if (!opts.some(function (o) { return o.id === st.pay; })) st.pay = opts[0].id;
    $("#pay-list").innerHTML = opts.map(function (o) {
      return '<label class="pay"><input type="radio" name="pay" value="' + o.id + '"' + (st.pay === o.id ? " checked" : "") + '><span><strong>' + esc(o.title) + "</strong><span>" + esc(o.desc) + "</span>" +
        (o.link ? '<a href="' + esc(o.link) + '" target="_blank" rel="noopener">Check your options with Cherry ↗</a>' : "") + "</span></label>";
    }).join("") + (P.payment.onlineDeposits ? "" : '<p class="small muted">Online deposits are coming soon. For now, any required deposit is sent by Diane as a secure link.</p>');
  }
  $("#pay-list").addEventListener("change", function (e) { if (e.target.name === "pay") { st.pay = e.target.value; updateSummary(); } });

  function requestText() {
    var c = calc(), d = readDetails(), payTitle = (payOptions().find(function (o) { return o.id === st.pay; }) || {}).title;
    return [
      "Hi Diane! I'd like to book an appointment.",
      "",
      st.items.length > 1 ? "Services (" + st.items.length + "), back to back:" : "Service:",
      c.lines.map(function (l) { return "• " + l[0] + " (" + l[1] + ")"; }).join("\n"),
      "Requested: " + fmtDate(st.date) + " at " + fmtTime(st.time) + " (about " + c.minutes + " min total)",
      c.price != null ? "Estimated total: " + money(c.price) + (c.partial ? " + items Diane prices" : "") : null,
      "Payment: " + payTitle,
      "",
      "Name: " + d.first + " " + d.last,
      "Phone: " + d.phone,
      d.email ? "Email: " + d.email : null,
      "Client: " + d.visit,
      d.notes ? "Notes: " + d.notes : null,
      "",
      "(Sent from the CherryBottoms website booking page)"
    ].filter(function (x) { return x !== null; }).join("\n");
  }

  $$("[data-send]").forEach(function (b) {
    b.addEventListener("click", function () {
      var box = $("#r-errors");
      if (!$("#agree").checked) { box.textContent = "Please tick the box to confirm you understand this is a request."; box.hidden = false; $("#agree").focus(); return; }
      box.hidden = true;
      var text = requestText(), d = readDetails(), url;
      if (b.dataset.send === "email") {
        url = "mailto:" + B.email + "?subject=" + encodeURIComponent("Booking request: " + st.items.map(function (it) { return it.svc.name; }).join(" + ") + " · " + fmtDate(st.date) + " " + fmtTime(st.time)) + "&body=" + encodeURIComponent(text);
        $("#done-msg").innerHTML = "Your request is written out in your email app. Press <strong>send</strong> so it reaches Diane. She'll reply to confirm your time.";
      } else {
        url = "sms:" + B.phoneHref.replace("tel:", "") + "?&body=" + encodeURIComponent(text);
      }
      $("#done-copy").textContent = text;
      if (st.pay === "cherry") window.open(B.financing, "_blank", "noopener");
      goTo(5);
      window.location.href = url;
    });
  });
  $("#copy-btn").addEventListener("click", function () {
    var t = $("#done-copy").textContent, btn = this;
    if (navigator.clipboard) navigator.clipboard.writeText(t).then(function () { btn.textContent = "Copied"; });
  });

  /* ---------- Summary ---------- */
  function updateSummary() {
    var c = calc(), rows = [];
    if (st.items.length) rows.push(["Treatments" + (st.items.length > 1 ? " (" + st.items.length + ")" : ""), c.lines.map(function (l) { return esc(l[0]) + " <span>" + esc(l[1]) + "</span>"; }).join("<br>")]);
    else rows.push(["Treatments", '<span class="muted">Add one or more</span>']);
    if (st.items.length) rows.push(["Length", "About " + c.minutes + " min"]);
    rows.push(["Date", st.date ? esc(fmtDate(st.date)) : '<span class="muted">Pick a day</span>']);
    rows.push(["Time", st.time != null ? fmtTime(st.time) + (st.items.length ? "–" + fmtTime(st.time + c.minutes) : "") : '<span class="muted">Pick a time</span>']);
    if (st.step >= 4) { var po = payOptions().find(function (o) { return o.id === st.pay; }); if (po) rows.push(["Payment", esc(po.title)]); }
    if (c.deposits.length) rows.push(["Deposit", c.deposits.map(esc).join("<br>")]);
    $("#summary").innerHTML = rows.map(function (r) { return "<dt>" + r[0] + "</dt><dd>" + r[1] + "</dd>"; }).join("");
    $("#sum-total").textContent = !st.items.length ? "—" : c.price == null ? "Confirmed by Diane" : money(c.price) + (c.partial ? "+" : "");
  }

  /* ---------- Step navigation ---------- */
  function goTo(n) {
    st.step = n;
    $$(".step-panel").forEach(function (p) { p.hidden = +p.dataset.panel !== n; });
    $$(".steps li").forEach(function (li) {
      var s = +li.dataset.step;
      li.classList.toggle("done", s < n);
      if (s === n) li.setAttribute("aria-current", "step"); else li.removeAttribute("aria-current");
    });
    $(".steps").hidden = n === 5;
    if (n === 2) { if (st.date && !dayOpen(st.date)) { st.date = null; st.time = null; } renderCalendar(); renderSlots(); validateStep2(); }
    if (n === 4) renderReview();
    updateSummary();
    var panel = $('[data-panel="' + n + '"]'), title = panel.querySelector("h2");
    title.setAttribute("tabindex", "-1"); title.focus({ preventScroll: true });
    $(".portal-head").scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth" });
  }
  $$("[data-next]").forEach(function (b) {
    b.addEventListener("click", function () {
      var n = +b.dataset.next;
      if (n === 2 && !validateStep1()) return;
      if (n === 3 && !validateStep2()) return;
      if (n === 4 && !validateDetails()) return;
      goTo(n);
    });
  });
  $$("[data-prev]").forEach(function (b) { b.addEventListener("click", function () { goTo(+b.dataset.prev); }); });

  /* ---------- Deep links: book.html?service=id&option=1&areas=0,2&pkg=three ---------- */
  var q = new URLSearchParams(location.search);
  (q.get("service") || "").split(",").filter(Boolean).forEach(addService);
  var hpItem = itemFor("hyperpigmentation");
  if (hpItem) {
    if (q.get("pkg") === "three") hpItem.pkg = "three";
    if (q.get("areas")) hpItem.areas = q.get("areas").split(",").map(Number).filter(function (i) { return HP.areas[i]; });
  }
  var first = st.items[0];
  if (first && q.get("option") && first.svc.options && first.svc.options[+q.get("option")]) first.option = first.svc.options[+q.get("option")];
  renderServices(); renderOptions(); validateStep1(); updateSummary();
})();
