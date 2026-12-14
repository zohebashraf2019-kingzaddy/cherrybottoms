#!/usr/bin/env python3
"""
CherryBottoms Aesthetics static page generator.

The site stays a plain static site (no framework, no build step on Vercel).
This script only writes the .html files from shared templates so the header,
footer, SEO tags and service pages stay consistent. Run it after editing
tools/content.py or the business details in services.js:

    python3 tools/build.py

Prices, durations, deposits and links are read from services.js (the single
source of truth) and are also refreshed in the browser by app.js, so editing a
price in services.js updates the live site even without re-running this script.
"""
import html, json, os, subprocess, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def load_catalog():
    js = "global.window={};require(%s);process.stdout.write(JSON.stringify(window.CB))" % json.dumps(os.path.join(ROOT, "services.js"))
    return json.loads(subprocess.check_output(["node", "-e", js]))

CB = load_catalog()
B = CB["business"]
SITE = B.get("site", "https://cherrybottoms.vercel.app").rstrip("/")
V = "5"  # bump to refresh cached CSS/JS
TODAY = datetime.date.today().isoformat()

def esc(s): return html.escape(str(s), quote=True)
def svc(id_): return next(s for s in CB["services"] if s["id"] == id_)

# ---------------------------------------------------------------- line art
ART = {
  "lotus": '<path d="M60 94c-15-10-23-25-23-40 9 4 17 13 23 26 6-13 14-22 23-26 0 15-8 30-23 40z"/><path d="M60 94C47 79 45 58 60 32c15 26 13 47 0 62z"/><path d="M26 72c9 14 21 22 34 22s25-8 34-22"/>',
  "sprig": '<path d="M60 98V30"/><path d="M60 50c-11-2-19-10-21-21 11 2 19 10 21 21zm0 0c11-2 19-10 21-21-11 2-19 10-21 21zM60 72c-13-2-21-11-23-23 13 2 21 11 23 23zm0 0c13-2 21-11 23-23-13 2-21 11-23 23z"/>',
  "crest": '<path d="M60 22l28 12v24c0 20-12 32-28 40-16-8-28-20-28-40V34z"/><path d="M60 36v50"/><path d="M44 56c6 0 12 3 16 8 4-5 10-8 16-8"/>',
  "blade": '<path d="M36 88 80 36"/><path d="M76 31l11 11-6 6-11-11z"/><path d="M42 36l3 8 8 3-8 3-3 8-3-8-8-3 8-3z"/><path d="M84 76l2 5 5 2-5 2-2 5-2-5-5-2 5-2z"/>',
  "drop": '<path d="M60 20c15 22 27 36 27 52a27 27 0 0 1-54 0c0-16 12-30 27-52z"/><path d="M47 76a13 13 0 0 0 13 13"/>',
  "rings": '<circle cx="60" cy="60" r="36"/><circle cx="60" cy="60" r="24"/><circle cx="60" cy="60" r="12"/>',
  "duo": '<circle cx="47" cy="60" r="24"/><circle cx="73" cy="60" r="24"/>',
  "gift": '<rect x="30" y="50" width="60" height="42"/><path d="M30 64h60M60 50v42"/><path d="M60 50c-6-14-22-16-22-6s16 6 22 6c6 0 22 4 22-6s-16-8-22 6z"/>',
  "arch": '<path d="M34 96V56a26 26 0 0 1 52 0v40"/><path d="M44 96V58a16 16 0 0 1 32 0v38"/>',
}
def tone(kind, art, label=None, note=None, extra=""):
    lab = '<span class="tone-label">%s</span>' % esc(label) if label else ""
    nt = '<span class="photo-note">Photo to add: %s</span>' % esc(note) if note else ""
    return ('<div class="tone tone-%s %s" aria-hidden="true">%s<svg class="tone-art" viewBox="0 0 120 120" fill="none" stroke="currentColor" stroke-width="1.1" stroke-linecap="round" stroke-linejoin="round">%s</svg>%s</div>'
            % (kind, extra, nt, ART[art], lab))

