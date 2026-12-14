# CherryBottoms Aesthetics website

A luxury boutique site for **CherryBottoms Aesthetics**, Diane Rios's woman- and Latin-owned intimate spa in Midtown Reno, NV. Built by Nexora Digital.

It's a static site with no build step and no framework, so it deploys to Vercel as-is.

## Structure

It's a static site with no framework and no build step on Vercel. Clean URLs (`/services/vajacial`) come from `cleanUrls` in `vercel.json`.

```
index.html                 Home
meet-diane.html            Founder story
services/index.html        All services + full searchable menu (/services)
services/*.html            One in-depth page per treatment (/services/brazilian-waxing, …)
packages.html              Packages & specials, gift card designer (#gift-cards), Cherry financing
before-after.html          Consent-only results gallery with filters and a lightbox
client-education.html      Prep and aftercare guides
faq.html · contact.html    FAQ accordion · map, contact details, "Ask Diane" form
book.html                  Booking portal (booking.js), unchanged logic
services.js                ★ The single editable catalog: prices, durations, deposits, links, promos,
                           testimonials, portfolio
app.js                     Prices from the catalog, nav, accordions, gallery, carousel, plan builder, review mode
giftcards.js · contact.js  Gift card designer · questions form
style.css                  Design tokens at the top (:root): cherry, espresso, champagne, ivory, rose, gold
assets/fonts/              Self-hosted Cormorant Garamond + DM Sans (OFL)
tools/build.py, content.py Page generator (not deployed; see below)
sitemap.xml · robots.txt   Generated
```

### Editing page copy
Page text lives in `tools/content.py`; the shared header, footer and SEO tags live in `tools/build.py`. After editing, run:

```
python3 tools/build.py
```

Prices don't need a rebuild: edit `services.js` and every page picks up the new price in the browser (rebuild only to refresh the static fallback text and structured data).

### Photography
Treatment cards and heroes use art-directed color panels until professional photos are ready. Open any page with `?review=1` to see a note on each panel describing the photo that belongs there. To use a photo, replace the `tone(...)` call in `tools/content.py` with an `<img>`.

## Editing content

Everything lives in **`services.js`**:

- **Change a price or duration:** edit the service object.
- **Add a service:** copy an object. Use only real, owner-confirmed options and keep the main GlossGenius link. There are no service-specific URLs.
- **Run a promotion:** add a service with `endsOn: "YYYY-MM-DD"`. It hides itself automatically after that date.
- **Portfolio:** add `{ src, alt, caption, consent: true }` entries. Only images with written client consent. The "coming soon" panel shows while the list is empty.
- **Logo:** `assets/logo-cherrybottoms.webp` / `-sm.webp` (background removed, sits on the deep-teal header, footer and founder card). Icons (CB monogram): `/favicon.ico`, `assets/favicon-16/32/48/192/512.png`, `apple-touch-icon.png`, `site.webmanifest`. Links carry `?v=3`; bump it if the icon changes so browsers refresh. Social preview: `og-cherrybottoms.jpg`.
- **Colors:** taken from the logo (lagoon teal, cherry red, gold leaf, pearl). Tokens at the top of `style.css`, finishes in the "Elegance layer" block.
- **Gift cards:** the `#gift-cards` section (`giftcards.js`) previews amount, design, names and message, then sends buyers to GlossGenius. Set the link and amounts in `services.js` → `giftCards`. Nothing typed there is saved or sent.
- **Prepaid packages:** add a service with `purchase: true`, `compareAt` and `buyUrl`. It shows a "Buy package" button to GlossGenius and stays out of the booking portal (see the 3 Brazilian Waxes package).

## Booking portal (`book.html`)

Every "Book" button on the site opens the on-site portal. Card buttons deep-link to their service (`book.html?service=dermaplane-pro`), and the brightening plan passes its areas (`&areas=0,2&pkg=three`).

**How it works now ("request" mode):** the client picks a service and options/add-ons, chooses an open day and time, enters their details and a payment preference, then taps **Send request by text** (or email). Their phone opens a pre-written message to Diane, who confirms the time. Nothing is booked, stored or charged by the website, and the page never claims an appointment is confirmed.

**Edit in `services.js` → `bookingPortal`:**
- `hours`: weekly studio hours (**currently placeholders: Tue–Fri 10–6, Sat 9–3**)
- `slotStep`, `leadHours`, `daysAhead`, `closedDates`
- `minutes` on each service sets the slot length (some are placeholders; see the review flags)
- `payment`: `payAtVisit`, `cherry`, `onlineDeposits`

