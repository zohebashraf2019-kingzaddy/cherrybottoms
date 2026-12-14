"""Page content for the CherryBottoms Aesthetics site. Edit copy here, then run tools/build.py.

Copy rules (from the owner brief):
- Never invent testimonials, results, qualifications, awards or prices.
- Prices, durations and deposits come from services.js.
- Treatment guidance that Diane has not yet approved is listed in each page's FLAGS,
  which appear in review mode (add ?review=1 to any URL).
"""
from build import *

# ======================================================================
# Shared pieces
# ======================================================================
def price_rows(items):
    """items: list of (service_id, option_filter or None). Mirrors app.js renderPrices()."""
    rows = []
    for sid, opt in items:
        s = svc(sid)
        if s.get("status") == "archived":
            continue
        meta = " · ".join(x for x in [s.get("duration") or "", s.get("deposit") or ""] if x)
        opts = [o for o in (s.get("options") or []) if not opt or o["name"].lower().startswith(opt.lower())]
        if s.get("purchase"):
            label = s["name"]
            price = s["priceLabel"] + (' <s class="was">%s</s>' % esc(s["compareAt"]) if s.get("compareAt") else "")
            rows.append((label, meta, price, s))
        elif opts and not any(o["price"] in ("Included",) for o in opts):
            for o in opts:
                rows.append(("%s, %s" % (s["name"], o["name"].lower()), meta, esc(o["price"]), s))
        else:
            rows.append((s["name"], meta, esc(s["priceLabel"]), s))
    body = ""
    for label, meta, price, s in rows:
        note = '<span class="opt-note">%s</span>' % esc(meta) if meta else ""
        conf = '<span class="opt-note">Please confirm current pricing when you book.</span>' if s.get("status") == "needs-confirmation" else ""
        body += '<tr><td>%s%s%s</td><td class="p">%s</td></tr>' % (esc(label), note, conf, price)
    return body

def price_table(items):
    data = json.dumps([{"id": a, "opt": b} for a, b in items])
    return ('<table class="price-table" data-prices=\'%s\'><thead><tr><th scope="col">Treatment</th><th scope="col" class="p">Price</th></tr></thead><tbody>%s</tbody></table>'
            % (esc(data), price_rows(items)))

def faq_html(qas, group=None):
    out = '<div class="faq-group">' + ('<h3>%s</h3>' % esc(group) if group else "")
    for q, a in qas:
        out += '<details><summary>%s</summary><div class="faq-a"><div>%s</div></div></details>' % (esc(q), a)
    return out + "</div>"

def faq_ld(qas):
    import re
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qas]}

def ul(items, cls="ticks"):
    return '<ul class="%s">%s</ul>' % (cls, "".join("<li>%s</li>" % i for i in items))

def ol(items):
    return '<ol class="numbered">%s</ol>' % "".join("<li>%s</li>" % i for i in items)

# Card used on the homepage, All Services and "related" rows
CARDS = {
  "brazilian-waxing": dict(name="Brazilian Waxing", kicker="Waxing", art=("brazilian", "lotus"),
      text="A thorough, private Brazilian wax with guided aftercare. First-timers are always welcome.", price="new-brazilian"),
  "mens-waxing": dict(name="Men's Waxing", kicker="Waxing", art=("mens", "crest"),
      text="Brazilian waxing for male anatomy, done with the same discretion, skill and care.", price="new-brazilian:Male"),
  "vajacial": dict(name="Vajacial", kicker="Intimate skincare", art=("vajacial", "sprig"),
      text="A facial for the bikini area that focuses on the skin itself: clarity, comfort and care.", price="vajacial"),
  "dermaplaning": dict(name="Dermaplane Pro Facial", kicker="Facials", art=("dermaplane", "blade"),
      text="Gentle surface exfoliation that lifts away dull skin and peach fuzz for a smooth, fresh finish.", price="dermaplane-pro"),
  "happy-hydration-peel": dict(name="Happy Hydration Peel", kicker="Facial add-on", art=("peel", "drop"),
      text="A professional peel you can add to your facial. Cleanse, exfoliate, hydrate.", price="happy-hydration-peel"),
  "hyperpigmentation-lightening": dict(name="Hyperpigmentation Lightening", kicker="Skin tone", art=("hyper", "rings"),
      text="Treatments for areas of uneven-looking tone, from the face to the bikini area, planned around your skin.", price="hyperpigmentation"),
  "skincare-consultation": dict(name="Skincare Consultation", kicker="Start here", art=("consult", "duo"),
      text="Fifteen minutes with Diane to talk through your skin goals and find the right treatment plan.", price="skincare-consult", img="/assets/owner-diane.webp"),
}

def price_label(key):
    sid, _, opt = key.partition(":")
    s = svc(sid)
    if opt:
        o = next((o for o in s.get("options", []) if o["name"].lower().startswith(opt.lower())), None)
        if o: return o["price"]
    return s["priceLabel"]

def from_label(lab):
    return "From " + lab[:-1] if lab.endswith("+") else lab

def card(slug, level="h3", reveal=""):
    c = CARDS[slug]
    sid, _, opt = c["price"].partition(":")
    lab_disp = from_label(price_label(c["price"]))
    media = ('<div class="svc-img"><img loading="lazy" src="%s" width="740" height="924" alt="Diane Rios in her studio, ready for a skincare consultation"></div>' % c["img"]) if c.get("img") \
        else tone(c["art"][0], c["art"][1], note="Professional photo for %s" % c["name"])
    return ('<a class="svc-card %s" href="/services/%s">%s<div class="svc-body"><span class="svc-kicker">%s</span><%s>%s</%s><p>%s</p>'
            '<div class="svc-foot"><span class="svc-price" data-price-label="%s" data-price-opt="%s" data-price-from="1">%s</span><span class="svc-more">Learn more <span aria-hidden="true">→</span></span></div></div></a>'
            % (reveal, slug, media, esc(c["kicker"]), level, esc(c["name"]), level, esc(c["text"]), sid, esc(opt), esc(lab_disp)))

def book_band(title="Ready when you are.", text="Choose your treatment and a time that suits you. Diane personally confirms every appointment.", service=None):
    href = "/book" + ("?service=" + service if service else "")
    return f'''<section class="section bg-cherry book-band">
  <div class="wrap-narrow reveal">
    <p class="eyebrow center" style="color:var(--gold-soft)">Book with Diane</p>
    <h2>{title}</h2>
    <p style="max-width:34em;margin:0 auto">{text}</p>
    <div class="cta-row center"><a class="btn btn-light" href="{href}">Book Your Appointment</a><a class="btn btn-outline-light" href="/contact#ask">Ask Diane a Question</a></div>
  </div>
</section>'''

# ======================================================================
# Service pages
# ======================================================================
PREP_WAX = [
  "<strong>Let it grow.</strong> Hair waxes best at about a quarter inch, roughly the length of a grain of rice. For most people that's two to three weeks after shaving. If it's longer, Diane can trim it at the start of your visit.",
  "<strong>Exfoliate gently</strong> a day or two before, not on the day of your appointment.",
  "<strong>Arrive fresh and comfortable.</strong> Shower beforehand and wear soft, breathable underwear and loose clothing for the ride home.",
  "<strong>Skip sun and tanning</strong> on the area for a couple of days before your wax.",
  "<strong>Tell Diane about your skin.</strong> Let her know before your wax if you use retinoids or acne medication, have had recent sun exposure, or have any skin sensitivities.",
]
WAX_AFTERCARE = [
  ("First 24–48 hours", "<p><strong>Keep it cool and clean.</strong> Skip hot tubs, saunas, steam rooms, heavy workouts and swimming while your follicles settle.</p><p><strong>Let your skin breathe.</strong> Choose loose clothing and breathable underwear, and avoid fragranced products on the area.</p>"),
  ("The next few days", "<p><strong>Protect from sun and friction.</strong> Avoid tanning and tight, rubbing fabrics on freshly waxed skin.</p><p><strong>Hands off.</strong> Don't pick or tweeze stray hairs or bumps. Mention them at your next visit.</p>"),
  ("Between appointments", "<p><strong>Exfoliate gently</strong> two to three times a week, starting a few days after your wax, to help prevent ingrown hairs.</p><p><strong>Put the razor down.</strong> Shaving between waxes resets your growth cycle. Diane will share the aftercare products she recommends.</p>"),
]

def care_grid(cards):
    return '<div class="care-grid">%s</div>' % "".join('<div class="care-card"><h4>%s</h4>%s</div>' % (esc(h), b) for h, b in cards)

