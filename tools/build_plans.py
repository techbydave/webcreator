"""Prices live here. Run:  python3 tools/build_plans.py
- sets the plan and add-on prices on every page (and in llms.txt and the currency switcher),
- builds plans/index.html, the full pricing page,
- keeps the homepage plan cards, and swaps the long plan table on About and the industry pages
  for a short band that links to /plans/."""
import json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
ARR = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'

# USD price, and the Canadian price shown to visitors in Canada (rounded by hand, not converted live).
P = {
  "starter": (590, 790), "business": (1490, 1990), "care": (59, 79),
  "launch": (249, 339), "reviews": (99, 139), "growth": (299, 399),
  "page": (75, 99), "logo": (149, 199), "rush": (250, 349),
}
OLD = {"starter": 349, "business": 899, "care": 39, "launch": 199, "reviews": 79, "growth": 249, "page": 40, "logo": 75, "rush": 150}
m = lambda k: f"${P[k][0]:,}"
ca = lambda k: f"CA${P[k][1]:,}"

PAGES = ["index.html", "about.html"] + sorted(str(p.name) for p in root.glob("websites-for-*.html"))

def prices(s):
    # plan cards, the industry hero card and the add-on row
    s = s.replace(f'<b>${OLD["starter"]}</b><small>one-time', f'<b>{m("starter")}</b><small>one-time')
    s = s.replace(f'<b>${OLD["business"]}</b><small>one-time', f'<b>{m("business")}</b><small>one-time')
    s = s.replace(f'<b>${OLD["care"]}</b><small>/ month', f'<b>{m("care")}</b><small>/ month')
    for name, k in [("Launch Content Kit", "launch"), ("Google review requests", "reviews"), ("Growth Bundle", "growth"), ("Extra page", "page"), ("Logo design", "logo")]:
        s = s.replace(f'{name} <b>${OLD[k]}</b>', f'{name} <b>{m(k)}</b>')
    s = s.replace(f'<b>+${OLD["rush"]}</b>', f'<b>+{m("rush")}</b>')
    # "from $349" anywhere (meta descriptions, the phone bar, copy)
    s = re.sub(r'([Ff]rom) \$349\b', lambda x: f'{x.group(1)} {m("starter")}', s)
    # the homepage cost answer (visible and in the structured data)
    s = s.replace(f'a Starter Website is ${OLD["starter"]} one-time and Business Online is ${OLD["business"]} one-time', f'a Starter Website is {m("starter")} one-time and Business Online is {m("business")} one-time')
    s = s.replace('a Starter Website is $349 (CA$479) one-time and Business Online is $899 (CA$1,249) one-time', f'a Starter Website is {m("starter")} ({ca("starter")}) one-time and Business Online is {m("business")} ({ca("business")}) one-time').replace('The optional Care Plan is $39 (CA$55) a month', f'The optional Care Plan is {m("care")} ({ca("care")}) a month')
    s = s.replace(f'The optional Care Plan is ${OLD["care"]} a month', f'The optional Care Plan is {m("care")} a month')
    # every "Plans" link goes to the pricing page
    s = s.replace('<li><a href="#plans">Plans</a></li>', '<li><a href="/plans/">Plans</a></li>').replace('<li><a href="index.html#plans">Plans</a></li>', '<li><a href="/plans/">Plans</a></li>')
    s = s.replace('<a href="#plans">Plans</a>', '<a href="/plans/">Plans</a>').replace('<a href="index.html#plans">Plans</a>', '<a href="/plans/">Plans</a>')
    s = s.replace('class="btn btn-ghost" href="#plans">See plans', 'class="btn btn-ghost" href="/plans/">See plans')
    s = s.replace("One person from the first call to launch day, and after it.", "One point of contact from the first call to launch day, and after it.")
    s = re.sub(r'v4\.css\?v=\d+', 'v4.css?v=4', s); s = re.sub(r'v4\.js\?v=\d+', 'v4.js?v=6', s)
    return s

PLANS_RE = re.compile(r'<section class="plans" id="plans">.*?</section>', re.S)
def band(industry=None):
    pick = f"Most {industry} choose Business Online." if industry else "Most clients choose Business Online."
    return f'''<section class="pband" id="plans"><div class="wrap"><div class="pbi rv">
  <div><span class="eyebrow" style="color:var(--s400)">Plans</span><p class="big">Fixed prices, from <b>{m("starter")}</b>.</p><p>{pick} Pay half to start and half when you're happy. <span class="curnote">Prices in USD.</span></p></div>
  <div class="pbl"><a class="btn btn-lunar" href="/plans/"><span class="t">See plans and pricing</span><span class="arr">{ARR}</span></a><a class="btn btn-ghost" href="#contact">Get a fixed quote {ARR}</a></div>
</div></div></section>'''