# ---------------------------------------------------------------- navigation
SERVICE_NAV = [
  ("All Services", "/services"),
  ("Brazilian Waxing", "/services/brazilian-waxing"),
  ("Men's Waxing", "/services/mens-waxing"),
  ("Vajacial", "/services/vajacial"),
  ("Dermaplaning", "/services/dermaplaning"),
  ("Happy Hydration Peel", "/services/happy-hydration-peel"),
  ("Hyperpigmentation Lightening", "/services/hyperpigmentation-lightening"),
  ("Skincare Consultation", "/services/skincare-consultation"),
]
MAIN_NAV = [
  ("Home", "/"), ("Meet Diane", "/meet-diane"), ("Services", None),
  ("Packages & Specials", "/packages"), ("Before & After", "/before-after"),
  ("Client Education", "/client-education"), ("FAQ", "/faq"), ("Contact", "/contact"),
]
CHEV = '<svg class="chev" viewBox="0 0 10 10" aria-hidden="true"><path d="M1 3l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'

def nav(path):
    items = []
    for label, href in MAIN_NAV:
        if href is None:
            cur = path.startswith("/services")
            sub = "".join('<li><a href="%s"%s>%s</a></li>' % (h, ' aria-current="page"' if h == path else "", esc(l)) for l, h in SERVICE_NAV)
            items.append('<li class="has-drop"><button type="button" class="nav-drop-btn%s" aria-expanded="false" aria-controls="drop-services">Services %s</button>'
                         '<ul class="dropdown" id="drop-services">%s</ul></li>' % (" is-current" if cur else "", CHEV, sub))
        else:
            items.append('<li><a href="%s"%s>%s</a></li>' % (href, ' aria-current="page"' if href == path else "", esc(label)))
    items.append('<li class="nav-mobile-book"><a class="btn" href="/book">Book Appointment</a></li>')
    return items

def header(path):
    return f'''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><span class="hide-sm">Private studio inside Avionce Medical Spa</span><span class="sep hide-sm" aria-hidden="true">·</span><a href="{esc(B["maps"])}" target="_blank" rel="noopener" data-link="maps">1855 Plumas St #5, Reno</a><span class="sep" aria-hidden="true">·</span><a href="{esc(B["phoneHref"])}" data-link="phone">{esc(B["phone"])}</a></div>
<header class="site-header">
  <div class="header-inner">
    <a class="brand-logo" href="/" aria-label="CherryBottoms Aesthetics, home"><img src="/assets/logo-cherrybottoms-sm.webp" width="640" height="315" alt="CherryBottoms Aesthetics"></a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav"><span class="sr">Menu</span><span class="bars" aria-hidden="true"></span></button>
    <nav id="site-nav" class="site-nav" aria-label="Main">
      <ul class="nav-list">{"".join(nav(path))}</ul>
      <a class="btn btn-sm nav-book" href="/book">Book Appointment</a>
    </nav>
    <div class="nav-scrim" aria-hidden="true"></div>
  </div>
</header>'''

def footer():
    svc_links = "".join('<li><a href="%s">%s</a></li>' % (h, esc(l)) for l, h in SERVICE_NAV[1:])
    year = datetime.date.today().year
    return f'''<footer class="site-footer">
  <div class="footer-grid">
    <div class="footer-brand">
      <img loading="lazy" src="/assets/logo-cherrybottoms-sm.webp" width="640" height="315" alt="CherryBottoms Aesthetics">
      <p>Personalized waxing &amp; skincare with Diane Rios, in a private Reno studio.</p>
      <a class="btn btn-outline-light btn-sm" href="/book">Book Appointment</a>
    </div>
    <div><h3>Treatments</h3><ul><li><a href="/services">All Services</a></li>{svc_links}</ul></div>
    <div><h3>Studio</h3><ul><li><a href="/meet-diane">Meet Diane</a></li><li><a href="/packages">Packages &amp; Specials</a></li><li><a href="/packages#gift-cards">Gift Cards</a></li><li><a href="/before-after">Before &amp; After</a></li><li><a href="/client-education">Client Education</a></li><li><a href="/faq">FAQ</a></li><li><a href="/contact">Contact</a></li></ul></div>
    <div><h3>Visit</h3><ul>
      <li>{esc(B["venue"])}<br>{esc(B["address"])}</li>
      <li><a href="{esc(B["phoneHref"])}" data-link="phone">{esc(B["phone"])}</a></li>
      <li><a href="mailto:{esc(B["email"])}" data-link="email">{esc(B["email"])}</a></li>
      <li>{esc(B.get("hoursNote",""))}</li>
      <li><a href="{esc(B["instagram"])}" data-link="instagram" target="_blank" rel="noopener">Instagram</a> · <a href="{esc(B["facebook"])}" data-link="facebook" target="_blank" rel="noopener">Facebook</a> · <a href="{esc(B["yelp"])}" data-link="yelp" target="_blank" rel="noopener">Yelp</a></li>
    </ul></div>
  </div>
  <div class="footer-base">
    <span>© <span id="year">{year}</span> CherryBottoms Aesthetics · Woman &amp; Latina-owned · Reno, Nevada</span>
    <span><a href="/privacy">Privacy &amp; Terms</a> · Online booking by GlossGenius · Payment plans by Cherry</span>
  </div>
</footer>
<a class="mobile-book btn" href="/book">Book Your Appointment</a>
<div id="review-panel" hidden></div>'''