SERVICES = [
# ---------------------------------------------------------------- Brazilian
dict(slug="brazilian-waxing", name="Brazilian Waxing", book="new-brazilian",
  title="Brazilian Waxing in Reno, NV | CherryBottoms Aesthetics",
  desc="Private Brazilian waxing in Reno with Diane Rios. First-time friendly, with female and male anatomy options and guided aftercare. Book at CherryBottoms Aesthetics.",
  eyebrow="Waxing · Reno, Nevada", h1="Brazilian <em>Waxing</em>",
  intro="A thorough, unhurried Brazilian wax in a private studio. Diane walks you through every step and sends you home knowing exactly how to care for your skin.",
  tone=("brazilian", "lotus"), photo="Diane preparing the waxing room: warmers, linens and clean tools",
  facts=[("Price", "new-brazilian"), ("Time", "dur:new-brazilian"), ("Options", "@Female & male anatomy")],
  aside=dict(id="new-brazilian", note="New-client pricing. Packages for regulars on the Packages page."),
  sections=[
    ("what", "What is a Brazilian wax?", """
<p>A Brazilian wax removes hair from the whole bikini area: the front, along the bikini line, between the legs and between the buttocks. Some clients like to keep a small strip or shape at the front, and others prefer to go fully bare. Just tell Diane what you'd like when your appointment begins.</p>
<p>Because waxing lifts each hair from the root instead of cutting it at the surface, your skin stays smooth far longer than it does after shaving, typically around three to six weeks depending on your natural growth cycle.</p>"""),
    ("who", "Who is it for?", """
<p>A Brazilian is a great fit if you're tired of daily shaving, razor bumps or stubble, if you want to feel ready for a trip or special occasion, or if you simply like the clean, low-maintenance feeling of being wax-smooth. First-timers are especially welcome. Diane takes extra time to explain everything at your first visit.</p>
<div class="callout"><p><strong>Check with Diane first</strong> if you use retinoids or acne medication, have had recent sun exposure, have irritated or broken skin in the area, or have any skin sensitivities. If you're pregnant or have a medical condition that affects your skin, please ask before booking.</p></div>"""),
    ("benefits", "Potential benefits", ul([
      "<strong>Longer-lasting smoothness.</strong> Fewer touch-ups between appointments.",
      "<strong>Softer-feeling regrowth.</strong> No blunt razor stubble. With regular sessions, many clients notice regrowth gets finer or sparser over time.",
      "<strong>No razor nicks or razor burn.</strong> Some temporary redness or sensitivity after waxing is normal and usually settles quickly.",
      "<strong>A routine that's easy to keep.</strong> Most clients settle into a visit every four to six weeks."])),
    ("included", "What's included", ul([
      "A private, one-on-one appointment with Diane from start to finish",
      "Full Brazilian hair removal for female or male anatomy",
      "A quick chat beforehand about your preferences and your skin",
      "Guided aftercare instructions, aftercare product knowledge and tips"])),
    ("pricing", "Pricing &amp; appointment time", "%PRICES%" + """
<p class="price-note">Prices are a reference. Your final price, any deposit and availability are confirmed when you book. Regulars can prepay three Brazilians and save with the <a href="/packages">3 Brazilian Waxes Package</a>, or book <a href="/packages">Bring Your Bestie</a> with a friend.</p>"""),
    ("first-time", "Your first Brazilian", """
<p>Feeling a little nervous is completely normal, and it's the reason CherryBottoms exists. Diane built her studio to replace intimidation with genuine care and clear education. She'll explain what she's doing as she goes, check in on how you're feeling and work at a pace that keeps you comfortable.</p>
<p>The first wax usually takes the longest and can feel the most intense, because every hair is being removed for the first time. Staying on a regular schedule after that typically makes each visit quicker and more comfortable.</p>"""),
    ("prepare", "How to prepare", ul(PREP_WAX)),
    ("during", "What to expect during your appointment", ol([
      "<strong>Welcome &amp; check-in.</strong> Diane greets you in her private studio inside Avionce Medical Spa and asks about your skin, preferences and anything she should know.",
      "<strong>Privacy to get ready.</strong> You'll have a moment alone to undress from the waist down and get settled on the treatment bed.",
      "<strong>Cleanse &amp; prep.</strong> The area is cleansed and prepped so the wax can grip the hair, not your skin.",
      "<strong>Waxing in small sections.</strong> Diane works methodically, one small area at a time, guiding you on how to position for each section.",
      "<strong>Finishing touches.</strong> Stray hairs are tidied and the skin is calmed before you get dressed.",
      "<strong>Aftercare.</strong> Diane goes over how to care for your skin and when to rebook."])),
    ("privacy", "Privacy &amp; comfort", """
<p>Every appointment is one-on-one, in a private room, with no one else coming in and out. CherryBottoms is a judgment-free space for every body. Whatever your anatomy, size, hair type or experience, you'll be treated with discretion and respect. If you'd prefer a quiet appointment, just say so. Diane is happy to talk you through it or let you relax.</p>"""),
    ("aftercare", "Aftercare", care_grid(WAX_AFTERCARE)),
    ("maintenance", "Recommended maintenance", """
<p>Most clients rebook every <strong>four to six weeks</strong>. Staying on schedule catches hair in the right growth stage, which usually means a quicker, more comfortable wax. Try not to shave in between, because it resets the cycle and makes the next wax less effective.</p>"""),
  ],
  faqs=[
    ("Does a Brazilian wax hurt?", "<p>There's some discomfort, especially the first time, but it's quick and it tends to ease with regular visits as hair grows back finer. Diane works efficiently and checks in with you throughout.</p>"),
    ("Is my first Brazilian going to be awkward?", "<p>Not here. CherryBottoms is a private, judgment-free studio. Diane walks you through what to expect and gives you guided aftercare and product tips after every wax.</p>"),
    ("How long will my wax last?", "<p>Typically around three to six weeks, depending on your hair growth cycle. Rebooking every four to six weeks keeps you on track.</p>"),
    ("Can I get waxed during my period?", "<p>Please contact Diane before your appointment if your period may overlap, and she'll let you know how she'd like to proceed. Skin can also feel more sensitive around that time.</p>"),
    ("Should I shave between appointments?", "<p>It's best not to. Shaving cuts hair at different lengths and resets your growth cycle, which makes the next wax less effective.</p>"),
    ("Do you wax men?", "<p>Yes. Brazilian waxing is available for male anatomy. See <a href=\"/services/mens-waxing\">Men's Waxing</a>.</p>"),
  ],
  related=["vajacial", "mens-waxing", "hyperpigmentation-lightening"],
  flags=["Brazilian: confirm the options offered (fully bare vs. strip/shape), the regular (returning-client) Brazilian price and duration, and the period policy.",
         "Brazilian: preparation, appointment steps and aftercare are standard industry guidance written for review. Diane to approve or edit."],
),
# ---------------------------------------------------------------- Men's
dict(slug="mens-waxing", name="Men's Waxing", book="new-brazilian",
  title="Men's Waxing in Reno, NV | Male Brazilian Wax | CherryBottoms Aesthetics",
  desc="Professional, discreet men's Brazilian waxing in Reno with Diane Rios. Private one-on-one appointments, clear pricing and guided aftercare at CherryBottoms Aesthetics.",
  eyebrow="Men's waxing · Reno, Nevada", h1="Men's <em>Waxing</em>",
  intro="Professional, discreet Brazilian waxing for male anatomy. Same private room, same thorough technique, same respect for every client who walks in.",
  tone=("mens", "crest"), photo="The treatment room set up for a men's appointment: neutral linens, clean tools",
  facts=[("New client", "new-brazilian:Male"), ("Time", "dur:new-brazilian"), ("Setting", "@Private, one-on-one")],
  aside=dict(id="new-brazilian", opt="Male", note="Male anatomy, new-client pricing."),
  sections=[
    ("what", "What is a male Brazilian wax?", """
<p>A male Brazilian (sometimes called a "manzilian") removes hair from the full groin area, including the front, between the legs and between the buttocks. Tell Diane at the start whether you'd like everything removed or prefer to keep some hair at the front.</p>
<p>It's a professional grooming service like any other. Waxing removes hair from the root, so results last far longer than shaving or trimming, usually around three to six weeks.</p>"""),
    ("who", "Who is it for?", """
<p>Men who want a cleaner, low-maintenance routine; athletes and swimmers; anyone dealing with razor bumps or irritation from shaving; and partners booking together. Many of Diane's male clients are first-timers, so don't worry about not knowing what to expect.</p>
<div class="callout"><p>Diane's men's menu currently covers <strong>Brazilian waxing</strong>. If you're interested in another area, <a href="/contact#ask">ask Diane</a> before booking.</p></div>"""),
    ("benefits", "Potential benefits", ul([
      "<strong>Lasting results.</strong> Smooth for weeks rather than days.",
      "<strong>Less irritation than shaving.</strong> No razor burn, nicks or stubble.",
      "<strong>Finer regrowth over time</strong> with regular appointments, for many clients.",
      "<strong>Total discretion.</strong> A private studio and a professional who has done this many times."])),
    ("included", "What's included", ul([
      "A private one-on-one appointment with Diane",
      "Full Brazilian hair removal for male anatomy",
      "Guided aftercare instructions, aftercare product knowledge and tips"])),
    ("pricing", "Pricing &amp; appointment time", "%PRICES%" + "<p class=\"price-note\">Prices are a reference. Your final price and availability are confirmed when you book.</p>"),
    ("prepare", "How to prepare", ul(PREP_WAX)),
    ("during", "What to expect", ol([
      "<strong>Check-in.</strong> A quick, matter-of-fact conversation about what you'd like and anything Diane should know about your skin.",
      "<strong>Privacy.</strong> You'll have a moment alone to undress from the waist down and get comfortable.",
      "<strong>Waxing.</strong> Diane works in small sections, explaining how to position as she goes. It's efficient and professional throughout.",
      "<strong>Aftercare.</strong> You'll leave with clear instructions for the next few days."])),
    ("aftercare", "Aftercare", care_grid(WAX_AFTERCARE)),
    ("maintenance", "Recommended maintenance", "<p>Most clients rebook every <strong>four to six weeks</strong> to keep hair in the right growth stage for a quicker, more comfortable wax.</p>"),
  ],
  faqs=[
    ("Is it awkward for men to get a Brazilian?", "<p>It doesn't need to be. Diane treats it as the professional service it is, in a private room, one-on-one. Plenty of her clients are men.</p>"),
    ("Does it hurt?", "<p>The first wax is usually the most uncomfortable. It's quick, and it generally gets easier with regular visits.</p>"),
    ("How should I prepare?", "<p>Let hair grow to about a quarter inch (two to three weeks after shaving), shower beforehand and wear loose, comfortable clothing.</p>"),
    ("Can I book with my partner?", "<p>Yes. Book two appointments back to back, or <a href=\"/contact#ask\">ask Diane</a> about the best way to schedule.</p>"),
  ],
  related=["brazilian-waxing", "skincare-consultation", "hyperpigmentation-lightening"],
  flags=["Men's waxing: only the male Brazilian (new-client $70) is on the menu. Confirm whether there's a regular-client price and whether any other men's areas are offered.",
         "Men's waxing: preparation and aftercare copy needs Diane's approval."],
),
# ---------------------------------------------------------------- Vajacial
dict(slug="vajacial", name="Vajacial", book="vajacial",
  title="Vajacial in Reno, NV | Bikini Area Facial | CherryBottoms Aesthetics",
  desc="Vajacials in Reno: a facial for the bikini area that helps with ingrown hairs, bumps and uneven-looking skin. Private appointments with Diane Rios at CherryBottoms Aesthetics.",
  eyebrow="Intimate skincare · Reno, Nevada", h1="The <em>Vajacial</em>",
  intro="Waxing takes care of the hair. A vajacial takes care of the skin: a calming, clarifying facial designed for the bikini area.",
  tone=("vajacial", "sprig"), photo="Close-up of vajacial products and a folded towel on the treatment bed",
  facts=[("Price", "vajacial"), ("Area", "@Bikini line & intimate area"), ("Pairs with", "@Brazilian waxing")],
  aside=dict(id="vajacial", note="See the booking menu for current pricing."),
  sections=[
    ("what", "What is a vajacial?", """
<p>A vajacial is a facial for the bikini area. It focuses on the external skin around the bikini line and intimate area, the skin that can become congested, bumpy or irritated from waxing, shaving, friction or tight clothing.</p>
<p>A typical vajacial combines gentle cleansing and exfoliation, care for ingrown hairs and clogged follicles, and a soothing mask to calm and hydrate. Diane tailors each step to what your skin needs that day.</p>"""),
    ("difference", "How is it different from waxing?", """
<div class="two-col-list">
  <div><h3>Brazilian wax</h3><p>Removes hair from the root so the area stays smooth for weeks.</p></div>
  <div><h3>Vajacial</h3><p>Treats the skin itself: bumps, ingrown hairs, dryness and uneven-looking texture.</p></div>
</div>
<p>They work well together. Many clients book a vajacial between waxes, or ask Diane how to time the two so the skin isn't over-treated.</p>"""),
    ("who", "Who is it for?", """
<p>Anyone who waxes or shaves and notices ingrown hairs, razor bumps, congestion or dullness in the bikini area, or who simply wants to give that skin the same attention as their face.</p>
<div class="callout"><p>A vajacial is a cosmetic skin treatment for the external area only. If you have an active infection, open wounds, a rash you haven't had checked or any medical concern, please see your healthcare provider first and let Diane know.</p></div>"""),
    ("benefits", "Potential benefits", ul([
      "<strong>Fewer ingrown hairs and bumps</strong> with regular care, for many clients",
      "<strong>Smoother-feeling skin</strong> through gentle exfoliation",
      "<strong>Calm, hydrated skin</strong> after waxing or shaving irritation",
      "<strong>Personal guidance</strong> on caring for the area at home"])),
    ("included", "What's included", ul([
      "A private, one-on-one appointment with Diane",
      "Skin check and a conversation about your concerns",
      "Cleanse, exfoliation and targeted care chosen for your skin",
      "Soothing mask and aftercare guidance"])),
    ("pricing", "Pricing &amp; appointment time", "%PRICES%" + "<p class=\"price-note\">Current vajacial pricing and appointment length are shown on Diane's booking menu. You'll see the exact price before confirming.</p>"),
    ("prepare", "How to prepare", ul([
      "<strong>Arrive clean and comfortable</strong> in loose clothing.",
      "<strong>Skip shaving</strong> the area for a couple of days beforehand so the skin isn't freshly irritated.",
      "<strong>Tell Diane about</strong> any products you use on the area, recent waxing, and any sensitivities."])),
    ("during", "What to expect", ol([
      "<strong>A short conversation</strong> about what you're noticing: bumps, ingrowns, texture or dryness.",
      "<strong>Privacy</strong> to undress from the waist down and get comfortable.",
      "<strong>The treatment</strong>, with Diane explaining each step as she goes.",
      "<strong>Home-care tips</strong> so results carry on between visits."])),
    ("aftercare", "Aftercare", care_grid([
      ("First 24 hours", "<p>Keep the area clean and avoid heat, heavy sweating and tight clothing.</p>"),
      ("At home", "<p>Follow the gentle exfoliation and moisturizing routine Diane suggests. Don't pick at bumps or ingrown hairs.</p>")])),
    ("maintenance", "Recommended maintenance", "<p>Diane will recommend how often to return based on your skin. Many clients pair a vajacial with their regular waxing schedule.</p>"),
  ],
  faqs=[
    ("Do I need to be waxed to get a vajacial?", "<p>No. It's helpful whether you wax, shave or do neither, though it's especially popular with waxing clients.</p>"),
    ("Can I have a vajacial on the same day as a wax?", "<p>Ask Diane. She'll advise on timing so your skin isn't over-treated.</p>"),
    ("Is it internal?", "<p>No. A vajacial treats only the external skin of the bikini and intimate area.</p>"),
  ],
  related=["brazilian-waxing", "hyperpigmentation-lightening", "skincare-consultation"],
  flags=["Vajacial: price, duration and description were never supplied. The page shows 'See booking menu'. Add the real price/duration in services.js and approve the treatment steps described."],
),
# ---------------------------------------------------------------- Dermaplaning
dict(slug="dermaplaning", name="Dermaplane Pro Facial", book="dermaplane-pro",
  title="Dermaplaning in Reno, NV | Dermaplane Pro Facial | CherryBottoms Aesthetics",
  desc="Dermaplane Pro Facial in Reno: gentle surface exfoliation and peach-fuzz removal for smoother-looking skin. 45 minutes with Diane Rios at CherryBottoms Aesthetics.",
  eyebrow="Facials · Reno, Nevada", h1="Dermaplane <em>Pro Facial</em>",
  intro="A professional exfoliating facial that removes peach fuzz and dead surface skin, leaving your complexion smoother-looking and ready to glow. Cleanse. Exfoliate. Hydrate.",
  tone=("dermaplane", "blade"), photo="Diane performing a dermaplane facial (client consent required)",
  facts=[("Price", "dermaplane-pro"), ("Time", "dur:dermaplane-pro"), ("New clients", "dep:dermaplane-pro")],
  aside=dict(id="dermaplane-pro", note="Add the Happy Hydration Peel to your facial."),
  sections=[
    ("what", "What is dermaplaning?", """
<p>Dermaplaning is a manual exfoliation technique. Using a sterile professional blade held at a careful angle, Diane gently sweeps away the outermost layer of dead skin cells along with fine, soft facial hair, often called peach fuzz or vellus hair.</p>
<p>The Dermaplane Pro Facial pairs that exfoliation with cleansing and hydration, so your skin feels refreshed and looks smoother and brighter right away.</p>"""),
    ("who", "Who is it for?", """
<p>Anyone who wants smoother-looking skin, a brighter-looking complexion or a softer base for makeup, and anyone bothered by peach fuzz.</p>
<div class="callout"><p><strong>Let Diane know before booking</strong> if you have active breakouts or inflamed acne, a sunburn, very sensitive skin, or use retinoids or other prescription skincare. She may suggest waiting or adjusting your treatment.</p></div>"""),
    ("benefits", "Potential benefits", ul([
      "<strong>Smoother-looking texture</strong> by lifting away dull surface skin",
      "<strong>Removes peach fuzz</strong> for a softer, more even-looking finish",
      "<strong>Makeup goes on more smoothly</strong> for many clients",
      "<strong>A fresh canvas</strong> for your skincare routine"])),
    ("included", "What's included", ul([
      "Cleanse to prep the skin",
      "Professional dermaplane exfoliation and peach-fuzz removal",
      "Hydration to finish",
      "Aftercare guidance from Diane's post-treatment checklist"])),
    ("pricing", "Pricing, time &amp; add-ons", "%PRICES%" + """
<p class="price-note">New clients pay a $20 deposit when booking. You'll see the exact deposit and cancellation terms at checkout. Want more? Add the <a href="/services/happy-hydration-peel">Happy Hydration Peel</a>.</p>"""),
    ("prepare", "How to prepare", ul([
      "<strong>Come with clean skin</strong> if you can, without heavy makeup.",
      "<strong>Pause strong actives</strong> such as retinol and exfoliating acids for a few days beforehand, unless Diane tells you otherwise.",
      "<strong>Avoid sunburn</strong> and tanning before your appointment.",
      "<strong>Timing with waxing:</strong> facial waxing can be done right before dermaplaning, working up to the border so your skin isn't over-stressed."])),
    ("during", "What to expect", ol([
      "<strong>Consult.</strong> Diane asks about your skin, routine and goals.",
      "<strong>Cleanse.</strong> Your skin is cleansed and prepped.",
      "<strong>Exfoliate.</strong> Diane gently dermaplanes the face in light, careful strokes. Most clients find it relaxing. It feels like a soft scraping sensation.",
      "<strong>Hydrate.</strong> Your skin is finished with hydration, plus the peel if you've added it.",
      "<strong>Aftercare.</strong> You'll leave with your post-treatment checklist."])),
    ("aftercare", "Aftercare: protect your glow", care_grid([
      ("First 24–48 hours", "<p><strong>Skip the heat.</strong> Avoid heavy workouts, saunas, steam rooms and hot showers while your skin barrier is sensitive.</p><p><strong>SPF is non-negotiable.</strong> Avoid direct sun. If you're outdoors, reapply SPF every 2 hours, wear a hat and seek shade.</p>"),
      ("Keep your skin happy", "<p><strong>Pause actives.</strong> Skip retinol, exfoliating acids and scrubs for 3–5 days.</p><p><strong>Hydrate &amp; soothe.</strong> Stick to a gentle cleanser, hydrating serum and barrier-repairing moisturizer.</p>"),
      ("Timing your treatments", "<p><strong>Wait to wax.</strong> Hold off on facial waxing for at least 7 days after treatment.</p><p><strong>Stay consistent.</strong> Many clients book about every 4 weeks to keep peach fuzz away.</p>")])),
    ("maintenance", "Recommended maintenance", "<p>Many clients book about every <strong>four weeks</strong>, which lines up with the skin's natural renewal cycle and keeps peach fuzz away.</p>"),
  ],
  faqs=[
    ("Will my facial hair grow back thicker or darker?", "<p>No. Dermaplaning removes fine vellus hair at the surface and doesn't change the hair follicle, so it grows back the same soft texture.</p>"),
    ("How often should I get dermaplaned?", "<p>Many clients book about every four weeks.</p>"),
    ("Can I wax my face around the same time?", "<p>Waxing can be done right before dermaplaning, working up to the border. After dermaplaning, hold off on facial waxing for at least 7 days.</p>"),
    ("Is a deposit required?", "<p>New clients pay a $20 deposit when booking. You'll see the exact amount and cancellation terms at checkout.</p>"),
  ],
  related=["happy-hydration-peel", "skincare-consultation", "hyperpigmentation-lightening"],
  flags=["Dermaplane: the $79 price came from a graphic that said 'now until November 30'. Confirm the current price.",
         "Dermaplane: 'who should wait' list and pre-treatment prep are standard guidance written for review. The aftercare is from Diane's own checklist."],
),
# ---------------------------------------------------------------- Peel
dict(slug="happy-hydration-peel", name="Happy Hydration Peel", book="dermaplane-pro",
  title="Happy Hydration Peel Add-On in Reno, NV | CherryBottoms Aesthetics",
  desc="Add the Happy Hydration Peel to your Dermaplane Pro Facial in Reno: a professional peel with lactic, salicylic and mandelic acids, a brightening complex, retinol, aloe and green tea.",
  eyebrow="Facial add-on · Reno, Nevada", h1="Happy Hydration <em>Peel</em>",
  intro="A professional-use peel you can add to your facial for an extra layer of resurfacing, brightening and hydration. Cleanse. Exfoliate. Hydrate.",
  tone=("peel", "drop"), photo="Styled product photo of the Happy Peel jars on a stone tray",
  facts=[("Add-on price", "happy-hydration-peel"), ("Type", "@Add-on to your facial"), ("Pairs with", "@Dermaplane Pro Facial")],
  aside=dict(id="happy-hydration-peel", note="Add-on: choose it with your Dermaplane Pro Facial when you book.", book="dermaplane-pro", booklabel="Book a Facial + Peel"),
  sections=[
    ("what", "What is the Happy Hydration Peel?", """
<p>The Happy Hydration Peel is a professional peel by Dermaplane Pro that Diane applies as an <strong>add-on</strong> to your facial. It's not booked on its own. It layers gentle chemical exfoliation and brightening ingredients onto freshly exfoliated skin, then finishes with calming botanicals.</p>"""),
    ("ingredients", "What's in it", ul([
      "<strong>Exfoliating acid blend.</strong> Lactic acid 5%, salicylic acid 2% and mandelic acid gently resurface, help clear pores and support hydration.",
      "<strong>Brightening complex.</strong> Vitamin C, kojic acid and azelaic acid target uneven-looking tone, dark spots and dullness.",
      "<strong>Retinol.</strong> Supports cell turnover for smoother-looking skin.",
      "<strong>Aloe leaf &amp; green tea.</strong> Calm, soothe and help protect the skin."])),
    ("who", "Who is it for?", """
<p>Clients booking a Dermaplane Pro Facial who want extra brightening and resurfacing, especially for dullness or uneven-looking tone.</p>
<div class="callout"><p><strong>Peels aren't right for every skin.</strong> Tell Diane about sensitivities, medications, pregnancy or recent treatments so she can decide whether this add-on suits you.</p></div>"""),
    ("benefits", "Potential benefits", ul([
      "<strong>Brighter-looking skin</strong> and a more even-looking tone over time",
      "<strong>Smoother texture</strong> from gentle chemical exfoliation",
      "<strong>Clearer-looking pores</strong>",
      "<strong>Hydrated, calm skin</strong> thanks to aloe and green tea"])),
    ("pricing", "Pricing", "%PRICES%" + "<p class=\"price-note\">The peel is an add-on and is added to your facial appointment in the booking portal.</p>"),
    ("prepare", "How to prepare", ul([
      "<strong>Pause retinol and exfoliating acids</strong> for a few days before your facial, unless Diane advises otherwise.",
      "<strong>Avoid sunburn</strong> and tanning beforehand.",
      "<strong>Share your skincare routine</strong> and any medications that affect your skin."])),
    ("during", "What to expect", "<p>After your dermaplane exfoliation, Diane applies the peel evenly across the skin. A mild tingle is common. She then finishes with hydration and goes over your aftercare.</p>"),
    ("aftercare", "Aftercare", care_grid([
      ("First 24–48 hours", "<p>Avoid heat, heavy workouts and saunas. Use SPF and stay out of direct sun.</p>"),
      ("Next 3–5 days", "<p>Skip retinol, acids and scrubs. Keep to a gentle cleanser, hydrating serum and moisturizer.</p>")])),
  ],
  faqs=[
    ("Can I book the peel on its own?", "<p>No, it's an add-on. Choose it alongside your Dermaplane Pro Facial in the booking portal.</p>"),
    ("Will I peel or flake afterwards?", "<p>Some light flaking can happen. Keep your skin moisturized and don't pick. If you're unsure about anything, contact Diane.</p>"),
    ("Is it safe during pregnancy?", "<p>Please tell Diane if you're pregnant or nursing before adding a peel. She'll advise whether it's suitable.</p>"),
  ],
  related=["dermaplaning", "hyperpigmentation-lightening", "skincare-consultation"],
  flags=["Happy Hydration Peel: $40 is the regular price (the $20 promo ended Nov 30). Confirm, and confirm how long the add-on adds to the appointment.",
         "Peel: 'what to expect' and flaking/pregnancy answers need Diane's approval."],
),
# ---------------------------------------------------------------- Hyperpigmentation
dict(slug="hyperpigmentation-lightening", name="Hyperpigmentation Lightening", book="hyperpigmentation",
  title="Hyperpigmentation Treatment in Reno, NV | Skin Lightening | CherryBottoms Aesthetics",
  desc="Hyperpigmentation lightening in Reno for the face, underarms, bikini area, inner thighs and more. Single sessions or 3-session packages, plus 15% off 4+ areas. Estimate your plan online.",
  eyebrow="Skin tone · Reno, Nevada", h1="Hyperpigmentation <em>Lightening</em>",
  intro="Treatments for areas of darker or uneven-looking skin, from the face and underarms to the bikini area, planned around your skin and your goals.",
  tone=("hyper", "rings"), photo="Diane consulting with a client about skin tone, in soft natural light",
  facts=[("Price", "hyperpigmentation"), ("Packages", "@3 sessions, save about 10%"), ("4+ areas", "@15% off")],
  aside=dict(id="hyperpigmentation", note="Not sure where to start? Book a $20 Skincare Consultation."),
  sections=[
    ("what", "What is hyperpigmentation?", """
<p>Hyperpigmentation is skin that looks darker than the surrounding area. It happens when skin produces extra melanin, often after sun exposure, friction, irritation, ingrown hairs, shaving, hormonal changes or past breakouts. It's very common in areas like the underarms, inner thighs, bikini line, knees and elbows, and it's especially common in deeper skin tones.</p>
<p>It's not harmful, but many people would like a more even-looking tone. Lightening treatments aim to gradually soften the appearance of those darker areas over a series of sessions.</p>"""),
    ("areas", "Areas Diane treats", """
<div class="two-col-list">%AREAS%</div>"""),
    ("consult", "Start with a consultation", """
<p>Every skin and every area is different. A <a href="/services/skincare-consultation">$20 Skincare Consultation</a> lets Diane look at the area, ask about what may be causing the discoloration and recommend a realistic plan, including how many sessions she suggests and how to care for your skin at home. Quotes from your consultation are good for 30 days.</p>"""),
    ("who", "Who is it for?", """
<p>Anyone bothered by darker-looking skin on the face, neck, underarms, elbows, knees, hands, scars, bikini area, inner thighs, perianal area or lower buttocks.</p>
<div class="callout"><p>Tell Diane about pregnancy, medications, skin conditions, recent sun exposure or other treatments. If a dark area is new, changing, raised or itchy, please have it checked by a medical provider first.</p></div>"""),
    ("expectations", "Realistic expectations", ul([
      "<strong>Results vary</strong> from person to person and depend on your skin, the cause of the discoloration and how consistently you follow aftercare.",
      "<strong>It's gradual.</strong> Most people need a series of sessions, which is why 3-session packages are offered.",
      "<strong>Nothing is guaranteed.</strong> Diane will be honest about what's realistic for your skin.",
      "<strong>Prevention matters.</strong> Sun protection and reducing friction help protect your progress."])),
    ("pricing", "Pricing", "%AREATABLE%" + """
<p class="price-note">Three sessions on the same area save about 10%. Choose 4 or more areas and get 15% off the total. Diane confirms your final price, any package discount and suitability at booking or during your consultation.</p>"""),
    ("estimator", "Build your brightening plan", """
<p>Tap the areas you'd like to treat for an instant estimate.</p>
<div class="plan" id="plan">
  <div class="plan-picker">
    <div class="plan-mode" role="group" aria-label="Session option">
      <button type="button" class="mode" data-mode="single" aria-pressed="true">Single session</button>
      <button type="button" class="mode" data-mode="three" aria-pressed="false">3-session package <span class="mode-tag">save 10%</span></button>
    </div>
    <div id="plan-groups"></div>
  </div>
  <aside class="plan-summary" aria-labelledby="plan-title">
    <p class="eyebrow">Your plan</p>
    <h3 id="plan-title">Estimate</h3>
    <div id="plan-list" class="plan-list" aria-live="polite"></div>
    <div id="plan-progress" class="plan-progress"></div>
    <div class="plan-total"><span>Estimated total</span><strong id="plan-total">$0</strong></div>
    <a class="btn plan-book" id="plan-book" href="/book?service=hyperpigmentation">Book these areas</a>
    <p class="small plan-fine">This is an estimate, not a quote. Diane confirms your final price, any package discount and suitability at booking or during your consultation.</p>
  </aside>
</div>"""),
    ("aftercare", "Aftercare", care_grid([
      ("Protect from sun", "<p>Use broad-spectrum SPF daily on exposed areas and cover treated skin outdoors.</p>"),
      ("Reduce friction", "<p>Choose breathable, looser clothing over treated areas and avoid harsh scrubs.</p>"),
      ("Follow your plan", "<p>Use the home-care routine Diane recommends and keep your sessions on schedule.</p>")])),
  ],
  faqs=[
    ("Will hyperpigmentation lightening work for me?", "<p>Results depend on your skin, the cause of the discoloration and how consistently you follow aftercare, and nothing is guaranteed. Book a Skincare Consultation so Diane can assess your skin and recommend a plan.</p>"),
    ("How many sessions will I need?", "<p>It varies. Most people need a series, which is why sessions are offered singly or as a 3-session package for the same area.</p>"),
    ("How does the multi-area discount work?", "<p>Choose 4 or more areas and get 15% off the total. The estimator above shows it automatically.</p>"),
    ("Can I combine this with waxing?", "<p>Ask Diane. She'll advise how to time lightening and waxing so your skin isn't over-treated.</p>"),
  ],
  related=["skincare-consultation", "vajacial", "dermaplaning"],
  flags=["Hyperpigmentation: confirm the treatment method/products used, session length, recommended spacing between sessions, and the home-care/aftercare routine.",
         "Hyperpigmentation: confirm whether the 15% (4+ areas) discount also applies on top of 3-session package prices. The estimator currently applies it to either."],
),
# ---------------------------------------------------------------- Consultation
dict(slug="skincare-consultation", name="Skincare Consultation", book="skincare-consult",
  title="Skincare Consultation in Reno, NV | CherryBottoms Aesthetics",
  desc="A 15-minute, $20 skincare consultation with Diane Rios in Reno. Talk through your skin goals, get treatment recommendations and a quote that's good for 30 days.",
  eyebrow="Start here · Reno, Nevada", h1="Skincare <em>Consultation</em>",
  intro="Fifteen minutes, one-on-one with Diane, to talk through your skin, your goals and which treatment is right for you.",
  hero_img=("/assets/owner-diane.webp", "Diane Rios standing in her treatment room at CherryBottoms Aesthetics"),
  facts=[("Price", "skincare-consult"), ("Time", "dur:skincare-consult"), ("Quotes valid", "@30 days")],
  aside=dict(id="skincare-consult", note="Quotes are good for 30 days."),
  sections=[
    ("what", "What is a skincare consultation?", """
<p>A short, focused appointment to explore your skin goals with Diane and discover treatment options and care tips suited to your needs. It's the ideal first step if you're not sure which service to book, if you're considering hyperpigmentation lightening, or if you'd simply like a professional opinion on your skin.</p>"""),
    ("discuss", "What you can talk about", ul([
      "Uneven-looking tone or darker areas you'd like to treat",
      "Texture, dullness, peach fuzz or congestion",
      "Ingrown hairs, bumps or irritation from shaving or waxing",
      "Which CherryBottoms treatment fits your goals and budget",
      "Your current routine and what to use at home"], cls="ticks two-col-list")),
    ("bring", "What to bring", ul([
      "<strong>Your questions.</strong> Jot them down so nothing gets missed.",
      "<strong>Your routine.</strong> The names of the products you use, or photos of the labels.",
      "<strong>Anything relevant to your skin</strong>, such as medications or recent treatments. You can share this privately in person."])),
    ("how", "How Diane helps you decide", """
<p>Diane looks at your skin, listens to what you'd like to change and is honest about what's realistic. You'll leave with a recommended plan, a price quote that stays good for 30 days, and practical tips you can start using right away. There's no pressure to book anything on the spot.</p>"""),
    ("pricing", "Pricing &amp; appointment time", "%PRICES%"),
  ],
  faqs=[
    ("Do I need a consultation before booking a treatment?", "<p>Not for most services. It's especially helpful before hyperpigmentation lightening, or whenever you're unsure what to book.</p>"),
    ("How long is my quote valid?", "<p>Quotes from your consultation are good for 30 days.</p>"),
  ],
  related=["hyperpigmentation-lightening", "dermaplaning", "vajacial"],
  flags=["Skincare consultation: confirm whether the $20 fee is credited toward a treatment booked afterwards (not stated on the site)."],
),
]