**Making it fully live later:**
1. **Real availability:** sync to Diane's calendar (GlossGenius has no public API, so the options are Google Calendar free/busy via a Vercel serverless function, or moving booking to a provider with an API such as Square Appointments, Acuity or Cal.com). Replace `slotsFor()` in `booking.js` with a fetch to that endpoint.
2. **Deposits/payments:** create a Stripe Checkout (or Square) session from a Vercel function, set `payment.onlineDeposits: true` and `payment.checkoutUrl`, and send the client there from step 4. Never collect card numbers in this site's own fields.
3. **Confirmations:** write the booking server-side, then send the confirmation email/SMS (e.g. Resend + Twilio) only after the slot is actually reserved.

## Owner review mode

Open the site with **`?review=1`** (for example `https://your-site.vercel.app/?review=1`). A panel lists every open question, and each card shows its flags. Visitors never see this.

### Open items to confirm before launch
1. **Location:** 1855 Plumas St #5 vs. "Avionce Medical Spa, Reno" in the Instagram bio.
2. **New Brazilian Wax Client** $60 (female) / $70 (male): is it still running?
3. **Bring Your Bestie** $100 with soothing mask: terms, duration and how to book.
4. **Dermaplane Pro Facial** $79: the promo graphic said "until November 30th". Is $79 still the price?
5. **Happy Hydration Peel** add-on: the $20 promo ended Nov 30, so the site shows the regular $40. Verify.
6. **Vajacials:** price, duration and description are needed (only the bio mentions them).
7. **Durations:** Brazilian lists 40+ min, while the archived waxing bundles listed 25+ min. Hyperpigmentation has no duration.
8. **Owner name:** the site now uses Diane **Rios** (from her bio). The VoyageDallas interview URL still says Dowdle.
9. **Founder bio claims:** confirm the Top 3 (89509), Latinas in Power Nevada, Soleish Las Vegas and BBB Accredited mentions before launch.
10. **3 Brazilian Waxes package** ($180, was $210, 6 months, existing wax clients): add the direct GlossGenius package link to `buyUrl` if there is one.
11. **Contact form:** create a form service (e.g. Formspree) and paste its endpoint into `services.js` → `contactForm.endpoint`. Until then, questions open a pre-written text or email to Diane. Update the privacy page with the chosen provider.
12. **Gift cards:** paste the direct GlossGenius gift card link into `giftCards.url` (it currently opens her main GlossGenius page) and confirm the custom amount range.
13. **Privacy/Terms** text approval, the domain (for canonical, sitemap and JSON-LD) and Google Business hours.

### Archived (not shown publicly)
- Black Friday Waxing Package Bundles: $350+, 25+ min, 4 options, Nov 13–30
- Black Friday 3-Pack Hyperpigmentation 20% off: $248+, 30+ min, 3 options (Brazilian, perianal, underarms). Note that $248+ doesn't match 20% off the listed 3-pack prices.
- Happy Hydration Peel $20 promo (normally $40), ended Nov 30
- Supplied videos that were left out: the Black Friday/Christmas reel (expired promo plus a copyrighted movie clip) and the "$79 until Nov 30" dermaplane reel (expired)

## Content rules followed
- Booking always goes to GlossGenius and financing to Cherry. The site never simulates appointments or payments.
- Testimonials only appear if real, consented reviews are added to `testimonials` in `services.js`. Until then the site links to Google and Yelp. There are no fabricated results.
- Aftercare comes from Diane's own graphics. Benefits are worded realistically, with no medical guarantees.
- There's no tracking and no analytics. The only form is the "Ask Diane" questions form (`contact.js`), which asks people not to include health details.

## Deploy (Vercel)
1. In Vercel, go to **Add New → Project** and import `zohebashraf2019-kingzaddy/cherrybottoms`.
2. Set Framework Preset to **Other**. Leave the build command empty and the output directory as root.
3. Deploy. Every push to `main` redeploys.
4. Once the domain is connected:
   - Add `<link rel="canonical" href="https://DOMAIN/">` in `index.html` (there's a placeholder comment).
   - Change `og:image` to the full address `https://DOMAIN/assets/og-cherrybottoms.jpg` so the logo shows when the link is shared.
   - In Google Search Console, request indexing so Google picks up the CB favicon.
   - Paste the verified JSON from `structured-data.json` into a `<script type="application/ld+json">` tag.
   - Add `sitemap.xml` and uncomment the Sitemap line in `robots.txt`.

## Local preview
```
python3 -m http.server 8000   # then open http://localhost:8000
```

Optional: to avoid any third-party requests, self-host the Cormorant Garamond and Jost fonts and remove the Google Fonts `<link>`.
