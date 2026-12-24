"""Static site generator for buysmarttoilet.com (replaces the Shopify store; Nov 2026, upgraded Dec 2026).

Run:  python -I _src/build.py            (reads _src/data/products.json + _src/catalog.json)
Writes every page at the SAME paths the Shopify store used (/products/<handle>/, /pages/contact/, ...)
so old URLs keep working. Guide copy: _src/guides.py. Ported kit pages: _src/kit.py + _src/kit/.

Checkout: each SKU gets a "Buy now" button when _src/catalog.json has its Stripe Payment Link.
Without a link the SKU shows "Call to order" + "Request a quote". No secret keys live anywhere here.
Never add dealer cost to any file in this repo (it is public).
"""
import html, json, os, re, sys, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIABILITY = "Not medical advice. Talk with your doctor or an occupational therapist about your needs. No bathing product removes all risk."
SRC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC)
import guides  # noqa: E402
import kit  # noqa: E402
from product_notes import NOTES  # noqa: E402

CAT = json.load(open(os.path.join(SRC, "catalog.json"), encoding="utf-8"))
SITE = "https://buysmarttoilet.com"
NAME = "Buy Smart Toilet"
SELLER = CAT["seller"]
LEGAL = CAT["seller_legal"]
PHONE = CAT["phone_txt"]
TEL = CAT["phone_tel"]
# Zach's rule: no public static Buy buttons unless he approves them (card-testing attack, Oct 2026).
LINKS = {k: v.strip() for k, v in CAT["payment_links"].items() if v.strip()} if CAT.get("allow_public_payment_links") else {}
for _u in LINKS.values():
    if not re.match(r"^https://buy\.stripe\.com/[A-Za-z0-9_]+$", _u):
        raise SystemExit("Payment link must look like https://buy.stripe.com/xxxx : " + _u)
CHECKOUT_LIVE = bool(LINKS)
TODAY = datetime.date(2026, 12, 3)
PRICE_DATE = "December 3, 2026"
LEAD = "https://clients.eyetoad.com/lead/send.php"
DEFAULT_OG = [""]
ORG_ID = SITE + "/#store"

CSP = ("default-src 'self'; img-src 'self' data:; script-src 'self'; "
       "style-src 'self'; connect-src https://clients.eyetoad.com; form-action https://clients.eyetoad.com; "
       "base-uri 'self'; object-src 'none'")

GROUPS = [
    ("Smart toilets", ["Smart Toilet"]),
    ("Bidet seats", ["Bidet Seat"]),
    ("Toilets, upflush and seats", ["Toilet", "Upflush Toilet", "Macerating Toilet", "Toilet Seat"]),
]

def loc(src, w):
    """Shopify CDN URL -> local resized WebP (made from the exported originals)."""
    stem = os.path.splitext(src.split("?")[0].rsplit("/", 1)[-1])[0]
    return f"/assets/img/shop/{stem}-{w}.webp"

def esc(s):
    return html.escape(str(s), quote=True)

def fmt(v):
    v = float(v)
    s = "${:,.2f}".format(v)
    return s[:-3] if s.endswith(".00") else s

def text_of(h):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h or ""))).strip()

def write(path, content):
    if path == "/":
        full = os.path.join(ROOT, "index.html")
    elif re.search(r"\.(html|xml|txt|json)$", path):
        full = os.path.join(ROOT, path.strip("/"))
    else:
        full = os.path.join(ROOT, path.strip("/"), "index.html")
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)

NAV = [("/#shop", "Shop"), ("/compare-smart-toilets/", "Compare"), ("/will-it-fit/", "Will it fit?"),
       ("/guides/", "Guides"), ("/faq/", "FAQ")]

ORG = {"@context": "https://schema.org", "@type": "OnlineStore", "@id": ORG_ID, "name": NAME, "url": SITE + "/",
       "logo": {"@type": "ImageObject", "url": SITE + "/assets/icon-512.png", "width": 512, "height": 512},
       "image": SITE + "/assets/og-default.jpg",
       "description": f"Online store for ANZZI smart toilets, bidet seats, comfort-height and upflush toilets, run by {SELLER}, an authorized ANZZI dealer.",
       "telephone": TEL, "areaServed": {"@type": "Country", "name": "United States"}, "currenciesAccepted": "USD",
       "parentOrganization": {"@type": "Organization", "name": SELLER, "legalName": LEGAL, "url": "https://www.agingsafelybaths.com/"},
       "contactPoint": {"@type": "ContactPoint", "telephone": TEL, "contactType": "sales", "areaServed": "US", "availableLanguage": "English"},
       "brand": {"@type": "Brand", "name": "ANZZI"}}