def svc_page(d):
    path = "/services/" + d["slug"]
    trail = [("Home", "/"), ("Services", "/services"), (d["name"], path)]
    # hero media
    if d.get("hero_img"):
        media = '<img class="reveal-photo-img" src="%s" width="740" height="924" alt="%s" fetchpriority="high" style="object-position:50%% 20%%">' % d["hero_img"]
        media = '<div class="page-hero-media reveal-photo">%s</div>' % media
    else:
        media = '<div class="page-hero-media reveal-photo">%s</div>' % tone(d["tone"][0], d["tone"][1], note=d.get("photo"))
    facts = ""
    for k, v in d["facts"]:
        if v.startswith("@"):
            facts += "<div><dt>%s</dt><dd>%s</dd></div>" % (esc(k), esc(v[1:]))
        elif v.startswith("dur:"):
            facts += '<div><dt>%s</dt><dd data-duration="%s">%s</dd></div>' % (esc(k), v[4:], esc(svc(v[4:]).get("duration") or "Confirmed at booking"))
        elif v.startswith("dep:"):
            facts += '<div><dt>%s</dt><dd data-deposit="%s">%s</dd></div>' % (esc(k), v[4:], esc((svc(v[4:]).get("deposit") or "").replace(" for new clients", "").replace(" deposit", " deposit")))
        else:
            sid, _, opt = v.partition(":")
            facts += '<div><dt>%s</dt><dd data-price-label="%s" data-price-opt="%s">%s</dd></div>' % (esc(k), sid, esc(opt), esc(price_label(v)))
    hero = f'''<section class="page-hero">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow enter">{d["eyebrow"]}</p>
    <h1 class="enter d1">{d["h1"]}</h1>
    <p class="lede enter d2">{d["intro"]}</p>
    <dl class="quick-facts enter d3">{facts}</dl>
    <div class="cta-row enter d4"><a class="btn" href="/book?service={d["book"]}">Book This Service</a><a class="btn btn-ghost" href="/contact?topic={esc(d["name"])}#ask">Contact Diane with Questions</a></div>
  </div>
  {media}
</section>'''
    # price items per page
    items = {
      "brazilian-waxing": [("new-brazilian", None)],
      "mens-waxing": [("new-brazilian", "Male")],
      "vajacial": [("vajacial", None)],
      "dermaplaning": [("dermaplane-pro", None), ("happy-hydration-peel", None)],
      "happy-hydration-peel": [("happy-hydration-peel", None), ("dermaplane-pro", None)],
      "hyperpigmentation-lightening": [("hyperpigmentation", None)],
      "skincare-consultation": [("skincare-consult", None)],
    }[d["slug"]]
    hp = CB["hyperpigmentation"]
    area_rows = "".join('<tr><td>%s</td><td class="p">$%d</td><td class="p">$%d</td></tr>' % (esc(a["area"]), a["single"], a["three"]) for a in hp["areas"])
    area_table = '<table class="price-table" id="area-table"><thead><tr><th scope="col">Treatment area</th><th scope="col" class="p">Single session</th><th scope="col" class="p">Three sessions</th></tr></thead><tbody>%s</tbody></table>' % area_rows
    areas_list = "".join('<div><h3>%s</h3><p>%s</p></div>' % (esc(g), esc(", ".join(a["area"] for a in hp["areas"] if a["group"] == g))) for g in hp["groups"])
    secs = ""
    toc = ""
    for i, (sid, h, body) in enumerate(d["sections"]):
        body = body.replace("%PRICES%", price_table(items)).replace("%AREATABLE%", area_table).replace("%AREAS%", areas_list)
        secs += '<section id="%s" class="reveal" aria-labelledby="h-%s"><span class="sec-num">%02d</span><h2 id="h-%s">%s</h2>%s</section>' % (sid, sid, i + 1, sid, h, body)
        toc += '<li><a href="#%s">%s</a></li>' % (sid, h)
    n = len(d["sections"])
    secs += '<section id="questions" class="reveal" aria-labelledby="h-questions"><span class="sec-num">%02d</span><h2 id="h-questions">Frequently asked questions</h2><div class="faq" style="margin:0">%s</div></section>' % (n + 1, faq_html(d["faqs"]))
    toc += '<li><a href="#questions">Questions</a></li>'
    a = d["aside"]
    s = svc(a["id"])
    plab = price_label(a["id"] + (":" + a["opt"] if a.get("opt") else ""))
    meta = ""
    if s.get("duration"): meta += "<div><dt>Time</dt><dd>%s</dd></div>" % esc(s["duration"])
    if s.get("deposit") and not s.get("purchase"): meta += "<div><dt>Deposit</dt><dd>%s</dd></div>" % esc(s["deposit"].replace(" for new clients", " (new clients)"))
    meta += "<div><dt>Location</dt><dd>Plumas St, Reno</dd></div>"
    conf = '<p class="status-note">Confirm pricing at booking</p>' if s.get("status") == "needs-confirmation" else ""
    book_id = a.get("book", d["book"])
    aside = f'''<aside class="aside-card" aria-label="Book {esc(d["name"])}">
  <p class="eyebrow">Book with Diane</p>
  <h2>{esc(d["name"])}</h2>
  <p class="aside-price" data-price-label="{a["id"]}" data-price-opt="{esc(a.get("opt",""))}">{esc(plab)}</p>{conf}
  <dl>{meta}</dl>
  <a class="btn" href="/book?service={book_id}">{esc(a.get("booklabel","Book This Service"))}</a>
  <a class="btn btn-ghost" href="/contact?topic={esc(d["name"])}#ask">Contact Diane with Questions</a>
  <p class="small muted">{esc(a.get("note",""))}</p>
  <ul class="toc" aria-label="On this page">{toc}</ul>
</aside>'''
    related = "".join(card(r) for r in d["related"])
    body = hero + f'''
<div class="section">
  <div class="wrap detail">
    <div class="detail-main">{secs}</div>
    {aside}
  </div>
</div>
<section class="section bg-cream">
  <div class="wrap">
    <div class="section-head left reveal"><p class="eyebrow">You may also like</p><h2>Related treatments</h2></div>
    <div class="related">{related}</div>
  </div>
</section>
{book_band("Book your " + d["name"].replace("Dermaplane Pro Facial","Dermaplane Facial") + " with Diane.", "Pick a time that suits you, or reach out first if you have questions. Diane is happy to help.", d["book"])}'''
    # Service structured data
    offers = None
    s0 = svc(items[0][0])
    if s0.get("priceFrom"):
        offers = {"@type": "Offer", "priceCurrency": "USD", "price": str(s0["priceFrom"]), "url": SITE + path}
        if items[0][1]:
            o = next((o for o in s0["options"] if o["name"].lower().startswith(items[0][1].lower())), None)
            if o: offers["price"] = o["price"].strip("$+")
    service_ld = {"@context": "https://schema.org", "@type": "Service", "name": d["name"], "serviceType": d["name"],
                  "description": d["desc"], "url": SITE + path, "areaServed": {"@type": "City", "name": "Reno, NV"},
                  "provider": {"@id": SITE + "/#business"}}
    if offers: service_ld["offers"] = offers
    scripts = ["app"]
    write("services/%s.html" % d["slug"], page(path, d["title"], d["desc"], body,
          ld=[service_ld, crumbs_ld(trail), faq_ld(d["faqs"])], scripts=scripts, flags=d.get("flags")))

