"""Ports the Sep 2026 content kit (_src/kit/*.html, written for Shopify pages) into the static site.

Each kit page is cleaned for the static layout: Shopify /pages/ links are mapped to our paths,
breadcrumbs are dropped (the layout draws them), inline <script> blocks move to /assets/tools/*.js
and inline style attributes are removed (our CSP allows no inline code), and FAQ <details> blocks
are turned into FAQPage schema.
"""
import html, json, os, re

KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit")

# handle -> (new path, <title>, meta description, crumb, kind)
PAGES = {
    "smart-toilet-buying-guide": ("/smart-toilet-buying-guide/", "Smart Toilet Buying Guide 2026: What to Check Before You Buy",
        "What smart toilets actually do, what they cost, and the three things that cause returns: the outlet, the rough-in and freight delivery.",
        "Smart toilet buying guide", "guide"),
    "will-it-fit": ("/will-it-fit/", "Will a Smart Toilet Fit? Rough-In & Outlet Checker",
        "Answer four questions about your bathroom and see which smart toilets and bidet seats fit before you order. Free tool.",
        "Will it fit?", "tool"),
    "compare-smart-toilets": ("/compare-smart-toilets/", "Smart Toilet & Bidet Seat Comparison Chart: 10 Models",
        "Compare every smart toilet and bidet seat by heated seat, dryer, auto lid, outlet need, comfort height and shipping. Filterable chart.",
        "Compare models", "tool"),
    "comfort-height-accessible-toilets": ("/comfort-height-accessible-toilets/", "Comfort Height & Accessible Toilets: What Actually Helps",
        "Seat height, 800 lb capacity seats and why a bidet can preserve independence. Plain guidance from the accessible bath trade.",
        "Comfort height toilets", "guide"),
    "water-savings-calculator": ("/water-savings-calculator/", "Toilet Water Savings Calculator: Real Numbers",
        "Calculate what replacing an old toilet saves in gallons and dollars, with an honest payback estimate.",
        "Water savings calculator", "tool"),
    "upflush-calculator": ("/upflush-calculator/", "Upflush Toilet Distance Calculator: Will It Reach Your Stack?",
        "Enter your vertical rise and horizontal run and see whether a macerating toilet reaches your sewer stack. Free calculator.",
        "Upflush calculator", "tool"),
    "shipping": ("/shipping/", "Shipping & Freight Delivery: What Curbside Means | Buy Smart Toilet",
        "Bidet seats ship to your door. Smart toilets arrive by freight truck at the curb. What to expect and why you inspect before signing.",
        "Shipping", "policy"),
    "returns": ("/returns/", "Returns & Damage Claims | Buy Smart Toilet",
        "What happens if something arrives damaged, doesn't fit, or isn't what you wanted, and what to do at delivery to protect yourself.",
        "Returns", "policy"),
    "warranty": ("/warranty/", "Warranty: What's Covered and How to Claim | Buy Smart Toilet",
        "Manufacturer warranty coverage on the products we sell, common exclusions, and how to make a claim.",
        "Warranty", "policy"),
    "faq": ("/faq/", "Smart Toilet & Bidet Seat FAQ | Buy Smart Toilet",
        "Straight answers about outlets, rough-in, bowl shape, freight delivery, returns, warranty and ordering.",
        "FAQ", "policy"),
}

# Old Shopify page handles used inside the kit copy -> our paths.
LINKS = {h: v[0] for h, v in PAGES.items()}
LINKS.update({
    # The Nov 17 outlet guide (NEC citations) replaces the kit's electrical page.
    "smart-toilet-electrical-requirements": "/smart-toilet-outlet-requirements/",
    "smart-toilet-vs-bidet-seat": "/smart-toilet-vs-bidet-seat/",
    "upflush-toilet-basement-guide": "/upflush-toilet-basement/",
    "contact": "/pages/contact/",
    "about": "/about/",
})

# Wording fixes applied to the kit copy (old text, new text).
FIXES = [
    ("ANZZI's limited lifetime warranty", "ANZZI's limited manufacturer warranty"),
    ("limited lifetime warranty", "limited manufacturer warranty"),
    ('"limited lifetime" mean forever?', '"limited warranty" mean everything is covered?'),
    ('Does "limited lifetime" mean forever?', 'Does a "limited" warranty cover everything?'),
    ("ANZZI is the manufacturer; we are an authorized dealer.",
     "ANZZI is the manufacturer. Buy Smart Toilet is run by Aging Safely Baths, an authorized ANZZI dealer."),
    ("Confirm this at checkout or call us before ordering.", "Ask us before ordering and we confirm it in writing."),
    ("Check the product page and your cart for current terms.", "Delivery cost is quoted to your ZIP code before you pay."),
]

def _faq_from_details(body):
    out = []
    for q, a in re.findall(r"<details[^>]*>\s*<summary>(.*?)</summary>(.*?)</details>", body, re.S):
        qt = html.unescape(re.sub(r"<[^>]+>", "", q)).strip()
        at = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", a))).strip()
        if qt and at:
            out.append((qt, at))
    return out