WHO = {"websites-for-restaurants.html": "restaurants", "websites-for-salons.html": "salons", "websites-for-counsellors.html": "counsellors", "websites-for-cleaning-services.html": "cleaning companies", "websites-for-contractors.html": "contractors"}

def homepage_plans(s):
    sec = PLANS_RE.search(s).group(0)
    new = re.sub(r'\s*<div class="addons">.*?</div>', '', sec, flags=re.S)
    new = new.replace('<p class="fine">Your domain and email account are billed to you at cost by the provider. You own everything.</p>',
        f'<p class="fine">Your domain and email account are billed to you at cost by the provider. You own everything.</p>\n  <p class="pmore"><a class="btn btn-ghost" href="/plans/">Compare every plan and add-on {ARR}</a></p>')
    return s.replace(sec, new)

for name in PAGES:
    f = root / name; s = prices(f.read_text())
    if name == "index.html": s = homepage_plans(s)
    elif PLANS_RE.search(s): s = PLANS_RE.sub(band(WHO.get(name)), s)
    f.write_text(s)

# ---- currency switcher: the Canadian prices are set by hand ----
js = root / "assets" / "v4.js"; t = js.read_text()
fixed = dict(re.findall(r"(\d+): (\d+)", re.search(r"const FIXED = \{ CAD: \{([^}]*)\}", t).group(1)))
for k, (usd, cad) in P.items(): fixed[str(usd)] = str(cad)
t = re.sub(r'const FIXED = \{ CAD: \{[^}]*\} \};', 'const FIXED = { CAD: { ' + ", ".join(f"{k}: {v}" for k, v in fixed.items()) + ' } };', t)
js.write_text(t)

# ---- llms.txt ----
l = root / "llms.txt"
if l.exists():
    t = l.read_text()
    t = re.sub(r'Starter Website: CA\$[\d,]+ \(US\$[\d,]+\)', f'Starter Website: {ca("starter")} (US{m("starter")})', t)
    t = re.sub(r'Business Online: CA\$[\d,]+ \(US\$[\d,]+\)', f'Business Online: {ca("business")} (US{m("business")})', t)
    t = re.sub(r'Care Plan: CA\$[\d,]+ \(US\$[\d,]+\)', f'Care Plan: {ca("care")} (US{m("care")})', t)
    if "/plans/" not in t: t = t.rstrip() + "\n- Full pricing: https://brassawning.com/plans/\n"
    l.write_text(t)