# ======================================================================
# Shared sections
# ======================================================================
def ask_form(heading_level="h2", title="Ask Diane anything"):
    return f'''<div class="ask reveal" id="ask">
  <p class="eyebrow">Questions?</p>
  <{heading_level}>{title}</{heading_level}>
  <p class="muted">Curious about a service, prep, aftercare or pricing? Send a note and Diane will get back to you personally.</p>
  <form id="ask-form" class="ask-form" novalidate>
    <div id="ask-errors" class="form-errors" role="alert" hidden tabindex="-1"></div>
    <div class="field-row">
      <div class="field"><label for="ask-name">Your name</label><input id="ask-name" name="name" type="text" autocomplete="name" maxlength="60" required></div>
      <div class="field"><label for="ask-topic">Question about</label><select id="ask-topic" name="topic"></select></div>
    </div>
    <div class="field-row">
      <div class="field"><label for="ask-email">Email</label><input id="ask-email" name="email" type="email" autocomplete="email" maxlength="100"></div>
      <div class="field"><label for="ask-phone">Phone</label><input id="ask-phone" name="phone" type="tel" autocomplete="tel" maxlength="20"></div>
    </div>
    <p class="small muted ask-hint">Add an email or phone number so Diane can reply.</p>
    <fieldset class="field">
      <legend>Best way to reach you</legend>
      <div class="radio-row">
        <label class="check"><input type="radio" name="reply" value="Text" checked> Text</label>
        <label class="check"><input type="radio" name="reply" value="Email"> Email</label>
        <label class="check"><input type="radio" name="reply" value="Call"> Call</label>
      </div>
    </fieldset>
    <div class="field"><label for="ask-msg">Your question</label><textarea id="ask-msg" name="message" rows="5" maxlength="1200" required placeholder="Hi Diane, I'm thinking about my first Brazilian and wanted to ask…"></textarea></div>
    <p class="small muted">Please don't include medical history or other sensitive health details here. Diane will go over anything personal with you privately.</p>
    <div class="hp" aria-hidden="true"><label>Leave this empty <input type="text" name="company" tabindex="-1" autocomplete="off"></label></div>
    <label class="check agree"><input type="checkbox" id="ask-ok" required> I agree to be contacted about my question.</label>
    <div class="ask-actions"><button class="btn" type="submit" id="ask-send">Send my question</button><span class="small muted" id="ask-mode"></span></div>
    <p id="ask-status" class="ask-status" aria-live="polite" tabindex="-1" hidden></p>
  </form>
</div>'''