def _strip_lou(body):
    # The kit referenced "Lou", a chat widget this static site does not ship.
    body = re.sub(r"<details><summary>Is Lou a real person\?</summary>.*?</details>\s*", "", body, flags=re.S)
    return body

def load(handle, phone_txt, phone_tel, tools_dir):
    raw = open(os.path.join(KIT, handle + ".html"), encoding="utf-8").read()
    raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S)
    raw = re.sub(r'<p class="bst-crumbs">.*?</p>\s*', "", raw, flags=re.S)
    raw = _strip_lou(raw)
    # Inline scripts -> external file (CSP: script-src 'self').
    scripts = re.findall(r"<script>(.*?)</script>", raw, re.S)
    raw = re.sub(r"<script>.*?</script>", "", raw, flags=re.S)
    js_tag = ""
    if scripts:
        js = "\n".join(scripts)
        js = js.replace('<span style="color:#5E7183;font-size:15px">', '<span class="bst-dim">')
        js = re.sub(r"<p style=\"[^\"]*\">", '<p class="bst-big">', js)
        js = re.sub(r"<div class=\"bst-note\" style=\"[^\"]*\">", '<div class="bst-note">', js)
        js = re.sub(r"<p style='[^']*'>", '<p class="bst-big">', js)
        js = re.sub(r"\s+style=\\?\"[^\"]*\\?\"", "", js)
        js = re.sub(r"/pages/([a-z0-9-]+)", lambda m: LINKS.get(m.group(1), "/pages/" + m.group(1) + "/").rstrip("/") + "/", js)
        js = re.sub(r"(/products/[a-z0-9-]+)(?=['\"])", r"\1/", js)
        os.makedirs(tools_dir, exist_ok=True)
        with open(os.path.join(tools_dir, handle + ".js"), "w", encoding="utf-8", newline="\n") as f:
            f.write("/* Ported from the Sep 2026 content kit. */\n" + js.strip() + "\n")
        js_tag = f'<script src="/assets/tools/{handle}.js" defer></script>'
    raw = re.sub(r'\s+style="[^"]*"', "", raw)
    raw = re.sub(r'href="/pages/([a-z0-9-]+)(#[^"]*)?"',
                 lambda m: 'href="%s%s"' % (LINKS.get(m.group(1), "/pages/%s/" % m.group(1)), m.group(2) or ""), raw)
    raw = re.sub(r'href="(/products/[a-z0-9-]+)"', r'href="\1/"', raw)
    raw = raw.replace("tel:18004818638", "tel:" + phone_tel).replace("1-800-481-8638", phone_txt)
    for old, new in FIXES:
        raw = raw.replace(old, new)
    raw = raw.replace(" &mdash; ", ", ").replace(" — ", ", ").replace("—", ", ")  # house style: no em dashes
    faq = _faq_from_details(raw)
    return raw.strip() + "\n" + js_tag, faq

def css():
    """The kit stylesheet, re-coloured to the site palette, without the Google Fonts link."""
    raw = open(os.path.join(KIT, "bst-styles.html"), encoding="utf-8").read()
    style = re.search(r"<style>(.*?)</style>", raw, re.S).group(1)
    for a, b in [("#0F7C8C", "#0A66D8"), ("#0B5F6C", "#0A1A2B"), ("#E6F4F6", "#EEF5FF"), ("#FBBF24", "#3DA5FF"),
                 ("#FEF6E0", "#F6F7F9"), ("#8A6100", "#0B0F14"), ("#2A1C00", "#0B0F14"), ("#10212B", "#0B0F14"),
                 ("#5E7183", "#5B6470"), ("#3B4A57", "#2B323B"), ("#0E7C4A", "#0A66D8"), ("#E6F6EE", "#EEF5FF"),
                 ("#F7FAFB", "#F6F7F9"), ("#DCE5EC", "#E6E9EE"), ("rgba(15,124,140", "rgba(10,102,216")]:
        style = style.replace(a, b).replace(a.lower(), b)
    style = style.replace("--h:'Space Grotesk',Outfit,-apple-system,sans-serif", "--h:inherit").replace(
        "--f:Inter,-apple-system,'Segoe UI',sans-serif", "--f:inherit")
    style = style.replace("font-family:'Space Grotesk',sans-serif;", "")
    style += ("\n.bst-dim{color:#4A5560;font-size:15px}.bst-big{font-size:22px;font-weight:700;color:#0B0F14;margin:14px 0}"
              "\n.bst h1,.bst h2,.bst h3,.bst h4{font-family:var(--hf);letter-spacing:0}"
              "\n.bst-hero{background:radial-gradient(ellipse 60% 90% at 85% 30%,rgba(61,165,255,.18),transparent 70%),#0B0F14;border:1px solid rgba(61,165,255,.3)}"
              "\n.bst-hero h1{color:#fff;font-weight:400}.bst-hero p{color:#D3D9DF}"
              "\n.bst-btn{border-radius:999px;letter-spacing:.08em;text-transform:uppercase}"
              "\n.bst-warn,.bst-res-warn{border-left-color:#0B0F14}\n")
    return style.strip() + "\n"