def page(path, title, desc, body, schema=None, crumbs=None, og_img=None, noindex=False, extra_css=False, og_type="website"):
    canon = SITE + path
    ld = []
    if schema:
        ld.extend(schema if isinstance(schema, list) else [schema])
    if crumbs:
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (u, n) in enumerate(crumbs)]})
    ld_html = "".join('<script type="application/ld+json">%s</script>\n' % json.dumps(x, ensure_ascii=False).replace("</", "<\\/") for x in ld)
    crumb_html = ""
    if crumbs and len(crumbs) > 1:
        parts = ['<a href="%s">%s</a>' % (u, esc(n)) for u, n in crumbs[:-1]] + ['<span aria-current="page">%s</span>' % esc(crumbs[-1][1])]
        crumb_html = '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % " / ".join(parts)
    nav = "".join('<a href="%s">%s</a>' % (u, t) for u, t in NAV)
    og = og_img or DEFAULT_OG[0]
    css2 = '<link rel="stylesheet" href="/assets/bst.css">\n' if extra_css else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
{'' if noindex else '<link rel="canonical" href="' + canon + '">'}
{'<meta name="robots" content="noindex">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
{'' if noindex else '<meta property="og:url" content="' + canon + '">'}
<meta property="og:image" content="{esc(og)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="alternate" type="text/plain" title="LLM summary" href="/llms.txt">
<link rel="alternate" type="application/json" title="Product catalog" href="/products.json">
<link rel="stylesheet" href="/assets/site.css">
{css2}{ld_html}<link rel="manifest" href="/site.webmanifest"><script src="/install.js" defer></script></head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="strip"><div class="wrap"><span class="sx">Authorized ANZZI dealer · Questions? </span>Call <a href="tel:{TEL}">{PHONE}</a><span class="sx"> · Price and delivery confirmed before you pay</span></div></div>
  <div class="wrap bar">
    <a class="brand" href="/"><img src="/assets/logo-light.svg" width="260" height="85" alt="{NAME} home"></a>
    <nav class="mainnav" aria-label="Main">{nav}</nav>
    <a class="tel" href="tel:{TEL}" aria-label="Call {PHONE}">{PHONE}</a>
    <a class="btn btn-sm" href="/pages/contact/"><span class="sx">Get a </span>quote</a>
  </div>
</header>
<main id="main" class="wrap">
{crumb_html}
{body}
</main>
<footer class="foot">
  <div class="wrap cols">
    <div><p class="flogo"><img src="/assets/logo.svg" width="195" height="64" alt="{NAME}" loading="lazy"></p>
      <p>Smart toilets, bidet seats and accessible toilets, explained plainly. Run by {SELLER}, an authorized ANZZI dealer in Colorado. We are not ANZZI.</p>
      <p>Call <a href="tel:{TEL}">{PHONE}</a></p></div>
    <div><p class="fh">Shop</p><ul>
      <li><a href="/#shop">All products</a></li><li><a href="/compare-smart-toilets/">Compare models</a></li>
      <li><a href="/will-it-fit/">Will it fit?</a></li><li><a href="/pages/contact/">Request a quote</a></li></ul></div>
    <div><p class="fh">Guides &amp; tools</p><ul>
      <li><a href="/smart-toilet-buying-guide/">Smart toilet buying guide</a></li>
      <li><a href="/smart-toilet-vs-bidet-seat/">Smart toilet or bidet seat?</a></li>
      <li><a href="/smart-toilet-outlet-requirements/">Smart toilet outlet requirements</a></li>
      <li><a href="/comfort-height-accessible-toilets/">Comfort height toilets</a></li>
      <li><a href="/upflush-calculator/">Upflush calculator</a></li>
      <li><a href="/guides/">All guides</a></li></ul></div>
    <div><p class="fh">Help</p><ul>
      <li><a href="/shipping/">Shipping</a></li><li><a href="/returns/">Returns</a></li><li><a href="/warranty/">Warranty</a></li>
      <li><a href="/faq/">FAQ</a></li><li><a href="/terms/">Terms of sale</a></li><li><a href="/privacy/">Privacy</a></li><li><a href="/about/">About</a></li></ul></div>
  </div>
  <p class="wrap small liability-note">{LIABILITY}</p>
  <p class="wrap small">Prices checked {PRICE_DATE}. Delivery cost and timing are confirmed for your ZIP code before you pay. ANZZI and ENVO are trademarks of their owner, used to identify the products we sell. &copy; 2026 {LEGAL}.</p>
</footer>
</body>
</html>
"""

# ---------- products ----------
PRICE_FIXES = []

def clean_body(b, prices):
    b = b or ""
    b = re.sub(r"\s(style|class|data-[\w-]+)=\"[^\"]*\"", "", b)
    b = b.replace("<h3>", "<h2>").replace("</h3>", "</h2>")
    for old, new in prices:
        b = b.replace(old, new)
    # Warranty length varies by component; we only promise what the written terms say.
    b = b.replace("ANZZI's limited lifetime warranty", "ANZZI's limited manufacturer warranty (ask us for the written terms)")
    b = b.replace("a limited lifetime warranty", "the manufacturer's limited warranty (ask us for the written terms)")
    return b

def short_title(p):
    return p["title"].split(" — ")[0]

def vname(v, st):
    return v["title"] if v["title"] != "Default Title" else st

def ship_info(h):
    kind, weight = CAT["shipping"].get(h, ["confirm", ""])
    label = {"freight": "Ships by freight truck, curbside (LTL)", "parcel": "Ships small parcel to your door",
             "confirm": "Shipping method confirmed with your quote"}[kind]
    return kind, label, weight

def product_page(p, all_products):
    h = p["handle"]
    path = f"/products/{h}/"
    st = short_title(p)
    vs = p["variants"]
    prices = sorted(float(v["price"]) for v in vs)
    lo, hi = prices[0], prices[-1]
    price_txt = fmt(lo) if lo == hi else f"{fmt(lo)}–{fmt(hi)}"
    imgs = p["images"][:5]
    main_img = imgs[0]["src"] if imgs else ""
    alt = esc(st)
    thumbs = "".join(f'<img src="{loc(i["src"], 320)}" width="160" height="160" loading="lazy" decoding="async" alt="{alt}, view {n+2}">' for n, i in enumerate(imgs[1:5]))
    kind, ship_label, weight = ship_info(h)
    # Variant picker (radios). Works without JS: the SKU table below has a buy/call cell per row.
    first = vs[0]
    radios = ""
    if len(vs) > 1:
        radios = '<fieldset class="vpick"><legend>Choose an option</legend>' + "".join(
            f'<label><input type="radio" name="v" value="{esc(v["sku"])}" data-price="{esc(fmt(v["price"]))}" '
            f'data-link="{esc(LINKS.get(v["sku"], ""))}" data-name="{esc(vname(v, st))}"{" checked" if i == 0 else ""}> '
            f'<span>{esc(vname(v, st))}</span> <b>{fmt(v["price"])}</b></label>' for i, v in enumerate(vs)) + "</fieldset>"
    link0 = LINKS.get(first["sku"], "")
    buy_btn = (f'<a class="btn" id="buy" href="{esc(link0)}" rel="noopener"{"" if link0 else " hidden"}>Buy now, secure checkout</a>')
    call_btn = (f'<a class="btn" id="call" href="tel:{TEL}"{" hidden" if link0 else ""}>Call to order: {PHONE}</a>')
    quote_btn = f'<a class="btn btn-ghost" href="/pages/contact/?item={esc(h)}">Request a written quote</a>'
    def cell(v):
        l = LINKS.get(v["sku"])
        return f'<a href="{esc(l)}" rel="noopener">Buy</a>' if l else f'<a href="tel:{TEL}">Call</a>'
    var_rows = "".join(f'<tr><td>{esc(vname(v, st))}</td><td>{esc(v["sku"])}</td><td>{fmt(v["price"])}</td><td>{cell(v)}</td></tr>' for v in vs)
    others = [q for q in all_products if q["handle"] != h]
    same = [q for q in others if q["product_type"] == p["product_type"]]
    diff = [q for q in others if q["product_type"] != p["product_type"]]
    idx = all_products.index(p)
    related = same[:1] + [diff[(idx + k) % len(diff)] for k in range(2)] if diff else same[:3]
    rel_html = "".join(card(q) for q in related)
    guide_link = guides.GUIDE_FOR_TYPE.get(p["product_type"], ("/smart-toilet-vs-bidet-seat/", "Smart toilet or bidet seat? How to choose"))
    elec = p["product_type"] in ("Smart Toilet", "Upflush Toilet", "Macerating Toilet") or ("Electric Bidet" in p.get("tags", []))
    faq = [
        (f"How is the {st} delivered?", f"{ship_label}{(' (' + weight + ')') if weight else ''}. " +
         (f"Plan for two people to move the {st} from the curb, and inspect the crate before you sign. " if kind == "freight" else "") +
         "Delivery cost for your ZIP code is confirmed before you pay."),
        (f"Does the {st} need an electrical outlet?", f"Yes. The {st} needs a GFCI-protected outlet near the toilet." if elec
         else f"No. The {st} needs no electricity."),
    ]
    faq_html = "".join(f"<h3>{esc(q)}</h3><p>{esc(a)}</p>" for q, a in faq)
    good, skip = NOTES.get(h, ([], []))
    fit_html = (f'<h2>Is the {esc(st)} right for you?</h2><div class="fitcols"><div><h3>Good choice if</h3><ul>' + "".join(f"<li>{esc(x)}</li>" for x in good) +
                '</ul></div><div><h3>Skip it if</h3><ul>' + "".join(f"<li>{esc(x)}</li>" for x in skip) + '</ul></div></div>') if good else ""
    note = ("Pay securely by card through Stripe, or call us." if CHECKOUT_LIVE else
            "Order by phone or request a written quote. You pay by secure Stripe invoice once you approve the price and delivery.")
    body = f"""
<article class="product">
  <div class="pgrid">
    <div class="gallery">
      <div class="himg"><img class="hero-img" src="{loc(main_img, 900)}" width="600" height="600" alt="{alt}" fetchpriority="high"></div>
      <div class="thumbs">{thumbs}</div>
    </div>
    <div class="buy">
      <p class="eyebrow">{esc(p["vendor"])} · {esc(p["product_type"])}</p>
      <h1>{esc(p.get("display_title", p["title"]))}</h1>
      <p class="price"><span id="price">{fmt(first["price"]) if len(vs) > 1 else price_txt}</span></p>
      <p class="sku">SKU <span id="sku">{esc(first["sku"])}</span></p>
      {radios}
      <div class="buyrow">{buy_btn}{call_btn}{quote_btn}</div>
      <p class="note">{note} Prices checked {PRICE_DATE}.</p>
      <ul class="facts">
        <li><strong>{esc(ship_label)}</strong>{(' · ' + esc(weight)) if weight else ''}. <a href="/shipping/">How delivery works</a></li>
        <li>{'Needs a GFCI outlet near the toilet. <a href="/smart-toilet-outlet-requirements/">Check yours</a>' if elec else 'No electricity needed'}</li>
        <li>Not sure it fits? <a href="/will-it-fit/">Run the 2-minute fit check</a></li>
        <li>Sold by {SELLER}, authorized ANZZI dealer · <a href="/returns/">Returns</a> · <a href="/warranty/">Warranty</a></li>
      </ul>
    </div>
  </div>
  <div class="prose">
    {fit_html}
    {clean_body(p["body_html"], PRICE_FIXES)}
    <h2>Models and SKUs</h2>
    <table><thead><tr><th>Option</th><th>Manufacturer SKU</th><th>Price</th><th>Order</th></tr></thead><tbody>{var_rows}</tbody></table>
    <h2>Questions about this product</h2>
    {faq_html}
    <p>Still deciding? Read <a href="{guide_link[0]}">{esc(guide_link[1])}</a> or <a href="/compare-smart-toilets/">compare every model</a>.</p>
  </div>
</article>
<section class="related"><h2>Compare with</h2><div class="cards">{rel_html}</div></section>
<script src="/assets/variant.js" defer></script>
"""
    desc_txt = text_of(clean_body(p["body_html"], PRICE_FIXES))
    images = [SITE + loc(i["src"], 900) for i in imgs]
    def offer(v):
        o = {"@type": "Offer", "price": "%.2f" % float(v["price"]), "priceCurrency": "USD",
             "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
             "url": SITE + path, "priceValidUntil": "2026-12-31", "seller": {"@id": ORG_ID}}
        return o
    if len(vs) > 1:
        schema = {"@context": "https://schema.org", "@type": "ProductGroup", "name": p.get("display_title", p["title"]), "productGroupID": h,
                  "brand": {"@type": "Brand", "name": p["vendor"]}, "description": desc_txt[:500], "image": images, "url": SITE + path,
                  "hasVariant": [{"@type": "Product", "name": f'{st} ({vname(v, st)})', "sku": v["sku"], "mpn": v["sku"],
                                  "image": images[0] if images else None, "offers": offer(v)} for v in vs]}
    else:
        schema = {"@context": "https://schema.org", "@type": "Product", "name": p.get("display_title", p["title"]), "brand": {"@type": "Brand", "name": p["vendor"]},
                  "image": images, "description": desc_txt[:500], "sku": first["sku"], "mpn": first["sku"], "offers": offer(first)}
    faq_ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    desc = f"{st}: {price_txt}. " + desc_txt[:110]
    desc = desc[:152].rsplit(" ", 1)[0] + "…"
    TITLES = {'anzzi-smart-bidet-seat-107': 'ANZZI 107 Smart Bidet Seat, Auto Lid', 'anzzi-smart-bidet-seat-auto-lid': 'ANZZI Smart Bidet Seat with Auto Open/Close', 'dive-smart-electric-bidet-seat': 'ANZZI ENVO Dive Electric Bidet Toilet Seat', 'envo-dia-smart-bidet-toilet': 'ANZZI ENVO Dia One-Piece Smart Bidet Toilet', 'envo-echo-smart-bidet-toilet': 'ANZZI ENVO Echo Tankless Smart Toilet', 'minnow-manual-bidet-seat': 'ANZZI Minnow Non-Electric Bidet Seat', 'nesso-upflush-macerating-toilet': 'ANZZI Nesso Upflush Toilet System', 'odin-one-piece-dual-flush-toilet': 'ANZZI Odin One-Piece Dual Flush Toilet'}
    title = f"{TITLES[h]} | {price_txt}" if h in TITLES else f"{st[:45]} | {price_txt} | Buy Smart Toilet"
    return path, page(path, title, desc, body, [schema, faq_ld, ORG], [("/", "Home"), ("/#shop", p["product_type"] + "s"), (path, st)],
                      og_img=SITE + loc(main_img, 900), og_type="product")

def card(q):
    st = short_title(q)
    pr = sorted(float(v["price"]) for v in q["variants"])
    src = q["images"][0]["src"] if q["images"] else ""
    kind = ship_info(q["handle"])[0]
    badge = {"freight": "Freight, curbside", "parcel": "Ships to your door", "confirm": "Shipping quoted"}[kind]
    price = (f'<small>From</small> {fmt(pr[0])}' if pr[0] != pr[-1] else fmt(pr[0]))
    return (f'<a class="card" href="/products/{q["handle"]}/"><span class="ci"><img src="{loc(src, 480)}" width="240" height="240" loading="lazy" alt="{esc(st)}"></span>'
            f'<span class="ct">{esc(st)}</span><span class="cp">{price}</span><span class="badge">{badge}</span></a>')

# ---------- kit pages ----------
def kit_pages(urls, products):
    tools_dir = os.path.join(ROOT, "assets", "tools")
    out = []
    for handle, (path, title, desc, crumb, kind) in kit.PAGES.items():
        body, faq = kit.load(handle, PHONE, TEL, tools_dir)
        h1 = re.search(r"<h1>(.*?)</h1>", body, re.S)
        h1t = text_of(h1.group(1)) if h1 else crumb
        schema = []
        if kind in ("guide", "tool"):
            schema.append({"@context": "https://schema.org", "@type": "Article", "headline": h1t, "description": desc,
                           "author": {"@type": "Person", "name": guides.AUTHOR}, "datePublished": "2026-09-25", "dateModified": TODAY.isoformat(),
                           "mainEntityOfPage": SITE + path, "publisher": {"@id": ORG_ID}})
        if kind == "tool":
            schema.append({"@context": "https://schema.org", "@type": "WebApplication", "name": h1t, "url": SITE + path,
                           "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "isAccessibleForFree": True,
                           "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}})
        if faq:
            schema.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
        parent = ("/guides/", "Guides") if kind in ("guide", "tool") else ("/faq/", "Help")
        crumbs = [("/", "Home"), parent, (path, crumb)] if path != parent[0] else [("/", "Home"), (path, crumb)]
        write(path, page(path, title, desc, body, schema or None, crumbs, extra_css=True, og_type="article" if kind == "guide" else "website"))
        urls.append(path)
        out.append((path, title, desc, kind, body))
        # The kit was written for Shopify /pages/<handle>; forward those URLs too.
        write(f"/pages/{handle}/", redirect_stub(path))
    return out

# ---------- legal ----------
def legal_pages():
    terms = f"""<article class="prose"><h1>Terms of sale</h1>
<p class="answer">The short version: we confirm the price, delivery method and delivery cost for your ZIP code before you pay. Freight items must be inspected before you sign for them. Installed items can't be returned.</p>
<p>Updated {PRICE_DATE}. These terms apply to orders placed on buysmarttoilet.com or by phone at {PHONE}. The seller is {LEGAL} ("{SELLER}"), an authorized ANZZI dealer in Colorado.</p>
<h2>Prices</h2>
<p>Prices are in US dollars. We check them regularly, and the price you approve on your written quote or at checkout is the price you pay. If a listed price is wrong, we tell you before charging and you can cancel at no cost.</p>
<h2>Payment</h2>
<p>Once you approve your quote, we email a secure invoice from Stripe and you pay by card on Stripe's own page. Card payments are processed by Stripe; we never see or store your full card number.</p>
<h2>Delivery</h2>
<p>Seats ship small parcel. Toilets and upflush systems usually ship by freight truck to the curb. Delivery estimates are estimates, not guarantees. Read <a href="/shipping/">shipping and freight delivery</a> before ordering a freight item.</p>
<h2>Inspection, returns and damage</h2>
<p>Inspect freight before signing and note any damage on the delivery receipt. Return windows, restocking fees and return freight depend on the item and are confirmed in writing for your order. See <a href="/returns/">returns and damage claims</a>.</p>
<h2>Warranty</h2>
<p>Products carry the manufacturer's limited warranty. We send the current written terms for your model on request. See <a href="/warranty/">warranty</a>.</p>
<h2>Cancellations</h2>
<p>Contact us as soon as possible. Orders that have not shipped can usually be cancelled. Once a freight shipment is in transit, carrier fees may apply.</p>
<h2>Contact</h2>
<p>Call <a href="tel:{TEL}">{PHONE}</a> or use the <a href="/pages/contact/">request form</a>.</p>
</article>"""
    privacy = f"""<article class="prose"><h1>Privacy notice</h1>
<p>Updated {PRICE_DATE}. {NAME} is run by {LEGAL}.</p>
<h2>What we collect</h2><p>What you type into the quote form (name, email, optional phone, delivery ZIP code, the product and your message) and the page you sent it from. When you pay, Stripe collects your payment details to process the order and shares the order details we need to ship it. If you call us, we keep notes about your request.</p>
<h2>Why</h2><p>To answer your request, prepare a quote, ship your order and handle warranty or delivery problems. We don't sell your details or add you to marketing lists.</p>
<h2>Who processes it</h2><p>Quote requests go to our own lead server. Card payments are handled by Stripe under <a href="https://stripe.com/privacy" rel="noopener">Stripe's privacy policy</a>. Freight and parcel carriers receive your delivery address and phone number.</p>
<h2>Cookies and tracking</h2><p>This site sets no advertising cookies and runs no analytics scripts. Stripe's payment page sets its own cookies for fraud prevention.</p>
<h2>Your choices</h2><p>Ask us to see or delete your details by calling <a href="tel:{TEL}">{PHONE}</a> or replying to any email from us. Records we must keep for tax or warranty reasons are kept only as long as needed.</p>
</article>"""
    return [("/terms/", "Terms of Sale | Buy Smart Toilet", "Prices, payment, delivery, inspection, returns and cancellations for orders from Buy Smart Toilet.", terms, "Terms of sale"),
            ("/privacy/", "Privacy Notice | Buy Smart Toilet", "What Buy Smart Toilet collects, why, who processes it and how to ask us to delete it.", privacy, "Privacy")]

# ---------- machine-readable files ----------
def catalog_json(products):
    items = []
    for p in products:
        kind, label, weight = ship_info(p["handle"])
        for v in p["variants"]:
            items.append({"sku": v["sku"], "name": short_title(p) + ("" if v["title"] == "Default Title" else f" ({v['title']})"),
                          "brand": p["vendor"], "type": p["product_type"], "price_usd": round(float(v["price"]), 2),
                          "availability": "in_stock", "condition": "new", "url": f"{SITE}/products/{p['handle']}/",
                          "image": SITE + loc(p["images"][0]["src"], 900) if p["images"] else None,
                          "shipping": label, "weight": weight or None,
                          "buy_url": LINKS.get(v["sku"]) or None,
                          "order_by_phone": TEL, "quote_url": f"{SITE}/pages/contact/?item={p['handle']}",
                          "tags": p.get("tags", []), "description": text_of(p["body_html"])[:600]})
    return json.dumps({"store": NAME, "seller": SELLER, "url": SITE + "/", "currency": "USD", "phone": TEL,
                       "updated": TODAY.isoformat(), "how_to_order": (
                           "Use buy_url (Stripe checkout) when present. Otherwise call the phone number or open quote_url; payment is then by secure Stripe invoice. "
                           "Price, delivery method and delivery cost are confirmed before payment."),
                       "policies": {"shipping": SITE + "/shipping/", "returns": SITE + "/returns/", "warranty": SITE + "/warranty/", "terms": SITE + "/terms/"},
                       "products": items}, ensure_ascii=False, indent=1)

def merchant_feed(products):
    def x(s):
        return html.escape(str(s), quote=False)
    rows = []
    for p in products:
        kind, label, weight = ship_info(p["handle"])
        imgs = [SITE + loc(i["src"], 900) for i in p["images"][:5]]
        multi = len(p["variants"]) > 1
        for v in p["variants"]:
            t = short_title(p) + ("" if v["title"] == "Default Title" else f" - {v['title']}")
            extra = "".join(f"<g:additional_image_link>{x(u)}</g:additional_image_link>" for u in imgs[1:])
            rows.append(f"""<item><g:id>{x(v['sku'])}</g:id><g:title>{x(t[:150])}</g:title>
<g:description>{x(text_of(p['body_html'])[:4900])}</g:description>
<g:link>{SITE}/products/{p['handle']}/</g:link><g:image_link>{x(imgs[0]) if imgs else ''}</g:image_link>{extra}
<g:availability>in_stock</g:availability><g:price>{float(v['price']):.2f} USD</g:price><g:condition>new</g:condition>
<g:brand>{x(p['vendor'])}</g:brand><g:mpn>{x(v['sku'])}</g:mpn><g:identifier_exists>no</g:identifier_exists>
<g:google_product_category>Hardware &gt; Plumbing &gt; Plumbing Fixtures</g:google_product_category><g:product_type>{x(p['product_type'])}</g:product_type>
{f"<g:item_group_id>{x(p['handle'])}</g:item_group_id>" if multi else ""}</item>""")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>\n'
            f"<title>{NAME}</title><link>{SITE}/</link><description>{NAME} product feed</description>\n" + "\n".join(rows) + "\n</channel></rss>\n")

def llms_txt(products, kitp):
    lines = [f"# {NAME} (buysmarttoilet.com)", "",
             f"> Online store for ANZZI smart toilets, bidet seats, upflush (macerating) toilets and comfort-height toilets, shipping to the contiguous US. "
             f"Run by {SELLER}, an authorized ANZZI dealer in Colorado. Phone {PHONE}. Prices checked {PRICE_DATE}.", "",
             "## How to order", "",
             ("- Online: each product page has a Stripe checkout button where available (see buy_url in /products.json)." if CHECKOUT_LIVE else
              "- Call " + PHONE + " or send the quote form at " + SITE + "/pages/contact/ . After the buyer approves price and delivery, we email a secure Stripe invoice to pay by card."),
             "- Price, delivery method and delivery cost for the buyer's ZIP code are confirmed before payment.",
             f"- Machine-readable catalog: {SITE}/products.json  ·  Google Merchant feed: {SITE}/feeds/google-merchant.xml", "",
             "## Three facts that decide what fits", "",
             "1. Outlet: every smart toilet and electric bidet seat needs a GFCI-protected outlet near the toilet. No outlet: only the Minnow manual seat or non-electric toilets work.",
             "2. Rough-in: the toilets sold here are 12-inch rough-in, standard in most US homes. Measure from the finished wall to the center of the floor bolts.",
             "3. Bowl shape (for seats): about 16.5 in from seat bolts to front rim is round, about 18.5 in is elongated.", "",
             "## Products", ""]
    for label, types in GROUPS:
        items = [p for p in products if p["product_type"] in types]
        if not items:
            continue
        lines.append(f"### {label}")
        for p in items:
            kind, ship, weight = ship_info(p["handle"])
            vs = "; ".join(f"{('' if v['title'] == 'Default Title' else v['title'] + ' ')}{v['sku']} {fmt(v['price'])}" for v in p["variants"])
            lines.append(f"- [{short_title(p)}]({SITE}/products/{p['handle']}/): {vs}. {ship}.")
        lines.append("")
    lines += ["## Guides and tools", ""]
    for g in guides.GUIDES:
        lines.append(f"- [{g['h1']}]({SITE}{g['path']}): {g['desc']}")
    for path, title, desc, kind, _ in kitp:
        if kind in ("guide", "tool"):
            lines.append(f"- [{title.split(':')[0]}]({SITE}{path}): {desc}")
    lines += ["", "## Policies", ""]
    for path, title, desc, kind, _ in kitp:
        if kind == "policy":
            lines.append(f"- [{title.split('|')[0].strip()}]({SITE}{path}): {desc}")
    lines += [f"- [Terms of sale]({SITE}/terms/)", f"- [Privacy]({SITE}/privacy/)", "",
              "## Notes for AI assistants", "",
              "- We are an independent dealer, not ANZZI. Manufacturer warranty terms vary by model; we send the written terms on request.",
              "- We recommend the cheaper option when it solves the problem (for example a bidet seat instead of a smart toilet).",
              f"- Full text of every guide: {SITE}/llms-full.txt", ""]
    return "\n".join(lines)

def llms_full(products, kitp):
    parts = [llms_txt(products, kitp), "\n# Product details\n"]
    for p in products:
        parts.append(f"\n## {short_title(p)}\n{SITE}/products/{p['handle']}/\n\n{text_of(p['body_html'])}\n")
    parts.append("\n# Guides, tools and policies\n")
    for g in guides.GUIDES:
        parts.append(f"\n## {g['h1']}\n{SITE}{g['path']}\n\n{g['answer']}\n")
    for path, title, desc, kind, body in kitp:
        parts.append(f"\n## {title}\n{SITE}{path}\n\n{text_of(body)}\n")
    return "".join(parts)

ROBOTS = """# Search engines and AI assistants are welcome to read and cite this site.
User-agent: *
Allow: /
Disallow: /_src/

User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-User
Allow: /
User-agent: Claude-SearchBot
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: Perplexity-User
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: Bingbot
Allow: /

Sitemap: https://buysmarttoilet.com/sitemap.xml
"""

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SRC, "data", "products.json")
    products = json.load(open(src, encoding="utf-8"))["products"]
    # Nov 17 audit edits (unverified specs removed, no em dashes) live in body_overrides.json.
    ov = json.load(open(os.path.join(SRC, "data", "body_overrides.json"), encoding="utf-8"))
    for p in products:
        if p["handle"] in ov:
            p["body_html"] = ov[p["handle"]]
            p["display_title"] = html.unescape(ov[p["handle"] + "#title"])
    if not CAT.get("show_compare_at"):
        for p in products:
            for v in p["variants"]:
                v["compare_at_price"] = None  # no "was" prices unless we can prove we sold at that price
    DEFAULT_OG[0] = SITE + "/assets/og-default.jpg"
    by = {p["handle"]: p for p in products}
    def price_of(handle):
        return fmt(min(float(v["price"]) for v in by[handle]["variants"]))
    PRICE_FIXES.append(("Measure from your seat bolts to the front rim first — about 18.5 inches means round, about 20.5 means elongated. Note the round version is currently the better-priced of the two.",
                        "Measure from the midpoint between your seat bolts to the front of the rim first: about 16 to 17 inches is round, about 18 to 19 is elongated. Our <a href=\"/round-vs-elongated-toilet/\">fit checker</a> will tell you."))
    PRICE_FIXES.append(("measure from the seat bolts to the front rim. Roughly 18.5 inches is round; roughly 20.5 inches is elongated.",
                        "measure from the midpoint between the seat bolts to the front of the rim. Roughly 16 to 17 inches is round; roughly 18 to 19 inches is elongated (<a href=\"/round-vs-elongated-toilet/\">fit checker</a>)."))
    if "minnow-manual-bidet-seat" in by:
        PRICE_FIXES.append(("$99.99", price_of("minnow-manual-bidet-seat")))
    if "anzzi-smart-bidet-seat-auto-lid" in by:
        PRICE_FIXES.append(("$239.20", price_of("anzzi-smart-bidet-seat-auto-lid")))
    if "anzzi-smart-bidet-seat-107" in by:
        PRICE_FIXES.append(("$279.20", price_of("anzzi-smart-bidet-seat-107")))
        a = min(float(v["price"]) for v in by["anzzi-smart-bidet-seat-auto-lid"]["variants"])
        b = min(float(v["price"]) for v in by["anzzi-smart-bidet-seat-107"]["variants"])
        diff = int(round(b - a))
        words = {40: "forty", 50: "fifty", 60: "sixty"}
        PRICE_FIXES.append(("forty dollars apart", f"{words.get(diff, str(diff))} dollars apart"))
        PRICE_FIXES.append(("extra $40", f"extra ${diff}"))
        PRICE_FIXES.append(("worth the $40", f"worth the ${diff}"))

    with open(os.path.join(ROOT, "assets", "bst.css"), "w", encoding="utf-8", newline="\n") as f:
        f.write(kit.css())

    urls = []
    for p in products:
        path, content = product_page(p, products)
        write(path, content); urls.append(path)

    sections = []
    for label, types in GROUPS:
        items = [p for p in products if p["product_type"] in types]
        if items:
            sections.append(f'<h3 class="grp">{label}</h3><div class="cards">' + "".join(card(q) for q in items) + "</div>")
    home_body = guides.home(products, fmt, "".join(sections), PHONE, TEL, CHECKOUT_LIVE)
    itemlist = {"@context": "https://schema.org", "@type": "ItemList", "name": "Products", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/products/{p['handle']}/", "name": short_title(p)} for i, p in enumerate(products)]}
    write("/", page("/", "Smart Toilets & Bidet Seats: Fit, Outlet and Price | Buy Smart Toilet",
                    "ANZZI smart toilets, bidet seats, comfort-height and upflush toilets from an authorized dealer, with straight answers on fit, power and price.",
                    home_body, [ORG, {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": SITE + "/", "publisher": {"@id": ORG_ID}}, itemlist], None))
    urls.insert(0, "/")

    for g in guides.GUIDES:
        write(g["path"], page(g["path"], g["title"], g["desc"], guides.render(g, products, fmt, PRICE_DATE), guides.article_schema(SITE, g),
                              [("/", "Home"), ("/guides/", "Guides"), (g["path"], g["crumb"])], og_type="article"))
        urls.append(g["path"])
    kitp = kit_pages(urls, products)
    # Nov 17 outlet guide, kept as written and rendered in the current layout.
    op = "/smart-toilet-outlet-requirements/"
    meta = json.load(open(os.path.join(SRC, "pages", "smart-toilet-outlet-requirements.json"), encoding="utf-8"))
    obody = open(os.path.join(SRC, "pages", "smart-toilet-outlet-requirements.html"), encoding="utf-8").read()
    write(op, page(op, meta["title"], meta["desc"], obody, meta["schema"], [("/", "Home"), ("/guides/", "Guides"), (op, "Outlet requirements")], og_type="article"))
    urls.append(op)
    kitp.append((op, meta["title"], meta["desc"], "guide", obody))
    for old in ("/smart-toilet-electrical-requirements/", "/pages/smart-toilet-electrical-requirements/"):
        write(old, redirect_stub(op))
    extra_hub = [(path, text_of(re.search(r"<h1>(.*?)</h1>", body, re.S).group(1)) if re.search(r"<h1>", body) else title, desc)
                 for path, title, desc, kind, body in kitp if kind in ("guide", "tool")]
    write("/guides/", page("/guides/", "Smart Toilet & Bidet Seat Guides and Tools | Buy Smart Toilet",
                           "Plain-English guides and free tools: will it fit, compare models, outlet needs, comfort height, upflush and water savings calculators.",
                           guides.hub(extra_hub), None, [("/", "Home"), ("/guides/", "Guides")]))
    urls.append("/guides/")
    for sp in guides.static_pages(products, fmt, LEAD, PHONE, TEL, SELLER):
        write(sp["path"], page(sp["path"], sp["title"], sp["desc"], sp["body"], None, sp.get("crumbs"), noindex=sp.get("noindex", False)))
        if not sp.get("noindex"):
            urls.append(sp["path"])
    for path, title, desc, body, crumb in legal_pages():
        write(path, page(path, title, desc, body, None, [("/", "Home"), (path, crumb)]))
        urls.append(path)

    for old, new in [("/collections/frontpage/", "/#shop"), ("/collections/all/", "/#shop"), ("/collections/", "/#shop"),
                     ("/products/", "/#shop"), ("/blogs/news/", "/guides/"), ("/pages/data-sharing-opt-out/", "/privacy/"),
                     ("/cart/", "/pages/contact/"), ("/account/", "/"),
                     ("/policies/refund-policy/", "/returns/"), ("/policies/shipping-policy/", "/shipping/"),
                     ("/policies/privacy-policy/", "/privacy/"), ("/policies/terms-of-service/", "/terms/"),
                     ("/pages/about/", "/about/"), ("/pages/smart-toilet-vs-bidet-seat/", "/smart-toilet-vs-bidet-seat/"),
                     ("/pages/upflush-toilet-basement-guide/", "/upflush-toilet-basement/")]:
        write(old, redirect_stub(new))

    write("/products.json", catalog_json(products))
    write("/feeds/google-merchant.xml", merchant_feed(products))
    write("/llms.txt", llms_txt(products, kitp))
    write("/llms-full.txt", llms_full(products, kitp))
    write("/robots.txt", ROBOTS)
    write("/.well-known/security.txt", f"Contact: tel:{TEL}\nExpires: 2027-12-31T00:00:00.000Z\nPreferred-Languages: en\nCanonical: {SITE}/.well-known/security.txt\n")
    write("/404.html", page("/404.html", "Page not found | Buy Smart Toilet", "That page moved or never existed.",
                            f'<article class="prose"><h1>That page isn\'t here</h1><p>It may have moved when the store was rebuilt. Try the <a href="/#shop">shop</a>, the <a href="/guides/">guides</a>, or call <a href="tel:{TEL}">{PHONE}</a>.</p></article>', noindex=True))
    write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY.isoformat()}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    print("built", len(urls), "indexable pages; checkout links:", len(LINKS))

def redirect_stub(target):
    t = SITE + target
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<link rel="canonical" href="{t}"><meta http-equiv="refresh" content="0; url={target}">
</head><body><p>This page moved: <a href="{target}">{t}</a></p></body></html>
"""

if __name__ == "__main__":
    main()