def contact_info(map_=True):
    mp = f'''<div class="map reveal"><div class="map-load"><p class="serif-note">1855 Plumas St #5, Reno, NV<br><a data-link="maps" href="{esc(B["maps"])}" target="_blank" rel="noopener">Open in Google Maps ↗</a></p></div><iframe title="Map: CherryBottoms Aesthetics, 1855 Plumas St #5, Reno, NV" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q=1855+Plumas+St+%235,+Reno,+NV+89509&amp;output=embed"></iframe></div>''' if map_ else ""
    return f'''<ul class="info-list">
  <li><span class="k">Studio</span><address>{esc(B["venue"])}<br>{esc(B["address"])}</address></li>
  <li><span class="k">Phone</span><span><a href="{esc(B["phoneHref"])}" data-link="phone">{esc(B["phone"])}</a><br><span class="small muted">Text "LINK" for Diane's booking link</span></span></li>
  <li><span class="k">Email</span><a href="mailto:{esc(B["email"])}" data-link="email">{esc(B["email"])}</a></li>
  <li><span class="k">Hours</span><span>{esc(B.get("hoursNote",""))}</span></li>
</ul>
<div class="cta-row" style="margin-top:0"><a class="btn" href="/book">Book Appointment</a><a class="btn btn-ghost" data-link="maps" href="{esc(B["maps"])}" target="_blank" rel="noopener">Get Directions <span aria-hidden="true">↗</span></a></div>
<ul class="social" aria-label="Follow CherryBottoms"><li><a data-link="instagram" href="{esc(B["instagram"])}" target="_blank" rel="noopener">Instagram</a></li><li><a data-link="facebook" href="{esc(B["facebook"])}" target="_blank" rel="noopener">Facebook</a></li><li><a data-link="reviews" href="{esc(B["reviews"])}" target="_blank" rel="noopener">Google reviews</a></li><li><a data-link="yelp" href="{esc(B["yelp"])}" target="_blank" rel="noopener">Yelp</a></li></ul>
{mp}'''

HOME_FAQ = [
  ("How do I book?", '<p>Tap <strong>Book Appointment</strong> to choose your service, day and time on our booking page, and Diane confirms by text. You can also book instantly on <a data-link="booking" href="https://cherrybaesthetic.glossgenius.com/" target="_blank" rel="noopener">GlossGenius</a>, or text <strong>"LINK"</strong> to <a data-link="phone" href="tel:+17754624291">775-462-4291</a> and Diane will send you the booking link.</p>'),
  ("Are deposits required?", "<p>Some services need a deposit. For example, the Dermaplane Pro Facial needs a $20 deposit for new clients. You'll see the exact amount and cancellation terms at checkout.</p>"),
  ("Is my first Brazilian going to be awkward?", "<p>Not here. CherryBottoms is a private, judgment-free studio. Diane walks you through what to expect and gives you guided aftercare and product tips after every wax.</p>"),
  ("Do you wax men?", '<p>Yes. Brazilian waxing is available for male anatomy. See <a href="/services/mens-waxing">Men\'s Waxing</a> for current pricing.</p>'),
  ("Can I pay in installments?", '<p>You can apply for a payment plan through <a data-link="financing" href="https://pay.withcherry.com/cherrybottoms-aesthetics" target="_blank" rel="noopener">Cherry</a>. Approval and terms are set by Cherry and its lending partners.</p>'),
  ("Will hyperpigmentation lightening work for me?", '<p>Results depend on your skin, the cause of the discoloration and how consistently you follow aftercare, and nothing is guaranteed. Book a <a href="/services/skincare-consultation">Skincare Consultation</a> so Diane can assess your skin and recommend a plan.</p>'),
]

def reviews_section(cls="section bg-cream"):
    return f'''<section class="{cls}" id="reviews" aria-labelledby="reviews-title">
  <div class="wrap">
    <div class="section-head center reveal"><p class="eyebrow center">Client experiences</p><h2 id="reviews-title">In their <em>own words</em></h2></div>
    <div id="quotes" class="reveal">
      <div class="reviews-cta">
        <span class="quote-mark" aria-hidden="true">&ldquo;</span>
        <p class="serif-note">The best way to hear about CherryBottoms is from the clients who know it. Read their reviews, in their own words, on Google and Yelp.</p>
        <div class="cta-row center"><a class="btn" data-link="reviews" href="{esc(B["reviews"])}" target="_blank" rel="noopener">Read Google Reviews <span aria-hidden="true">↗</span></a><a class="btn btn-ghost" data-link="yelp" href="{esc(B["yelp"])}" target="_blank" rel="noopener">Read Yelp Reviews <span aria-hidden="true">↗</span></a></div>
      </div>
    </div>
  </div>
</section>'''

def gallery_section(preview=False):
    head = '<div class="section-head center reveal"><p class="eyebrow center">Before &amp; after</p><h2>Real results, <em>shared with consent</em></h2><p class="muted">We only share before-and-after photos with each client\'s written consent. Individual results vary.</p></div>'
    filters = '' if preview else '<div class="filter-row" id="gallery-filters" role="group" aria-label="Filter results"></div>'
    more = '<div class="cta-row center"><a class="btn btn-ghost" href="/before-after">View the Results Gallery</a></div>' if preview else ""
    return f'''{head}{filters}<div id="portfolio-grid" class="gallery-grid" data-limit="{6 if preview else 0}"></div>{more}
<dialog class="lightbox" id="lightbox" aria-label="Enlarged photo"><button class="lb-close" type="button" aria-label="Close">×</button><img alt=""><p></p></dialog>'''

# ======================================================================
# Pages
# ======================================================================
def home():
    cards = "".join(card(s, reveal="reveal d%d" % (i % 3)) for i, s in enumerate(["brazilian-waxing", "mens-waxing", "vajacial", "dermaplaning", "hyperpigmentation-lightening", "skincare-consultation"]))
    body = f'''
<section class="hero" aria-labelledby="hero-title">
  <div class="hero-copy">
    <p class="eyebrow enter">Private waxing &amp; skincare studio · Reno, Nevada</p>
    <h1 id="hero-title" class="enter d1"><span>Beautiful Skin.</span><span><em>Confident You.</em></span></h1>
    <p class="lede enter d2">Discover personalized waxing and skincare treatments with Diane Rios in a private, welcoming studio where your comfort, confidence and individual needs come first.</p>
    <div class="cta-row enter d3"><a class="btn" href="/book">Book Your Appointment</a><a class="btn btn-ghost" href="/services">Explore Our Services</a></div>
    <div class="hero-meta enter d4"><span>Woman &amp; Latina-owned</span><span>One-on-one appointments</span><span>Plumas St, Reno</span></div>
  </div>
  <div class="hero-media reveal-photo">
    <img src="/assets/diane-bio.webp" width="800" height="1000" alt="Diane Rios, founder and esthetician of CherryBottoms Aesthetics, smiling in her Reno studio" fetchpriority="high">
    <div class="hero-badge"><strong>Diane Rios</strong><span>Founder &amp; esthetician</span></div>
  </div>
</section>

<section class="section" aria-labelledby="intro-title">
  <div class="wrap intro-grid">
    <div class="reveal">
      <p class="eyebrow">Welcome to CherryBottoms</p>
      <h2 id="intro-title">A Personal Approach <em>to Skincare</em></h2>
      <p class="lede">CherryBottoms Aesthetics is a private, woman-owned and Latina-owned waxing and skincare studio in Reno, Nevada. Every appointment is one-on-one with Diane, so your treatment, your questions and your comfort get her full attention.</p>
      <div class="owned-badges"><span>Woman-owned</span><span>Latina-owned</span><span>Inside Avionce Medical Spa</span></div>
    </div>
    <ul class="pillars reveal d1">
      <li><span class="pillar-num">i.</span><h3>Personalized treatments</h3><p>Every service is adjusted to your skin, your hair and your goals.</p></li>
      <li><span class="pillar-num">ii.</span><h3>A private appointment</h3><p>Just you and Diane in a calm, discreet studio. No rush, no audience.</p></li>
      <li><span class="pillar-num">iii.</span><h3>Professional guidance</h3><p>Clear explanations of what's happening and why, at every step.</p></li>
      <li><span class="pillar-num">iv.</span><h3>Individual aftercare</h3><p>You'll leave knowing exactly how to care for your skin until next time.</p></li>
      <li><span class="pillar-num">v.</span><h3>First-timers welcome</h3><p>Nervous about your first wax or facial? Diane will walk you through it.</p></li>
      <li><span class="pillar-num">vi.</span><h3>Flexible payment</h3><p>Pay at your visit, or apply for a payment plan through Cherry.</p></li>
    </ul>
  </div>
</section>

<section class="section bg-cream" aria-labelledby="svc-title">
  <div class="wrap">
    <div class="section-head center reveal"><p class="eyebrow center">Signature services</p><h2 id="svc-title">Explore Our <em>Treatments</em></h2><p class="muted">Each treatment has its own guide, with what to expect, how to prepare and how to care for your skin afterwards.</p></div>
    <div class="svc-grid">{cards}</div>
    <p class="center reveal" style="margin-top:36px"><span class="muted">Add-on:</span> <a href="/services/happy-hydration-peel">Happy Hydration Peel</a> &nbsp;·&nbsp; <a class="text-link" href="/services">View all services <span aria-hidden="true">→</span></a></p>
  </div>
</section>

<section class="section" aria-labelledby="diane-title">
  <div class="wrap founder-grid">
    <figure class="frame frame-offset founder-photo reveal"><div class="frame-inner zoom"><img loading="lazy" src="/assets/owner-diane.webp" width="740" height="924" alt="Diane Rios in her treatment room at CherryBottoms Aesthetics, wearing a black apron"></div></figure>
    <div class="founder-copy reveal d1">
      <p class="eyebrow">Meet your esthetician</p>
      <h2 id="diane-title">Meet Diane Rios</h2>
      <p class="sub">The Woman Behind CherryBottoms Aesthetics</p>
      <p>One of Reno's original body sculpting technicians, Diane saw the pandemic put her career on pause. She chose to rebuild, and CherryBottoms Aesthetics is the American Dream she created when she did.</p>
      <p class="pull">“I followed one calling the whole way: to change how waxing feels by replacing intimidation with genuine care and clear education.”</p>
      <p>For Diane, success isn't measured by results alone. It's how valued and confident you feel when you walk out the door.</p>
      <div class="cta-row"><a class="btn" href="/book">Book with Diane</a><a class="btn btn-ghost" href="/meet-diane">Read Her Story</a></div>
      <p style="margin-top:22px"><a class="text-link" data-link="press" href="{esc(B["press"])}" target="_blank" rel="noopener">Read her published interview <span aria-hidden="true">↗</span></a></p>
    </div>
  </div>
</section>

<section class="section bg-espresso" aria-labelledby="exp-title">
  <div class="wrap">
    <div class="section-head center reveal"><p class="eyebrow center">The client experience</p><h2 id="exp-title">Simple, private <em style="color:var(--rose)">and personal</em></h2></div>
    <ol class="steps-4 reveal">
      <li><span class="num">01</span><h3>Choose Your Treatment</h3><p>Read each service guide, or book a $20 consultation if you'd like Diane's advice first.</p></li>
      <li><span class="num">02</span><h3>Meet With Diane</h3><p>She'll ask about your skin, preferences and anything she should know, and explain what to expect.</p></li>
      <li><span class="num">03</span><h3>Enjoy Your Personalized Appointment</h3><p>One-on-one, in a private room, at a pace that keeps you comfortable.</p></li>
      <li><span class="num">04</span><h3>Continue Your Aftercare</h3><p>Leave with clear instructions and product tips, and a rebooking rhythm that suits you.</p></li>
    </ol>
    <div class="cta-row center reveal"><a class="btn btn-light" href="/book">Book Your Appointment</a></div>
  </div>
</section>

{reviews_section("section")}

<section class="section bg-cream" id="results">
  <div class="wrap">{gallery_section(preview=True)}</div>
</section>

<section class="section" aria-labelledby="gift-title">
  <div class="wrap">
    <div class="section-head center reveal"><p class="eyebrow center">Gifting &amp; flexible payment</p><h2 id="gift-title">Self-care, <em>on your terms</em></h2></div>
    <div class="duo">
      <div class="duo-card dark reveal"><span class="orn" aria-hidden="true"></span>
        <p class="eyebrow">Gift cards</p><h3>Give the gift of glow</h3>
        <p>Design a CherryBottoms gift card for someone you love, or treat yourself. Preview it on our site, then finish on secure GlossGenius checkout.</p>
        <div class="cta-row"><a class="btn btn-light" href="/packages#gift-cards">Design a Gift Card</a></div>
      </div>
      <div class="duo-card light reveal d1"><span class="orn" aria-hidden="true"></span>
        <p class="eyebrow">Payment plans</p><h3>Pay over time with Cherry</h3>
        <p>Split eligible treatments into installments. You apply directly with Cherry, and approval, rates and terms are set by Cherry and its lending partners.</p>
        <div class="cta-row"><a class="btn" data-link="financing" href="{esc(B["financing"])}" target="_blank" rel="noopener">Explore Payment Plans <span aria-hidden="true">↗</span></a></div>
        <p class="fine">Payment options through Cherry Technologies, Inc. are issued by its lending partners. See withcherry.com/lending-partners.</p>
      </div>
    </div>
  </div>
</section>

<section class="section bg-white" aria-labelledby="faq-title">
  <div class="wrap">
    <div class="section-head center reveal"><p class="eyebrow center">Good to know</p><h2 id="faq-title">Frequently Asked <em>Questions</em></h2></div>
    <div class="faq reveal">{faq_html(HOME_FAQ)}<p class="faq-more">More answers on our <a href="/faq">FAQ page</a>, or <a href="/contact#ask">ask Diane directly</a>.</p></div>
  </div>
</section>

<section class="section bg-cream" id="contact" aria-labelledby="visit-title">
  <div class="wrap contact-grid">
    <div class="reveal">
      <p class="eyebrow">Visit the studio</p>
      <h2 id="visit-title">Your next glow <em>starts here</em></h2>
      {contact_info()}
    </div>
    {ask_form("h2")}
  </div>
</section>'''
    write("index.html", page("/", "CherryBottoms Aesthetics | Brazilian Waxing & Skincare Studio in Reno, NV",
        "Private waxing and skincare studio in Reno, NV. Brazilian and men's waxing, vajacials, dermaplaning and hyperpigmentation lightening with Diane Rios at CherryBottoms Aesthetics.",
        body, ld=[faq_ld(HOME_FAQ)], scripts=["app", "contact"]))