def business_ld():
    return {
      "@context": "https://schema.org", "@type": "BeautySalon", "@id": SITE + "/#business",
      "name": B["name"], "url": SITE + "/", "telephone": "+1-775-462-4291", "email": B["email"],
      "image": SITE + "/assets/diane-bio.webp", "logo": SITE + "/assets/logo-cherrybottoms.webp",
      "description": "Private waxing and skincare studio in Reno, NV: Brazilian waxing, men's waxing, vajacials, dermaplaning and hyperpigmentation lightening with Diane Rios.",
      "address": {"@type": "PostalAddress", "streetAddress": "1855 Plumas St #5", "addressLocality": "Reno", "addressRegion": "NV", "addressCountry": "US"},
      "geo": {"@type": "GeoCoordinates", "latitude": 39.506622, "longitude": -119.8130897},
      "founder": {"@type": "Person", "name": B["owner"]},
      "priceRange": "$$",
      "sameAs": [B["instagram"], B["facebook"], B["yelp"]],
    }

def crumbs_ld(trail):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + (h if h != "/" else "/")} for i, (n, h) in enumerate(trail)]}

def crumbs_html(trail):
    lis = []
    for i, (n, h) in enumerate(trail):
        lis.append('<li><a href="%s">%s</a></li>' % (h, esc(n)) if i < len(trail) - 1 else '<li aria-current="page">%s</li>' % esc(n))
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>%s</ol></nav>' % "".join(lis)

def page(path, title, desc, body, ld=None, scripts=("app",), flags=None, noindex=False, og_image="/assets/og-cherrybottoms.jpg", body_class=""):
    canon = SITE + (path if path != "/" else "/")
    lds = [business_ld()] + (ld or [])
    ld_html = "\n".join('<script type="application/ld+json">%s</script>' % json.dumps(x, ensure_ascii=False) for x in lds)
    sc = "\n".join('<script src="/%s.js?v=%s" defer></script>' % (s, V) for s in (["services"] + list(scripts)))
    fl = '<script type="application/json" id="page-flags">%s</script>' % json.dumps(flags or []) if flags else ""
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    return f'''<!doctype html>
<html lang="en" class="no-js">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{robots}
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#70223B">
<meta property="og:type" content="website">
<meta property="og:site_name" content="CherryBottoms Aesthetics">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{SITE}{og_image}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico?v=3" sizes="any">
<link rel="icon" href="/assets/favicon-32.png?v=3" type="image/png" sizes="32x32">
<link rel="icon" href="/assets/favicon-16.png?v=3" type="image/png" sizes="16x16">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png?v=3" sizes="180x180">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/cormorant-garamond-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/dm-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/style.css?v={V}">
<script>document.documentElement.classList.remove("no-js")</script>
{ld_html}
</head>
<body class="{body_class}">
{header(path)}
<main id="main">
{body}
</main>
{footer()}
{fl}
{sc}
</body>
</html>
'''

def write(rel, content):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", rel)

if __name__ == "__main__":
    import content
    content.build()
