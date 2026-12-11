/* CherryBottoms gift card designer: preview only. Purchase and delivery happen on GlossGenius. */
(function () {
  var CB = window.CB;
  var root = document.getElementById("gift-cards");
  if (!CB || !root) return;
  var G = CB.giftCards || {};
  var $ = function (s) { return root.querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(root.querySelectorAll(s)); };

  var designs = [
    { id: "signature", label: "With Love" },
    { id: "cherry", label: "Thank You" },
    { id: "blush", label: "Happy Birthday" },
    { id: "pearl", label: "Just Because" },
    { id: "noir", label: "Celebrate You" },
    { id: "holiday", label: "Happy Holidays" },
    { id: "champagne", label: "Treat Yourself" }
  ];
  var amounts = G.amounts || [50, 75, 100, 200];
  var min = G.customMin || 25, max = G.customMax || 1000;
  var st = { amount: amounts[0], custom: false, design: designs[0], who: "other" };

  if (G.url) $("#gc-buy").href = G.url;
  $("#gc-custom").min = min; $("#gc-custom").max = max;
  $("#gc-custom-hint").textContent = "Any amount from $" + min + " to $" + max.toLocaleString() + ".";

  $("#gc-amounts").innerHTML = amounts.map(function (a, i) {
    return '<button type="button" class="chip" data-amt="' + a + '" aria-pressed="' + (i === 0) + '">$' + a + "</button>";
  }).join("") + '<button type="button" class="chip" data-amt="custom" aria-pressed="false">Custom amount</button>';

  $("#gc-designs").innerHTML = designs.map(function (d, i) {
    return '<button type="button" role="radio" class="gc-swatch gc-' + d.id + '" data-design="' + d.id + '" aria-checked="' + (i === 0) + '"><span>' + d.label + "</span></button>";
  }).join("");

  function money(n) { return "$" + Number(n).toLocaleString(); }
  function amountValue() {
    if (!st.custom) return st.amount;
    var v = parseInt($("#gc-custom").value, 10);
    return isNaN(v) ? null : v;
  }

  function covers(v) {
    if (!v) return "";
    var today = new Date().toISOString().slice(0, 10);
    var addOns = ((CB.bookingPortal || {}).addOns) || [];
    var list = (CB.services || []).filter(function (s) {
      return s.priceFrom && !s.purchase && s.status !== "archived" && !(s.endsOn && s.endsOn < today) &&
        addOns.indexOf(s.id) === -1 && s.priceFrom <= v;
    }).sort(function (a, b) { return b.priceFrom - a.priceFrom; }).slice(0, 4);
    if (!list.length) return "";
    return '<p class="eyebrow">At current menu prices, ' + money(v) + " covers</p><ul>" +
      list.map(function (s) { return "<li><span>" + esc(s.name) + "</span><strong>" + esc(s.priceLabel) + "</strong></li>"; }).join("") +
      '</ul><p class="small muted">Prices can change. Gift cards can be used toward any service.</p>';
  }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }

  function render() {
    var v = amountValue();
    var valid = v && v >= min && v <= max;
    var card = $("#gc-card");
    card.className = "gc-card gc-" + st.design.id;
    $("#gc-occasion").textContent = st.who === "self" && st.design.id === "signature" ? "Treat Yourself" : st.design.label;
    $("#gc-amount").textContent = valid ? money(v) : "$—";
    var to = $("#gc-to-in").value.trim(), from = $("#gc-from-in").value.trim();
    $("#gc-to").textContent = st.who === "self" ? "A treat for me" : "For " + (to || "someone special");
    $("#gc-from").textContent = st.who === "self" || !from ? "" : "From " + from;
    var msg = $("#gc-msg").value.trim();
    $("#gc-message").hidden = !msg;
    $("#gc-message").textContent = msg ? "“" + msg + "”" : "";
    $("#gc-count").textContent = $("#gc-msg").value.length;
    $("#gc-names").hidden = st.who === "self";
    $("#gc-custom").setAttribute("aria-invalid", st.custom && $("#gc-custom").value && !valid ? "true" : "false");
    $("#gc-covers").innerHTML = valid ? covers(v) : "";
    card.setAttribute("aria-label", "Gift card preview: " + $("#gc-occasion").textContent + ", " + (valid ? money(v) : "amount not set"));
  }

  $("#gc-amounts").addEventListener("click", function (e) {
    var b = e.target.closest(".chip"); if (!b) return;
    $$("#gc-amounts .chip").forEach(function (c) { c.setAttribute("aria-pressed", String(c === b)); });
    st.custom = b.dataset.amt === "custom";
    if (!st.custom) st.amount = +b.dataset.amt;
    $("#gc-custom-wrap").hidden = !st.custom;
    if (st.custom) $("#gc-custom").focus();
    render();
  });
  $("#gc-designs").addEventListener("click", function (e) {
    var b = e.target.closest(".gc-swatch"); if (!b) return;
    st.design = designs.filter(function (d) { return d.id === b.dataset.design; })[0];
    $$(".gc-swatch").forEach(function (s) { s.setAttribute("aria-checked", String(s === b)); });
    render();
  });
  $$("[data-for]").forEach(function (b) {
    b.addEventListener("click", function () {
      st.who = b.dataset.for;
      $$("[data-for]").forEach(function (c) { c.setAttribute("aria-pressed", String(c === b)); });
      render();
    });
  });
  ["#gc-custom", "#gc-to-in", "#gc-from-in", "#gc-msg"].forEach(function (s) { $(s).addEventListener("input", render); });
  $("#gift-form").addEventListener("submit", function (e) { e.preventDefault(); });

  $("#gc-copy").addEventListener("click", function () {
    var v = amountValue();
    var lines = ["CherryBottoms Aesthetics gift card",
      "Amount: " + (v ? money(v) : "not set"),
      "Design: " + $("#gc-occasion").textContent,
      st.who === "self" ? "For: myself" : "To: " + ($("#gc-to-in").value.trim() || "(recipient name)"),
      st.who === "self" ? null : "From: " + ($("#gc-from-in").value.trim() || "(your name)"),
      $("#gc-msg").value.trim() ? "Message: " + $("#gc-msg").value.trim() : null
    ].filter(Boolean).join("\n");
    var status = $("#gc-copy-status");
    var done = function () { status.textContent = "Copied. Now tap “Continue to secure checkout” and paste your details there."; };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(lines).then(done, function () { status.textContent = lines; });
    } else { status.textContent = lines; }
  });

  render();
})();