def meet_diane():
    trail = [("Home", "/"), ("Meet Diane", "/meet-diane")]
    body = f'''
<section class="page-hero">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow enter">Founder &amp; esthetician</p>
    <h1 class="enter d1">Meet <em>Diane Rios</em></h1>
    <p class="lede enter d2">The woman behind CherryBottoms Aesthetics, and the reason so many Reno clients feel at ease from the moment they walk in.</p>
    <div class="cta-row enter d3"><a class="btn" href="/book">Book with Diane</a><a class="btn btn-ghost" data-link="press" href="{esc(B["press"])}" target="_blank" rel="noopener">Read Her Interview <span aria-hidden="true">↗</span></a></div>
  </div>
  <div class="page-hero-media reveal-photo"><img src="/assets/diane-bio.webp" width="800" height="1000" alt="Portrait of Diane Rios, founder of CherryBottoms Aesthetics" fetchpriority="high" style="object-position:50% 20%"></div>
</section>

<section class="section">
  <div class="wrap founder-grid">
    <div class="founder-copy reveal">
      <p class="eyebrow">Her story</p>
      <h2>Rebuilt with <em>purpose</em></h2>
      <p>One of Reno's original body sculpting technicians, Diane saw the pandemic put her career on pause. She chose to rebuild, and CherryBottoms Aesthetics is the American Dream she created when she did.</p>
      <p>“My journey has been one of growth and faith. It took me from Nevada to Utah and back home again, where I finally planted the roots of this studio. As a Latina entrepreneur, I followed one calling the whole way: to change how waxing feels by replacing intimidation with genuine care and clear education.”</p>
      <p>“I wanted a sanctuary where high-performance clinical aesthetics meet true empowerment. Success, for me, isn't measured by results alone. It's how valued and confident you feel when you walk out the door. Transformative skincare and our signature Brazilian wax should always come with expert skill and a spirit of grace.”</p>
      <p class="signature">Diane Rios</p>
    </div>
    <figure class="frame frame-offset founder-photo reveal d1"><div class="frame-inner zoom"><img loading="lazy" src="/assets/owner-diane.webp" width="740" height="924" alt="Diane Rios smiling in her treatment room"></div><figcaption>Diane in the CherryBottoms studio, Reno</figcaption></figure>
  </div>
</section>

<section class="section bg-cream">
  <div class="wrap split top">
    <div class="reveal">
      <p class="eyebrow">The journey</p>
      <h2>From body sculpting <em>to her own studio</em></h2>
      <p class="muted">The path that shaped Diane's approach to care.</p>
    </div>
    <ol class="journey reveal d1">
      <li><h3>Body sculpting beginnings</h3><p>Diane built her early career as one of Reno's original body sculpting technicians. Her studio's Facebook page still carries that name.</p></li>
      <li><h3>A pause, and a decision</h3><p>When the pandemic put that career on hold, she chose to rebuild rather than step away.</p></li>
      <li><h3>Nevada, Utah and home again</h3><p>A journey of growth and faith took her from Nevada to Utah and back home to Reno.</p></li>
      <li><h3>CherryBottoms Aesthetics</h3><p>She planted the roots of her own private studio, focused on waxing and skincare delivered with care, education and grace.</p></li>
    </ol>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head center reveal"><p class="eyebrow center">The trinity of care</p><h2>Three commitments behind <em>every appointment</em></h2><p class="muted">“Rooted in my Christian faith, I believe we're called to serve others with excellence. That belief shapes everything we do here.”</p></div>
    <ol class="values reveal">
      <li><span class="num">I</span><h3>Clinical Excellence</h3><p>More than half a decade of dedicated practice, from dermaplaning to advanced Brazilian waxing, delivered with precision at every visit.</p></li>
      <li><span class="num">II</span><h3>Client Education</h3><p>You'll understand what we're doing and why, and leave knowing exactly how to care for your skin between appointments.</p></li>
      <li><span class="num">III</span><h3>Community Mentorship</h3><p>Serving and uplifting the Reno community that helped build this studio, and sharing what she's learned along the way.</p></li>
    </ol>
  </div>
</section>

<section class="section bg-white">
  <div class="wrap split top">
    <div class="reveal">
      <p class="eyebrow">Recognition</p>
      <h2>Earned one client <em>at a time</em></h2>
      <p class="muted">Read Diane's full interview to learn more about her path and her business.</p>
      <div class="cta-row"><a class="btn btn-ghost" data-link="press" href="{esc(B["press"])}" target="_blank" rel="noopener">Read the Interview <span aria-hidden="true">↗</span></a></div>
    </div>
    <ul class="honors reveal d1">
      <li><span>Recognized as a <strong>Top 3 Beauty Salon in the 89509 area</strong>, earned through consistent 5-star Google reviews</span></li>
      <li><span>Honored by <strong>Latinas in Power Nevada</strong></span></li>
      <li><span>Featured in <strong>Soleish Las Vegas</strong> magazine as a premier skin lightening and Brazilian wax expert</span></li>
      <li><span><strong>BBB Accredited</strong> business</span></li>
    </ul>
  </div>
</section>
{book_band("When you walk into CherryBottoms, you're choosing a practice defined by excellence and a heart for service.", "“I'm Diane, and I look forward to beginning this journey with you.”")}'''
    write("meet-diane.html", page("/meet-diane", "Meet Diane Rios, Esthetician in Reno, NV | CherryBottoms Aesthetics",
        "Meet Diane Rios, founder of CherryBottoms Aesthetics in Reno. From body sculpting to her own private waxing and skincare studio, built on care, education and grace.",
        body, ld=[crumbs_ld(trail), {"@context": "https://schema.org", "@type": "Person", "name": B["owner"], "jobTitle": "Founder & Esthetician",
        "worksFor": {"@id": SITE + "/#business"}, "image": SITE + "/assets/diane-bio.webp", "url": SITE + "/meet-diane"}],
        flags=["Meet Diane: confirm the recognition list (Top 3 in 89509, Latinas in Power Nevada, Soleish Las Vegas, BBB Accredited) and 'more than half a decade' before launch.",
               "Meet Diane: the interview URL still says 'Dowdle'. Confirm Diane is happy to link it.",
               "Photography: a professional portrait session (studio attire, treatment room, consultation) would strengthen this page."]))

def services_index():
    trail = [("Home", "/"), ("Services", "/services")]
    cards = "".join(card(s, reveal="reveal d%d" % (i % 3)) for i, s in enumerate(CARDS))
    body = f'''
<section class="page-hero slim">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow center enter">Treatment menu</p>
    <h1 class="enter d1">Our <em>Services</em></h1>
    <p class="lede enter d2">Waxing, intimate skincare, facials and brightening treatments, each with its own in-depth guide so you know exactly what to expect before you book.</p>
  </div>
</section>
<section class="section">
  <div class="wrap"><div class="svc-grid">{cards}</div></div>
</section>
<section class="section bg-cream" id="menu" aria-labelledby="menu-title">
  <div class="wrap">
    <div class="section-head left reveal"><p class="eyebrow">Full price list</p><h2 id="menu-title">The complete <em>menu</em></h2><p class="muted">Prices shown are a reference. Your final price, deposit and availability are confirmed when you book.</p></div>
    <div class="tools" role="search">
      <div class="filters" id="filters" role="group" aria-label="Filter by category"></div>
      <label class="search"><span class="sr">Search treatments</span><input id="search" type="search" placeholder="Search: Brazilian, dermaplane, underarms…" autocomplete="off"></label>
    </div>
    <p id="result-count" class="result-count" aria-live="polite"></p>
    <div id="catalog"></div>
    <noscript><p>View the full menu and book at <a href="https://cherrybaesthetic.glossgenius.com/">cherrybaesthetic.glossgenius.com</a>.</p></noscript>
  </div>
</section>
{book_band()}'''
    write("services/index.html", page("/services", "Waxing & Skincare Services in Reno, NV | CherryBottoms Aesthetics",
        "All services at CherryBottoms Aesthetics in Reno: Brazilian and men's waxing, vajacials, Dermaplane Pro Facial, Happy Hydration Peel, hyperpigmentation lightening and skincare consultations.",
        body, ld=[crumbs_ld(trail)]))

