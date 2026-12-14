/*
 * CherryBottoms Aesthetics: single editable catalog
 * --------------------------------------------------
 * Every price, duration, link and promo on the site comes from this file.
 * Edit here, commit and push. Vercel redeploys automatically.
 *
 * Source of truth: GlossGenius booking screenshots, Instagram graphics and the
 * owner profile supplied on 2026-12-04. Never add options, prices or
 * service-specific URLs that the owner has not confirmed.
 *
 * status:
 *   "active"              shown normally
 *   "needs-confirmation"  shown with a "confirm at booking" note (owner must verify)
 *   "archived"            hidden from the public menu, kept for records
 * endsOn (YYYY-MM-DD): any active item past this date is archived automatically.
 * flags: internal QA notes, visible only in review mode (add ?review=1 to the URL).
 */
window.CB = {
  business: {
    name: "CherryBottoms Aesthetics",
    owner: "Diane Rios",
    tagline: "Waxing & Skincare · Reno, NV",
    address: "1855 Plumas St #5, Reno, NV",
    venue: "Inside Avionce Medical Spa",
    phone: "775-462-4291",
    phoneHref: "tel:+17754624291",
    sms: "sms:+17754624291?body=LINK",
    email: "cherrybbsculpting@gmail.com",
    booking: "https://cherrybaesthetic.glossgenius.com/",
    portal: "book.html",
    financing: "https://pay.withcherry.com/cherrybottoms-aesthetics",
    instagram: "https://www.instagram.com/cherrybottoms_aesthetics/",
    facebook: "https://www.facebook.com/cherrybottomsbodysculpting/",
    yelp: "https://www.yelp.com/biz/cherry-bottoms-aesthetics-reno",
    reviews: "https://www.google.com/maps/place//@39.506622,-119.8130897,17z/data=!3m1!4b1!4m3!3m2!1s0x80993fc55462ffa7:0x2cdb26a8c75c816e!12e1",
    maps: "https://www.google.com/maps/search/?api=1&query=1855+Plumas+St+%235+Reno+NV",
    press: "https://voyagedallas.com/interview/exploring-life-business-with-diane-dowdle-of-cherrybottoms-aesthetics",
    site: "https://cherrybottoms.vercel.app",   // canonical domain: change when a custom domain is connected
    hoursNote: "By appointment only. Open times show in the booking portal.",
    flags: [
      "Confirm 1855 Plumas St #5 / Avionce Medical Spa location before launch.",
      "Canonical URLs, sitemap and structured data use https://cherrybottoms.vercel.app. Update business.site (and rerun tools/build.py) when a custom domain is connected.",
      "No verified business hours yet. The site says 'By appointment only'. Add Diane's real hours (also used by the booking portal)."
    ]
  },

  categories: [
    { id: "waxing", page: "/services/brazilian-waxing", label: "Waxing", blurb: "Brazilian waxing with guided aftercare in a private, welcoming studio." },
    { id: "vajacials", page: "/services/vajacial", label: "Vajacials", blurb: "Intimate skincare focused on comfort, clarity and care for the bikini area." },
    { id: "facials", page: "/services/dermaplaning", label: "Facials", blurb: "Dermaplaning, peels and one-on-one skin consultations." },
    { id: "hyperpigmentation", page: "/services/hyperpigmentation-lightening", label: "Hyperpigmentation", blurb: "Lightening treatments for areas of uneven-looking tone. Results vary by person." },
    { id: "mens-waxing", page: "/services/mens-waxing", label: "Men's Waxing", blurb: "Brazilian waxing for male anatomy, done with the same discretion and care." }
  ],

  services: [
    {
      id: "new-brazilian",
      page: "/services/brazilian-waxing",
      minutes: 40,
      name: "New Brazilian Wax Client",
      categories: ["waxing", "mens-waxing"],
      priceFrom: 60,
      priceLabel: "$60+",
      duration: "40+ min",
      deposit: null,
      options: [
        { name: "Female anatomy", price: "$60" },
        { name: "Male anatomy", price: "$70" }
      ],
      description: "Each wax comes with guided aftercare instructions, aftercare product knowledge and tips.",
      status: "needs-confirmation",
      flags: [
        "New-client promo pricing ($60 / $70): confirm it is still running and has no end date.",
        "Duration 40+ min on GlossGenius, but the archived Black Friday waxing bundles listed 25+ min. Confirm."
      ]
    },
    {
      id: "brazilian-3-pack",
      page: "/packages",
      name: "3 Brazilian Waxes Package",
      categories: ["waxing"],
      purchase: true,               // prepaid package: bought on GlossGenius, not booked in the portal
      priceFrom: 180,
      priceLabel: "$180",
      compareAt: "$210",
      duration: "Valid for 6 months",
      deposit: "For existing wax clients",
      options: [
        { name: "3 × Brazilian wax (existing wax clients)", price: "Included" },
        { name: "You save", price: "$30" }
      ],
      description: "Prepay your next three Brazilian waxes and save $30. Your routine is set, so staying on your 4–6 week rhythm is effortless. Buy the package on GlossGenius, then book each visit as usual.",
      buyUrl: "https://cherrybaesthetic.glossgenius.com/",
      status: "live",
      flags: [
        "Button opens the main GlossGenius page. Paste the package's direct GlossGenius link into buyUrl if there is one.",
        "Terms & conditions come from GlossGenius. Confirm the 6-month validity and existing-client requirement."
      ]
    },
    {
      id: "bring-your-bestie",
      page: "/packages",
      minutes: 90,
      name: "Bring Your Bestie",
      categories: ["waxing"],
      priceFrom: 100,
      priceLabel: "$100",
      duration: null,
      deposit: null,
      options: [],
      description: "Brazilian waxing for you and a friend, with a soothing mask included.",
      status: "needs-confirmation",
      flags: [
        "Booking portal uses 90 min as a placeholder for two guests. Confirm.",
        "From the Waxing Promo graphic only. Confirm terms, duration and whether it is still offered.",
        "No separate GlossGenius listing was supplied. Confirm how clients book it."
      ]
    },
    {
      id: "vajacial",
      page: "/services/vajacial",
      minutes: 60,
      name: "Vajacial",
      categories: ["vajacials"],
      priceFrom: null,
      priceLabel: "See booking menu",
      duration: null,
      deposit: null,
      options: [],
      description: "An intimate-area skincare treatment. Ask Diane which option suits your skin goals.",
      status: "needs-confirmation",
      flags: [
        "Booking portal uses 60 min as a placeholder. Confirm.","Listed in the Instagram bio, but no price, duration or description was supplied. Add them before launch."]
    },
    {
      id: "dermaplane-pro",
      page: "/services/dermaplaning",
      minutes: 45,
      name: "Dermaplane Pro Facial",
      categories: ["facials"],
      priceFrom: 79,
      priceLabel: "$79",
      duration: "45 min",
      deposit: "$20 deposit for new clients",
      options: [],
      description: "A professional exfoliating facial that removes peach fuzz and dead surface skin for a smoother-looking complexion. Pair it with the Happy Hydration Peel.",
      status: "needs-confirmation",
      flags: [
        "The $79 graphic said 'Now until November 30th', but GlossGenius still listed $79. Confirm the current price.",
        "Original copy claimed it 'reduces acne scars'. Softened to avoid a treatment guarantee."
      ]
    },
    {
      id: "happy-hydration-peel",
      page: "/services/happy-hydration-peel",
      minutes: 15,
      name: "Happy Hydration Peel (add-on)",
      categories: ["facials"],
      priceFrom: 40,
      priceLabel: "$40",
      duration: null,
      deposit: null,
      options: [],
      description: "Professional peel pads with lactic, salicylic and mandelic acids, a brightening complex, retinol, aloe and green tea. Cleanse, exfoliate, hydrate.",
      status: "needs-confirmation",
      flags: [
        "Booking portal adds 15 min for the peel add-on as a placeholder. Confirm.","$20 promo (normally $40) ended November 30. Showing the regular $40. Verify the current price."]
    },
    {
      id: "skincare-consult",
      page: "/services/skincare-consultation",
      minutes: 15,
      name: "Skincare Consult",
      categories: ["facials", "hyperpigmentation"],
      priceFrom: 20,
      priceLabel: "$20",
      duration: "15 min",
      deposit: null,
      options: [],
      description: "Explore your skin goals with Diane and discover treatment options and care tips suited to your needs. Quotes are good for 30 days.",
      status: "active",
      flags: []
    },
    {
      id: "hyperpigmentation",
      page: "/services/hyperpigmentation-lightening",
      minutes: 30,
      name: "Hyperpigmentation Lightening",
      categories: ["hyperpigmentation"],
      priceFrom: 95,
      priceLabel: "From $95 / area",
      duration: null,
      deposit: null,
      options: [],
      description: "Single sessions or 3-session packages for the same area. Choose 4 or more areas for 15% off the total..",
      status: "active",
      flags: [
        "Booking portal uses 30 min per session (from the archived 30+ min listing). Confirm.","No session duration supplied. Add it if known."]
    }
  ],

  /*
   * On-site booking portal (book.html).
   * mode "request": clients pick a service, date and time, then SEND a request to Diane
   * by text or email. Nothing is booked or charged until Diane confirms.
   * Hours below are PLACEHOLDERS. Replace them with Diane's real schedule.
   */
  contactForm: {
    // Paste the form service endpoint here (e.g. https://formspree.io/f/XXXX).
    // Left empty, the form opens a pre-written text or email to Diane instead.
    endpoint: "",
    flags: ["Contact form has no endpoint yet. Messages open the visitor's text/email app until contactForm.endpoint is set."]
  },

  giftCards: {
    // Paste the direct GlossGenius gift card link here when you have it.
    url: "https://cherrybaesthetic.glossgenius.com/",
    amounts: [50, 75, 100, 200],
    customMin: 25,
    customMax: 1000,
    flags: ["Gift card button opens the main GlossGenius page. Replace giftCards.url with the direct gift card link.", "Confirm the custom amount range ($25 to $1,000 is a placeholder)."]
  },

  bookingPortal: {
    mode: "request",
    hours: {               // 0 = Sunday ... 6 = Saturday; null = closed. 24h "HH:MM".
      0: null,
      1: null,
      2: ["10:00", "18:00"],
      3: ["10:00", "18:00"],
      4: ["10:00", "18:00"],
      5: ["10:00", "18:00"],
      6: ["09:00", "15:00"]
    },
    slotStep: 30,          // minutes between start times
    leadHours: 12,         // earliest bookable time from now
    daysAhead: 60,         // how far ahead the calendar opens
    closedDates: [],       // e.g. ["2026-12-25", "2027-01-01"]
    addOns: ["happy-hydration-peel"],   // offered with facials
    payment: {
      onlineDeposits: false,   // switch on once Stripe/Square checkout is connected
      payAtVisit: true,
      cherry: true
    },
    flags: [
      "Business hours are PLACEHOLDERS (Tue–Fri 10–6, Sat 9–3). Replace with Diane's real schedule.",
      "Times are requests only. Live availability needs a calendar sync (GlossGenius, Google Calendar or a booking backend).",
      "Online deposits are off until a payment provider (Stripe or Square) is connected."
    ]
  },

  /* Single session / 3 sessions for the same area (save 10%). From the price-list graphic. */
  hyperpigmentation: {
    note: "3 sessions on the same area save 10%. Choose 4 or more areas and get 15% off the total.",
    multiAreaMin: 4,       // areas needed for the multi-area discount
    multiAreaDiscount: 0.15,
    groups: ["Face & neck", "Arms, knees & hands", "Intimate & body"],
    areas: [
      { area: "Full face", group: "Face & neck", single: 95, three: 257 },
      { area: "Neck", group: "Face & neck", single: 115, three: 310 },
      { area: "Underarms", group: "Arms, knees & hands", single: 115, three: 310 },
      { area: "Elbows", group: "Arms, knees & hands", single: 95, three: 257 },
      { area: "Knees / scars / hands", group: "Arms, knees & hands", single: 95, three: 257 },
      { area: "Brazilian area", group: "Intimate & body", single: 185, three: 499 },
      { area: "Inner thighs", group: "Intimate & body", single: 135, three: 365 },
      { area: "Perianal area", group: "Intimate & body", single: 135, three: 365 },
      { area: "Lower buttocks", group: "Intimate & body", single: 135, three: 365 }
    ],
    flags: ["Confirm whether the 15% (4+ areas) discount also applies on top of 3-session package prices. The estimator currently applies it to either."]
  },

  /* Expired promotions: never shown publicly, kept for the record. */
  archive: [
    {
      name: "Waxing Package Bundles (Black Friday)",
      priceLabel: "$350+", duration: "25+ min", options: 4,
      ran: "November 13–30, 2026", endsOn: "2026-11-30", status: "archived"
    },
    {
      name: "3-Pack Hyperpigmentation Lightening 20% off (Black Friday)",
      priceLabel: "$248+", duration: "30+ min", options: 3,
      areas: ["Brazilian area", "Perianal area", "Underarms"],
      ran: "November 13–30, 2026", endsOn: "2026-11-30", status: "archived",
      flags: ["$248+ does not equal 20% off the listed 3-pack prices. The promo has ended, so this is kept only for records."]
    },
    {
      name: "Happy Hydration Peel add-on promo",
      priceLabel: "$20 (normally $40)", ran: "Through November 30, 2026", endsOn: "2026-11-30", status: "archived"
    }
  ],

  /*
   * Client reviews shown in the homepage carousel.
   * Only add real reviews, copied word for word, with the client's permission to show them.
   * Leave empty to show links to Google and Yelp reviews instead.
   */
  testimonials: [
    // { quote: "Exact words from the review", name: "First name + last initial", source: "Google", consent: true }
  ],

  /*
   * Before & after gallery. Only add images with written client consent.
   * category: "waxing" | "hyperpigmentation" | "facials" | "vajacials"
   * Leave empty to show the "coming soon" panel.
   */
  portfolio: [
    // { src: "/assets/portfolio/example.webp", alt: "Describe the photo", caption: "Treatment, sessions", category: "hyperpigmentation", consent: true }
  ]
};
