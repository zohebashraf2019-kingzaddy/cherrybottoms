/* "Ask Diane" questions form.
   With contactForm.endpoint set (e.g. Formspree), it posts there.
   Without one, it opens a pre-written text or email to Diane. Nothing is stored by this site. */
(function () {
  var CB = window.CB;
  var form = document.getElementById("ask-form");
  if (!CB || !form) return;
  var B = CB.business || {};
  var endpoint = ((CB.contactForm || {}).endpoint || "").trim();
  var $ = function (id) { return document.getElementById(id); };

  /* Topics: general first, then every live service grouped by category */
  var today = new Date().toISOString().slice(0, 10);
  var live = (CB.services || []).filter(function (s) { return s.status !== "archived" && !(s.endsOn && s.endsOn < today); });
  var esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var html = ["General question", "Booking & availability", "Gift cards", "Packages & pricing", "Payment plans (Cherry)", "Aftercare"]
    .map(function (t) { return "<option>" + esc(t) + "</option>"; }).join("");
  (CB.categories || []).forEach(function (c) {
    var items = live.filter(function (s) { return s.categories && s.categories[0] === c.id; });
    if (items.length) html += '<optgroup label="' + esc(c.label) + '">' + items.map(function (s) { return "<option>" + esc(s.name) + "</option>"; }).join("") + "</optgroup>";
  });
  $("ask-topic").innerHTML = html;

  /* /contact?topic=Vajacial#ask preselects a topic (added to the list if it isn't there yet) */
  var qTopic = (location.search.match(/[?&]topic=([^&#]*)/) || [])[1];
  if (qTopic) {
    qTopic = decodeURIComponent(qTopic.replace(/\+/g, " ")).slice(0, 80);
    var sel = $("ask-topic"), found = false;
    Array.prototype.forEach.call(sel.options, function (o) { if (o.text === qTopic) found = true; });
    if (!found) { var o = document.createElement("option"); o.textContent = qTopic; sel.insertBefore(o, sel.options[1] || null); }
    sel.value = qTopic;
  }

  /* Let links like <a href="#ask" data-ask-topic="Gift cards"> preselect a topic */
  document.addEventListener("click", function (e) {
    var a = e.target.closest("[data-ask-topic]"); if (!a) return;
    $("ask-topic").value = a.dataset.askTopic;
  });

  function reply() { return (form.querySelector('input[name="reply"]:checked') || {}).value || "Text"; }
  function modeNote() {
    $("ask-mode").textContent = endpoint ? "" :
      (reply() === "Email" ? "Opens your email app with the message ready to send." : "Opens your messages app with the text ready to send.");
  }
  form.addEventListener("change", modeNote); modeNote();

  function validate() {
    var errs = [], bad = [];
    var name = $("ask-name").value.trim(), email = $("ask-email").value.trim(), phone = $("ask-phone").value.trim(), msg = $("ask-msg").value.trim();
    [$("ask-name"), $("ask-email"), $("ask-phone"), $("ask-msg")].forEach(function (el) { el.removeAttribute("aria-invalid"); });
    if (!name) { errs.push("Please add your name."); bad.push("ask-name"); }
    if (!email && !phone) { errs.push("Add an email or phone number so Diane can reply."); bad.push("ask-email", "ask-phone"); }
    if (email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) { errs.push("That email address doesn't look right."); bad.push("ask-email"); }
    if (phone && phone.replace(/\D/g, "").length < 10) { errs.push("Please enter a 10-digit phone number."); bad.push("ask-phone"); }
    if (reply() === "Email" && !email) { errs.push("You chose email replies, so please add your email."); bad.push("ask-email"); }
    if ((reply() === "Text" || reply() === "Call") && !phone && endpoint) { errs.push("You chose " + reply().toLowerCase() + " replies, so please add your phone number."); bad.push("ask-phone"); }
    if (msg.length < 5) { errs.push("Please write your question."); bad.push("ask-msg"); }
    if (!$("ask-ok").checked) { errs.push("Please agree to be contacted about your question."); }
    bad.forEach(function (id) { $(id).setAttribute("aria-invalid", "true"); });
    var box = $("ask-errors");
    box.hidden = !errs.length;
    box.innerHTML = errs.length ? "<ul>" + errs.map(function (e) { return "<li>" + esc(e) + "</li>"; }).join("") + "</ul>" : "";
    if (errs.length) box.focus && $(bad[0] || "ask-ok").focus();
    return !errs.length;
  }

  function messageText() {
    return [
      "Hi Diane! A question from the CherryBottoms website.",
      "Name: " + $("ask-name").value.trim(),
      "About: " + $("ask-topic").value,
      $("ask-email").value.trim() ? "Email: " + $("ask-email").value.trim() : null,
      $("ask-phone").value.trim() ? "Phone: " + $("ask-phone").value.trim() : null,
      "Best way to reach me: " + reply(),
      "",
      $("ask-msg").value.trim()
    ].filter(function (l) { return l !== null; }).join("\n");
  }

  function done(text) {
    var s = $("ask-status");
    s.hidden = false; s.className = "ask-status ok"; s.textContent = text; s.focus();
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    if (form.company.value) return; // bot trap
    if (!validate()) return;
    var btn = $("ask-send");

    if (!endpoint) {
      var text = messageText();
      var url = reply() === "Email"
        ? "mailto:" + B.email + "?subject=" + encodeURIComponent("Question: " + $("ask-topic").value) + "&body=" + encodeURIComponent(text)
        : "sms:" + (B.phoneHref || "").replace("tel:", "") + "?&body=" + encodeURIComponent(text);
      window.location.href = url;
      done("Your " + (reply() === "Email" ? "email" : "text") + " app should open with your question written out. Press send there to reach Diane.");
      return;
    }

    btn.disabled = true; btn.textContent = "Sending…";
    var data = new FormData(form);
    data.delete("company");
    data.set("reply", reply());
    data.set("_subject", "Website question: " + $("ask-topic").value);
    fetch(endpoint, { method: "POST", body: data, headers: { Accept: "application/json" } })
      .then(function (r) { if (!r.ok) throw new Error(r.status); })
      .then(function () {
        form.reset(); modeNote();
        done("Thank you! Your question is on its way. Diane will get back to you soon.");
      })
      .catch(function () {
        var s = $("ask-status");
        s.hidden = false; s.className = "ask-status err";
        s.innerHTML = 'Sorry, that didn\'t send. Please text <a href="' + esc(B.phoneHref) + '">' + esc(B.phone || "Diane") + '</a> or email <a href="mailto:' + esc(B.email) + '">' + esc(B.email) + "</a>.";
      })
      .then(function () { btn.disabled = false; btn.textContent = "Send my question"; });
  });
})();