def packages():
    trail = [("Home", "/"), ("Packages & Specials", "/packages")]
    p3, bb = svc("brazilian-3-pack"), svc("bring-your-bestie")
    body = f'''
<section class="page-hero slim">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow center enter">Packages &amp; specials</p>
    <h1 class="enter d1">Treat yourself, <em>and save</em></h1>
    <p class="lede enter d2">Prepaid packages for regulars, a waxing date with your best friend, brightening plans, gift cards and flexible payment.</p>
  </div>
</section>
<section class="section">
  <div class="pkg-grid">
    <article class="pkg featured reveal" data-service="brazilian-3-pack">
      <span class="pkg-tag">Save $30</span>
      <p class="eyebrow">For existing wax clients</p>
      <h2 style="font-size:2rem">Three Brazilian Waxes</h2>
      <div class="pkg-price"><strong data-price-label="brazilian-3-pack">{esc(p3["priceLabel"])}</strong><s>{esc(p3.get("compareAt",""))}</s></div>
      <p class="pkg-save">Valid for six months</p>
      <ul class="ticks">
        <li>Prepay your next three Brazilian waxes and save $30</li>
        <li>Keeps you on your 4–6 week rhythm, effortlessly</li>
        <li>Buy the package on GlossGenius, then book each visit as usual</li>
        <li>For existing waxing clients</li>
      </ul>
      <a class="btn" data-buy="brazilian-3-pack" href="{esc(p3.get("buyUrl") or B["booking"])}" target="_blank" rel="noopener">Buy Package <span aria-hidden="true">↗</span></a>
    </article>
    <article class="pkg reveal d1" data-service="bring-your-bestie">
      <span class="pkg-tag" style="background:var(--gold);color:var(--espresso)">Bring a friend</span>
      <p class="eyebrow">Waxing for two</p>
      <h2 style="font-size:2rem">Bring Your Bestie</h2>
      <div class="pkg-price"><strong data-price-label="bring-your-bestie">{esc(bb["priceLabel"])}</strong></div>
      <p class="pkg-save">Brazilian waxing for two</p>
      <ul class="ticks">
        <li>Brazilian waxing for you and a friend</li>
        <li>Soothing mask included</li>
        <li>A fun, private appointment together</li>
      </ul>
      <p class="status-note">Please confirm current availability when you book</p>
      <a class="btn btn-ghost" href="/book?service=bring-your-bestie">Request This Special</a>
    </article>
  </div>
</section>
<section class="section bg-cream">
  <div class="wrap split">
    <div class="reveal">
      <p class="eyebrow">Brightening packages</p>
      <h2>Hyperpigmentation <em>plans</em></h2>
      <ul class="ticks">
        <li><strong>3 sessions on the same area</strong> save about 10%</li>
        <li><strong>4 or more areas</strong> get 15% off the total</li>
        <li>From $95 per area for a single session</li>
      </ul>
      <div class="cta-row"><a class="btn" href="/services/hyperpigmentation-lightening#estimator">Estimate Your Plan</a><a class="btn btn-ghost" href="/services/skincare-consultation">Book a Consultation</a></div>
    </div>
    <div class="reveal d1" style="aspect-ratio:4/3">{tone("hyper", "rings", label="Hyperpigmentation lightening", extra="").replace('class="tone tone-hyper ', 'style="height:100%" class="tone tone-hyper ')}</div>
  </div>
</section>
<section class="section" id="gift-cards" aria-labelledby="gift-title">
  <div class="wrap">
    <div class="section-head center reveal"><p class="eyebrow center">Gift cards</p><h2 id="gift-title">Give the gift <em>of glow</em></h2><p class="muted">Design a CherryBottoms gift card for someone you love, or treat yourself. Preview it here, then finish on secure GlossGenius checkout.</p></div>
    <div class="gift-wrap reveal">
      <div class="gift-stage">
        <div id="gc-card" class="gc-card gc-signature" role="img" aria-label="Gift card preview">
          <span class="gc-sheen" aria-hidden="true"></span>
          <div class="gc-top"><img class="gc-seal" src="/assets/cb-seal.webp" width="240" height="240" alt=""><span class="gc-brand">CherryBottoms<em>Aesthetics</em></span></div>
          <p class="gc-occasion" id="gc-occasion">With Love</p>
          <div class="gc-bottom"><div class="gc-names"><span id="gc-to">For someone special</span><span id="gc-from"></span></div><strong class="gc-amount" id="gc-amount">$50</strong></div>
        </div>
        <p class="gc-message" id="gc-message" hidden></p>
        <div class="gc-covers" id="gc-covers" aria-live="polite"></div>
      </div>
      <form class="gift-form" id="gift-form" novalidate>
        <fieldset class="field"><legend>Choose an amount</legend>
          <div class="gc-chips" id="gc-amounts" role="group" aria-label="Gift card amount"></div>
          <div class="gc-custom" id="gc-custom-wrap" hidden><label for="gc-custom">Custom amount</label><div class="gc-dollar"><span aria-hidden="true">$</span><input id="gc-custom" type="number" inputmode="numeric" min="25" max="1000" step="5" placeholder="150"></div><p class="small muted" id="gc-custom-hint"></p></div>
        </fieldset>
        <fieldset class="field"><legend>Choose a design</legend><div class="gc-designs" id="gc-designs" role="radiogroup" aria-label="Gift card design"></div></fieldset>
        <fieldset class="field"><legend>Who is this gift card for?</legend>
          <div class="gc-chips" role="group" aria-label="Recipient"><button type="button" class="chip" data-for="other" aria-pressed="true">Someone else</button><button type="button" class="chip" data-for="self" aria-pressed="false">Myself</button></div>
        </fieldset>
        <div class="field-row" id="gc-names">
          <div class="field"><label for="gc-to-in">Recipient name</label><input id="gc-to-in" type="text" maxlength="40" autocomplete="off" placeholder="Their name"></div>
          <div class="field"><label for="gc-from-in">From</label><input id="gc-from-in" type="text" maxlength="40" autocomplete="off" placeholder="Your name"></div>
        </div>
        <div class="field"><label for="gc-msg">Message <span class="muted small" style="text-transform:none;letter-spacing:0">(optional)</span></label><textarea id="gc-msg" maxlength="160" rows="3" placeholder="You deserve a little self-care. Enjoy!"></textarea><p class="small muted gc-count"><span id="gc-count">0</span>/160</p></div>
        <div class="gc-delivery"><p><strong>Delivery:</strong> you'll enter the recipient's email and choose a delivery date at checkout. Scheduled cards arrive at 8:00 AM Pacific, or right away if you send it today.</p></div>
        <div class="gc-actions"><a class="btn" id="gc-buy" data-link="giftcards" href="{esc(CB["giftCards"]["url"])}" target="_blank" rel="noopener">Continue to Secure Checkout <span aria-hidden="true">↗</span></a><button type="button" class="btn btn-ghost" id="gc-copy">Copy My Card Details</button></div>
        <p class="small muted" id="gc-copy-status" aria-live="polite">Tip: copy your details first, then paste them into the GlossGenius gift card form. Nothing you type here is saved or sent.</p>
      </form>
    </div>
  </div>
</section>
<section class="section bg-espresso" id="financing">
  <div class="wrap split">
    <div class="reveal">
      <p class="eyebrow">Flexible payment</p>
      <h2>Pay over time <em style="color:var(--rose)">with Cherry</em></h2>
      <p>Split eligible treatments into installments with Cherry. You apply directly with Cherry, and approval, rates and terms are set by Cherry and its lending partners.</p>
      <div class="cta-row"><a class="btn btn-light" data-link="financing" href="{esc(B["financing"])}" target="_blank" rel="noopener">Explore Payment Plans <span aria-hidden="true">↗</span></a></div>
      <p class="fine">Payment options through Cherry Technologies, Inc. are issued by its lending partners. See withcherry.com/lending-partners.</p>
    </div>
    <ol class="steps-4 reveal d1" style="grid-template-columns:1fr">
      <li style="border-left:0;border-top:1px solid rgba(250,247,241,.16)"><span class="num" style="font-size:2rem;margin-bottom:8px">01</span><h3>Apply with Cherry</h3><p>A quick application on Cherry's secure site.</p></li>
      <li style="border-left:0;border-top:1px solid rgba(250,247,241,.16)"><span class="num" style="font-size:2rem;margin-bottom:8px">02</span><h3>Choose your plan</h3><p>Terms are set by Cherry and its lending partners.</p></li>
      <li style="border-left:0;border-top:1px solid rgba(250,247,241,.16)"><span class="num" style="font-size:2rem;margin-bottom:8px">03</span><h3>Book your treatment</h3><p>Choose "Payment plan" when you request your appointment.</p></li>
    </ol>
  </div>
</section>'''
    write("packages.html", page("/packages", "Packages, Specials & Gift Cards | CherryBottoms Aesthetics, Reno NV",
        "Save on Brazilian waxing with the 3-wax package, book Bring Your Bestie, build a hyperpigmentation plan, design a gift card or pay over time with Cherry at CherryBottoms Aesthetics in Reno.",
        body, ld=[crumbs_ld(trail)], scripts=["app", "giftcards"],
        flags=["Bring Your Bestie: confirm terms, duration, how clients book it and whether it's still offered.",
               "3 Brazilian Waxes Package: add the direct GlossGenius package link to buyUrl in services.js if there is one.",
               "Gift cards: paste the direct GlossGenius gift card link into giftCards.url and confirm the custom amount range."]))

def before_after():
    trail = [("Home", "/"), ("Before & After", "/before-after")]
    body = f'''
<section class="page-hero slim">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow center enter">Results gallery</p>
    <h1 class="enter d1">Before &amp; <em>After</em></h1>
    <p class="lede enter d2">Real CherryBottoms clients, shared only with their written consent. Every skin is different, and individual results vary.</p>
  </div>
</section>
<section class="section"><div class="wrap">{gallery_section()}</div></section>
<section class="section bg-cream">
  <div class="wrap-narrow center reveal">
    <p class="eyebrow center">Our consent promise</p>
    <h2>Your privacy <em>comes first</em></h2>
    <p class="muted">No photo is ever taken or shared without your permission. If you'd like to contribute your results, Diane will ask for your written consent and you can withdraw it at any time.</p>
    <div class="cta-row center"><a class="btn" href="/services/skincare-consultation">Book a Consultation</a><a class="btn btn-ghost" data-link="instagram" href="{esc(B["instagram"])}" target="_blank" rel="noopener">See Recent Work on Instagram</a></div>
  </div>
</section>'''
    write("before-after.html", page("/before-after", "Before & After Results | CherryBottoms Aesthetics, Reno NV",
        "Before-and-after results from CherryBottoms Aesthetics in Reno, shared only with written client consent. Waxing, facials and hyperpigmentation lightening.",
        body, ld=[crumbs_ld(trail)],
        flags=["Before & After: no consented photos have been supplied yet, so the gallery shows a 'coming soon' panel. Add entries to portfolio in services.js (with consent: true and a category).",
               "Before & After: confirm the consent promise wording (written consent, can withdraw at any time)."]))