# ---- the pricing page, built inside the About page's frame ----
shell = (root / "about.html").read_text()
head_end = shell.index("<main>"); foot_start = shell.index('<section class="contact" id="contact">')
head, foot = shell[:head_end], shell[foot_start:]
TITLE = "Website Prices for Small Businesses in Toronto | Brass Awning"
DESC = f"Fixed website prices for Toronto small businesses: Starter Website {m('starter')}, Business Online {m('business')} with booking, dashboard and email, Care Plan {m('care')} a month. Pay half to start."
head = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", head)
head = re.sub(r'(<meta name="description" content=")[^"]*', lambda x: x.group(1) + DESC, head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda x: x.group(1) + DESC, head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda x: x.group(1) + TITLE, head)
head = head.replace("https://brassawning.com/about.html", "https://brassawning.com/plans/")
FAQ = [
  ("How much does a small business website cost in Toronto?", f"With Brass Awning, a Starter Website is {m('starter')} one-time and Business Online is {m('business')} one-time (in Canada, {ca('starter')} and {ca('business')}). Toronto agencies usually quote several thousand dollars for a small business site. You get a fixed price before any work starts."),
  ("Why do you cost less than an agency?", "We are a small studio, so there is no account manager or office to pay for. We build on reliable tools with generous free plans, so you are not paying for hosting or plugins every month, and we have built the same booking, dashboard and Google setup many times."),
  ("Are there monthly costs?", "Only what providers charge you directly: a domain (usually about $15 to $25 a year) and, if you want it, a business email account. Hosting is free. The Care Plan is optional."),
  ("How do payments work?", "Pay 50% to start and 50% when you are happy with the finished site. The price is fixed in writing and only changes if you ask for something new."),
  ("Can I start with Starter and upgrade later?", f"Yes. You pay the difference between the two plans, so moving from Starter to Business Online later costs {m('business')} minus what you already paid, at that time's prices."),
  ("What if I need more than 8 pages, online payments or something custom?", f"Tell us what you need and we will quote it before we start. Extra pages are {m('page')} each, and bigger features are priced on their own."),
  ("Do I own the website?", "Yes. The domain is registered in your name, and the site, content and designs are yours to keep, even if you stop the Care Plan."),
]
ld = {"@context": "https://schema.org", "@graph": [
  {"@type": "WebPage", "name": TITLE, "url": "https://brassawning.com/plans/", "description": DESC},
  {"@type": "Service", "name": "Small business website design", "provider": {"@type": "Organization", "name": "Brass Awning", "url": "https://brassawning.com/"}, "areaServed": "Toronto", "offers": [
    {"@type": "Offer", "name": "Starter Website", "price": str(P["starter"][0]), "priceCurrency": "USD"},
    {"@type": "Offer", "name": "Business Online", "price": str(P["business"][0]), "priceCurrency": "USD"},
    {"@type": "Offer", "name": "Care Plan", "price": str(P["care"][0]), "priceCurrency": "USD", "description": "Per month"}]},
  {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
  {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Brass Awning", "item": "https://brassawning.com/"}, {"@type": "ListItem", "position": 2, "name": "Plans and pricing", "item": "https://brassawning.com/plans/"}]}]}
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + '</script>', head, flags=re.S)

home_plans = PLANS_RE.search((root / "index.html").read_text()).group(0)
home_plans = re.sub(r'\s*<p class="pmore">.*?</p>', '', home_plans, flags=re.S).replace('<h2 class="rise" style="margin-top:12px">Simple prices.<br><span class="soft">No surprises.</span></h2>', '<h2 class="rise" style="margin-top:12px">Pick a plan.<br><span class="soft">Know the price today.</span></h2>')
home_plans = home_plans.replace('<p class="fine">', f'''<div class="addons"><a href="#contact" data-plan="Business Online + Launch Content Kit">Launch Content Kit <b>{m("launch")}</b></a><a href="#contact" data-plan="Business Online + Google review requests">Google review requests <b>{m("reviews")}</b></a><a href="#contact" data-plan="Business Online + Growth Bundle">Growth Bundle <b>{m("growth")}</b></a><span>Extra page <b>{m("page")}</b></span><span>Logo design <b>{m("logo")}</b></span><span>Rush, half the time <b>+{m("rush")}</b></span></div>
  <p class="fine">''', 1)

Y = '<span class="y" aria-label="Included">✓</span>'; N = '<span class="x" aria-label="Not included">–</span>'
rows = [("Pages", "Up to 5", "Up to 8"), ("Designed for phones first", Y, Y), ("Connected to your domain", Y, Y), ("Contact form that emails you", Y, Y),
        ("Google Business Profile set up", Y, Y), ("SEO basics and sitemap", Y, Y), ("Online booking you approve", N, Y), ("Business dashboard: email, bookings, visits", N, Y),
        ("Professional email (you@yourbusiness.com)", N, Y), ("Google Search Console and SEO tools", N, Y), ("Flyer and business card, print-ready", N, Y),
        ("Walkthrough call", N, "30 minutes"), ("Rounds of changes", "2", "3"), ("Live in about", "7 days", "14 days")]
table = "".join(f"<tr><th scope=\"row\">{a}</th><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)

ADD = [("Launch Content Kit", m("launch"), "Launch Reels, Instagram highlight covers and captions, so people hear your new site is live."),
       ("Google review requests", m("reviews"), "A simple link and message that ask happy customers for a Google review by text or email."),
       ("Growth Bundle", m("growth"), "The Launch Content Kit and Google review requests together, for less."),
       ("Extra page", m("page"), "Another page in the same design, like a gallery, a team page or a second location."),
       ("Logo design", m("logo"), "A simple, clean logo with versions for your site, profile picture and print."),
       ("Rush", "+" + m("rush"), "Your site in about half the usual time, when a launch date can't move.")]
addons = "".join(f'<div class="pc rv"><span class="n">{p}</span><h3>{t}</h3><p>{d}</p></div>' for t, p, d in ADD)
faqs = "".join(f'<div class="qi"><button type="button" aria-expanded="false" aria-controls="pq{i}"><span class="n">{i+1:02d}</span>{q}<i aria-hidden="true"></i></button><div class="a" id="pq{i}"><div><p>{a}</p></div></div></div>' for i, (q, a) in enumerate(FAQ))

main = f'''<main>
<section class="ihero phero" id="top"><div class="wrap">
  <div>
    <nav class="crumbs anim" aria-label="Breadcrumb"><a href="/">Brass Awning</a><span aria-hidden="true">›</span><span>Plans and pricing</span></nav>
    <h1 class="anim d1">Website prices for <span class="soft">small businesses in Toronto.</span></h1>
    <p class="lead anim d2">One fixed price for your website, booking, dashboard, Google profile and email, quoted the same day. Pay half to start and half when you're happy with the finished site.</p>
    <div class="ctas anim d3"><a class="btn btn-navy" href="#contact"><span class="t">Get a fixed quote</span><span class="arr">{ARR}</span></a><a class="btn btn-ghost" href="#compare">Compare plans {ARR}</a></div>
  </div>
  <div class="ivis anim d3" aria-label="Business Online package">
    <div class="photo"><img src="/images/v4/tpl-restaurant.jpg" alt="A restaurant website design" loading="eager"></div>
    <div class="phone"><img src="/images/v4/tpl-florist.jpg" alt="A florist website design on a phone" loading="eager"></div>
    <div class="pkg"><span class="k">Most popular · Business Online</span><div class="pr"><b>{m("business")}</b><small>one-time</small></div><ul><li>Website, up to 8 pages</li><li>Online booking you approve</li><li>Business dashboard</li><li>Google profile and pro email</li><li>Flyer and business card</li></ul><span class="live"><i></i>Live in about 14 days</span></div>
  </div>
</div></section>

{home_plans}

<section class="isec tight" id="compare"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Compare</span><h2 class="rise" style="margin-top:12px">What's in <span class="soft">each plan.</span></h2></div><p class="lead">Both are one-time prices. The Care Plan is optional and can be added to either.</p></div>
  <div class="cmpw rv"><table class="cmp"><caption class="sr">Starter Website and Business Online compared</caption><thead><tr><th scope="col"><span class="sr">Feature</span></th><th scope="col">Starter Website<b>{m("starter")}</b></th><th scope="col" class="hot">Business Online<b>{m("business")}</b></th></tr></thead><tbody>{table}</tbody></table></div>
</div></section>

<section class="isec tight" id="addons"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Add-ons</span><h2 class="rise" style="margin-top:12px">Add what you need, <span class="soft">when you need it.</span></h2></div><p class="lead">Each one is a fixed price, added to any plan.</p></div>
  <div class="pcards three">{addons}</div>
</div></section>

<section class="after isec tight" id="year"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Your first year</span><h2 class="rise" style="margin-top:12px">What you'll <span class="soft">actually pay.</span></h2></div><p class="lead">No hosting bills and no plugin subscriptions. These are the only costs.</p></div>
  <div class="agrid">
    <div class="acard rv"><ul class="steps"><li><em>{m("business")}</em><span>Business Online, once.</span></li><li><em>~$20</em><span>Your domain, per year, paid to the provider.</span></li><li><em>$0+</em><span>Business email, depending on the account you pick.</span></li><li><em>$0</em><span>Hosting.</span></li></ul><div><h3>Without a Care Plan</h3><p>You own the site and can ask for changes any time at a fixed price.</p></div></div>
    <div class="acard navy rv"><div class="bars" aria-hidden="true"><i style="--h:28"></i><i style="--h:40"></i><i style="--h:36"></i><i style="--h:55"></i><i style="--h:62"></i><i style="--h:78"></i><i style="--h:94"></i></div><div><h3>With the Care Plan, {m("care")} a month.</h3><p>We keep the site fast and safe, make small updates, post to your Google profile twice a month and send you a monthly report. Cancel any time.</p></div></div>
  </div>
</div></section>

<section class="statement"><div class="wrap"><p id="stmt">Toronto agencies often quote several thousand dollars for a small business site. We keep prices low by staying small, building on free and reliable tools, and doing the same things very well.</p></div></section>

<section class="faq" id="faq"><div class="wrap fqgrid">
  <div class="side"><span class="eyebrow">Pricing FAQ</span><h2 class="rise" style="margin-top:12px">Questions about <span class="soft">price.</span></h2><p class="lead">Ask us anything about cost and we'll answer within one business day.</p><a class="btn btn-navy" href="#contact"><span class="t">Ask a question</span><span class="arr">{ARR}</span></a></div>
  <div class="qs" id="qs">{faqs}</div>
</div></section>

'''
page = head + main + foot
page = page.replace('<li><a href="#top" aria-current="page">About</a>', '<li><a href="about.html">About</a>').replace('<li><a href="/plans/">Plans</a></li>', '<li><a href="#top" aria-current="page">Plans</a></li>')
# the page sits in /plans/, so its links and files need absolute paths
page = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:|data:)([^"]+)"', lambda x: f'{x.group(1)}="/{x.group(2)}"', page)
page = page.replace('<a href="/index.html">', '<a href="/">')
(root / "plans").mkdir(exist_ok=True)
(root / "plans" / "index.html").write_text(page)

sm = root / "sitemap.xml"
if sm.exists() and "brassawning.com/plans/" not in sm.read_text():
    t = sm.read_text().replace("</urlset>", "  <url><loc>https://brassawning.com/plans/</loc><changefreq>monthly</changefreq><priority>0.9</priority></url>\n</urlset>")
    sm.write_text(t)
print("done")
