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
    owner: "Diane Dowdle",
    tagline: "Waxing & Skincare · Reno, NV",
    address: "1855 Plumas St #5, Reno, NV",
    venue: "Inside Avionce Medical Spa",
    phone: "775-462-4291",
    phoneHref: "tel:+17754624291",
    sms: "sms:+17754624291?body=LINK",
    email: "cherrybbsculpting@gmail.com",
    booking: "https://cherrybaesthetic.glossgenius.com/",
    financing: "https://pay.withcherry.com/cherrybottoms-aesthetics",
    instagram: "https://www.instagram.com/cherrybottoms_aesthetics/",
    facebook: "https://www.facebook.com/cherrybottomsbodysculpting/",
    reviews: "https://www.google.com/maps/place//@39.506622,-119.8130897,17z/data=!3m1!4b1!4m3!3m2!1s0x80993fc55462ffa7:0x2cdb26a8c75c816e!12e1",
    maps: "https://www.google.com/maps/search/?api=1&query=1855+Plumas+St+%235+Reno+NV",
    press: "https://voyagedallas.com/interview/exploring-life-business-with-diane-dowdle-of-cherrybottoms-aesthetics",
    flags: ["Confirm 1855 Plumas St #5 / Avionce Medical Spa location before launch."]
  },

  categories: [
    { id: "waxing", label: "Waxing", blurb: "Brazilian waxing with guided aftercare in a private, welcoming studio." },
    { id: "vajacials", label: "Vajacials", blurb: "Intimate skincare focused on comfort, clarity and care for the bikini area." },
    { id: "facials", label: "Facials", blurb: "Dermaplaning, peels and one-on-one skin consultations." },
    { id: "hyperpigmentation", label: "Hyperpigmentation", blurb: "Lightening treatments for areas of uneven-looking tone. Results vary by person." },
    { id: "mens-waxing", label: "Men's Waxing", blurb: "Brazilian waxing for male anatomy, done with the same discretion and care." }
  ],

  services: [
    {
      id: "new-brazilian",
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
      id: "bring-your-bestie",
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
        "From the Waxing Promo graphic only. Confirm terms, duration and whether it is still offered.",
        "No separate GlossGenius listing was supplied. Confirm how clients book it."
      ]
    },
    {
      id: "vajacial",
      name: "Vajacial",
      categories: ["vajacials"],
      priceFrom: null,
      priceLabel: "See booking menu",
      duration: null,
      deposit: null,
      options: [],
      description: "An intimate-area skincare treatment. Ask Diane which option suits your skin goals.",
      status: "needs-confirmation",
      flags: ["Listed in the Instagram bio, but no price, duration or description was supplied. Add them before launch."]
    },
    {
      id: "dermaplane-pro",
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
      name: "Happy Hydration Peel (add-on)",
      categories: ["facials"],
      priceFrom: 40,
      priceLabel: "$40",
      duration: null,
      deposit: null,
      options: [],
      description: "Professional peel pads with lactic, salicylic and mandelic acids, a brightening complex, retinol, aloe and green tea. Cleanse, exfoliate, hydrate.",
      status: "needs-confirmation",
      flags: ["$20 promo (normally $40) ended November 30. Showing the regular $40. Verify the current price."]
    },
    {
      id: "skincare-consult",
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
      name: "Hyperpigmentation Lightening",
      categories: ["hyperpigmentation"],
      priceFrom: 95,
      priceLabel: "From $95 / area",
      duration: null,
      deposit: null,
      options: [],
      description: "Single sessions or 3-session packages for the same area. Choose 4 or more areas for 15% off the total. Build your plan and see an estimate in the Packages section.",
      status: "active",
      flags: ["No session duration supplied. Add it if known."]
    }
  ],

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

  /* Only add images with written client consent. Leave empty to show the "coming soon" panel. */
  portfolio: [
    // { src: "assets/portfolio/example.webp", alt: "Describe the photo", caption: "Treatment, sessions", consent: true }
  ]
};