def education():
    trail = [("Home", "/"), ("Client Education", "/client-education")]
    arts = [
      ("first-brazilian", "Waxing", "Your first Brazilian, explained", f'''
<p>If you've never had a Brazilian, it's natural to wonder what it involves. Here's the short version: a private room, a professional who has done this many times, and a calm, step-by-step process.</p>
{ul(["<strong>Before:</strong> let hair grow to about a quarter inch, exfoliate gently a day or two before, and arrive freshly showered in loose clothing.",
     "<strong>During:</strong> Diane explains each step, works in small sections and checks in on how you're feeling.",
     "<strong>After:</strong> keep the area cool, clean and friction-free for a day or two, then start gentle exfoliation."])}
<p><a class="text-link" href="/services/brazilian-waxing">Read the full Brazilian waxing guide <span aria-hidden="true">→</span></a></p>'''),
      ("waxing-vs-shaving", "Waxing", "Waxing vs. shaving", f'''
<p>Waxing removes hair from the root, while shaving cuts it at the surface. That's why waxing typically keeps skin smooth for around three to six weeks, compared with a day or a few after shaving. Your hair growth cycle affects how long results last.</p>
{ul(["<strong>Longer-lasting smoothness.</strong> Fewer touch-ups between appointments.",
     "<strong>Softer-feeling regrowth.</strong> No blunt razor stubble. With regular sessions, many clients notice regrowth gets finer or sparser over time.",
     "<strong>No razor nicks or razor burn.</strong> Some temporary redness or sensitivity after waxing is normal and usually settles quickly."])}'''),
      ("rebooking", "Waxing", "Your rebooking rhythm", '''
<p>Most clients rebook every <strong>four to six weeks</strong>. Staying on schedule catches hair in the right growth stage, which usually means a quicker, more comfortable wax.</p>
<div class="rebook">
  <video class="reel" muted loop playsinline preload="none" poster="/assets/video/waxing-every-4-6-weeks-poster.webp" aria-label="Short studio clip: wax warming, then a wax service">
    <source src="/assets/video/waxing-every-4-6-weeks.mp4" type="video/mp4">
  </video>
  <div><h3 style="margin-top:0">A peek inside the studio</h3><p class="muted">Wax warming, then a service in progress.</p><button class="btn btn-ghost btn-sm reel-toggle" type="button" aria-pressed="false">Play clip</button></div>
</div>'''),
      ("wax-aftercare", "Aftercare", "Caring for your skin after waxing", care_grid(WAX_AFTERCARE)),
      ("dermaplane-aftercare", "Aftercare", "Dermaplane aftercare: protect your glow", '''<p class="muted">From Diane's post-treatment checklist.</p>''' + care_grid([
        ("First 24–48 hours", "<p><strong>Skip the heat.</strong> Avoid heavy workouts, saunas, steam rooms and hot showers while your skin barrier is sensitive.</p><p><strong>SPF is non-negotiable.</strong> Avoid direct sun. If you're outdoors, reapply SPF every 2 hours, wear a hat and seek shade.</p>"),
        ("Keep your skin happy", "<p><strong>Pause actives.</strong> Skip retinol, exfoliating acids and scrubs for 3–5 days.</p><p><strong>Hydrate &amp; soothe.</strong> Stick to a gentle cleanser, hydrating serum and barrier-repairing moisturizer.</p>"),
        ("Timing your treatments", "<p><strong>Wait to wax.</strong> Hold off on facial waxing for at least 7 days after treatment. Waxing can be done right before dermaplaning, working up to the border so your skin isn't over-stressed.</p><p><strong>Stay consistent.</strong> Many clients book about every 4 weeks to keep peach fuzz away.</p>")])),
      ("peel-ingredients", "Skincare", "Inside the Happy Hydration Peel", ul([
        "<strong>Exfoliating acid blend</strong> (lactic 5%, salicylic 2%, mandelic) for gentle resurfacing and clearer-looking pores.",
        "<strong>Brightening complex</strong> (vitamin C, kojic and azelaic acids) for uneven tone, dark spots and dullness.",
        "<strong>Retinol</strong> to support cell turnover and smoother-looking skin.",
        "<strong>Aloe leaf &amp; green tea</strong> to calm and soothe."]) + '<p class="muted">Peels aren\'t right for every skin. Tell Diane about sensitivities, medications, pregnancy or recent treatments so she can decide whether this add-on suits you.</p>'),
      ("hyperpigmentation", "Skincare", "Understanding hyperpigmentation", '''
<p>Darker-looking patches often come from sun exposure, friction, irritation, ingrown hairs, shaving, hormonal changes or past breakouts. Lightening is gradual and works best alongside daily sun protection and less friction on the area. Results vary from person to person, and nothing is guaranteed.</p>
<p><a class="text-link" href="/services/hyperpigmentation-lightening">Explore hyperpigmentation lightening <span aria-hidden="true">→</span></a></p>'''),
    ]
    nav_ = "".join('<a class="chip" href="#%s">%s</a>' % (a[0], esc(a[2])) for a in arts)
    body_arts = "".join(f'''<article class="edu-article reveal" id="{a[0]}" aria-labelledby="t-{a[0]}"><header><p class="eyebrow">{esc(a[1])}</p><h2 id="t-{a[0]}">{esc(a[2])}</h2></header><div>{a[3]}</div></article>''' for a in arts)
    body = f'''
<section class="page-hero slim">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow center enter">The skin journal</p>
    <h1 class="enter d1">Client <em>Education</em></h1>
    <p class="lede enter d2">Guidance from Diane's own client guides on preparing, caring for your skin and getting the most from every appointment. Everyone's skin is different, so always follow the instructions she gives you at your visit.</p>
  </div>
</section>
<section class="section" style="padding-top:40px">
  <div class="wrap">
    <nav class="edu-nav reveal" aria-label="Topics">{nav_}</nav>
    {body_arts}
  </div>
</section>
{book_band("Questions about your skin?", "Book a $20 Skincare Consultation, or send Diane a question.", "skincare-consult")}'''
    write("client-education.html", page("/client-education", "Waxing & Skincare Education | Prep and Aftercare | CherryBottoms Aesthetics",
        "Prep and aftercare guides from CherryBottoms Aesthetics in Reno: your first Brazilian, waxing vs. shaving, rebooking, dermaplane aftercare, the Happy Hydration Peel and hyperpigmentation.",
        body, ld=[crumbs_ld(trail)],
        flags=["Client Education: the waxing aftercare and 'first Brazilian' guidance are standard guidance written for review. Dermaplane aftercare and peel ingredients come from Diane's own graphics."]))

FAQ_GROUPS = [
  ("Booking & policies", HOME_FAQ[:2] + [
    ("Where is the studio?", "<p>CherryBottoms Aesthetics is a private studio inside Avionce Medical Spa at 1855 Plumas St #5, Reno, NV. <a data-link=\"maps\" href=\"%s\" target=\"_blank\" rel=\"noopener\">Get directions</a>.</p>" % esc(B["maps"])),
    ("What are your hours?", "<p>Appointments are by appointment only. You'll see open days and times in the booking portal, and Diane confirms your exact time.</p>"),
    ("Do you offer gift cards?", '<p>Yes. <a href="/packages#gift-cards">Design a gift card</a> and finish on secure GlossGenius checkout.</p>'),
  ]),
  ("Waxing", [HOME_FAQ[2], HOME_FAQ[3],
    ("How long should my hair be?", "<p>About a quarter inch, roughly the length of a grain of rice, which is usually two to three weeks after shaving.</p>"),
    ("How often should I wax?", "<p>Most clients rebook every four to six weeks.</p>"),
  ]),
  ("Skincare", [HOME_FAQ[5],
    ("What's the difference between a vajacial and a wax?", '<p>A wax removes hair. A <a href="/services/vajacial">vajacial</a> treats the skin of the bikini area: bumps, ingrown hairs and texture.</p>'),
    ("Can I book the Happy Hydration Peel on its own?", '<p>No, it\'s an add-on to the <a href="/services/dermaplaning">Dermaplane Pro Facial</a>.</p>'),
  ]),
  ("Aftercare", [
    ("What should I avoid after waxing?", "<p>For the first 24–48 hours, skip hot tubs, saunas, heavy workouts and tight clothing, and keep the area out of the sun.</p>"),
    ("What should I avoid after dermaplaning?", "<p>Skip the heat for 24–48 hours, wear SPF, pause retinol and acids for 3–5 days, and wait at least 7 days before facial waxing.</p>"),
  ]),
  ("Payment", [HOME_FAQ[4]]),
]

def faq_page():
    trail = [("Home", "/"), ("FAQ", "/faq")]
    groups = "".join(faq_html(qas, g) for g, qas in FAQ_GROUPS)
    allq = [qa for _, qas in FAQ_GROUPS for qa in qas]
    body = f'''
<section class="page-hero slim">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow center enter">Good to know</p>
    <h1 class="enter d1">Frequently Asked <em>Questions</em></h1>
    <p class="lede enter d2">Answers about booking, preparation, appointments, waxing, skincare, aftercare and payment.</p>
  </div>
</section>
<section class="section"><div class="faq reveal">{groups}<p class="faq-more">Still wondering about something? <a href="/contact#ask">Ask Diane directly</a>.</p></div></section>
{book_band()}'''
    write("faq.html", page("/faq", "FAQ | Waxing & Skincare Questions | CherryBottoms Aesthetics, Reno NV",
        "Answers to common questions about booking, deposits, Brazilian waxing, vajacials, dermaplaning, hyperpigmentation, aftercare and payment plans at CherryBottoms Aesthetics in Reno.",
        body, ld=[crumbs_ld(trail), faq_ld(allq)],
        flags=["FAQ: hair-length and aftercare answers are standard guidance. Diane to approve. Cancellation/late policy isn't published anywhere yet; add it if Diane has one."]))

def contact():
    trail = [("Home", "/"), ("Contact", "/contact")]
    body = f'''
<section class="page-hero slim">
  <div class="page-hero-copy">
    {crumbs_html(trail)}
    <p class="eyebrow center enter">Contact &amp; location</p>
    <h1 class="enter d1">Visit the <em>Studio</em></h1>
    <p class="lede enter d2">A private studio inside Avionce Medical Spa on Plumas St, Reno. Book online, call, text or send Diane a question.</p>
  </div>
</section>
<section class="section">
  <div class="wrap contact-grid">
    <div class="reveal"><p class="eyebrow">Find us</p><h2>CherryBottoms <em>Aesthetics</em></h2>{contact_info()}</div>
    {ask_form("h2")}
  </div>
</section>'''
    write("contact.html", page("/contact", "Contact & Location | CherryBottoms Aesthetics, 1855 Plumas St, Reno NV",
        "Contact CherryBottoms Aesthetics: 1855 Plumas St #5 inside Avionce Medical Spa, Reno, NV. Call or text 775-462-4291, email Diane, get directions or book online.",
        body, ld=[crumbs_ld(trail)], scripts=["app", "contact"],
        flags=["Contact form has no endpoint yet. Messages open the visitor's text/email app until contactForm.endpoint is set (e.g. Formspree)."]))

def privacy():
    body = '''
<section class="page-hero slim"><div class="page-hero-copy"><p class="eyebrow center">Draft · pending owner approval</p><h1>Privacy &amp; <em>Terms</em></h1></div></section>
<section class="section"><div class="wrap-narrow">
<p class="callout">This page is a placeholder. Have the business owner (and, if needed, a legal advisor) approve final policies before the site goes into production.</p>
<h2>Privacy</h2>
<p>This website doesn't use analytics or advertising trackers. Fonts are hosted on this site, and the map on our contact page is provided by Google Maps.</p>
<p>If you use the "Ask Diane" questions form, we receive your name, contact details, topic and question, and use them only to answer you. Please don't include medical or other sensitive health details in the form. Form messages are delivered through a third-party form service, which handles them under its own privacy policy.</p>
<p>Our booking page doesn't store your details. When you send a booking request, it opens your own text or email app with the message written out, and it reaches Diane only when you press send.</p>
<p>When you book on GlossGenius or apply for a payment plan, you leave this site for GlossGenius (booking) or Cherry (financing). Those providers collect and handle your information under their own privacy policies.</p>
<p>If you contact us by phone, text or email, we use your details only to respond and manage your appointments.</p>
<h2>Terms</h2>
<p>Prices on this site are for reference and may change. Your price, deposit and cancellation terms are confirmed at checkout on GlossGenius.</p>
<p>Educational content is general information, not medical advice. Results vary from person to person, and nothing on this site guarantees a specific outcome. Follow the personal instructions you receive at your appointment.</p>
<p>Before-and-after images are shown only with client consent.</p>
<h2>Contact</h2>
<p>CherryBottoms Aesthetics · 1855 Plumas St #5, Reno, NV · <a href="tel:+17754624291">775-462-4291</a> · <a href="mailto:cherrybbsculpting@gmail.com">cherrybbsculpting@gmail.com</a></p>
</div></section>'''
    write("privacy.html", page("/privacy", "Privacy & Terms | CherryBottoms Aesthetics", "Privacy and terms for the CherryBottoms Aesthetics website.", body, noindex=True))

def not_found():
    body = '''<section class="page-hero slim"><div class="page-hero-copy"><p class="eyebrow center">Page not found</p><h1>This page has <em>moved</em></h1><p class="lede">Let's get you back on track.</p><div class="cta-row center"><a class="btn" href="/">Return Home</a><a class="btn btn-ghost" href="/services">View Services</a></div></div></section>'''
    write("404.html", page("/404", "Page Not Found | CherryBottoms Aesthetics", "The page you were looking for couldn't be found.", body, noindex=True))

def sitemap():
    urls = ["/", "/meet-diane", "/services"] + ["/services/" + d["slug"] for d in SERVICES] + ["/packages", "/before-after", "/client-education", "/faq", "/contact", "/book"]
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        "  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n" % (SITE, u if u != "/" else "/", TODAY) for u in urls) + "</urlset>\n"
    write("sitemap.xml", xml)
    write("robots.txt", "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % SITE)

def booking_page():
    """Re-skin book.html: keep every portal element and id, swap in the shared header/footer."""
    portal = open(os.path.join(ROOT, "tools", "portal.html"), encoding="utf-8").read()
    portal = portal.replace('<main id="portal" class="portal">', '<div id="portal" class="portal">').replace("</main>", "</div>")
    portal = portal.replace('href="index.html"', 'href="/"')
    html_ = page("/book", "Book an Appointment | CherryBottoms Aesthetics, Reno NV",
        "Request your Brazilian wax, vajacial, dermaplane facial, consultation or hyperpigmentation appointment with Diane at CherryBottoms Aesthetics in Reno.",
        portal, scripts=["booking", "app"], body_class="book-page")
    write("book.html", html_)

def build():
    home(); meet_diane(); services_index()
    for d in SERVICES: svc_page(d)
    packages(); before_after(); education(); faq_page(); contact(); privacy(); not_found(); booking_page(); sitemap()
