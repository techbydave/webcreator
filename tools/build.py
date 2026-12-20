"""Builds the Brass Awning site: home, about, five industry pages and 404.

Run from the repo root:  python3 tools/build.py
Shared header, footer, services menu and quote drawer come from one place,
so every page stays the same. Content lives in this file and in
tools/industries.json (one entry per industry page).
"""
import json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"
V = "20261220b"  # bump to refresh cached CSS/JS
SITE = "https://brassawning.com"
EMAIL = "dave@techbydave.com"
IG = "https://www.instagram.com/webcreator.dave/"
e = lambda s: html.escape(s, quote=True)

IND = json.loads((TOOLS / "industries.json").read_text())
LD = json.loads((TOOLS / "ld.json").read_text())

# ---------------------------------------------------------------- icons
ARR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CHEV = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
BAG = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 8h14l-1.2 11.2a2 2 0 0 1-2 1.8H8.2a2 2 0 0 1-2-1.8z"/><path d="M9 8V6.5a3 3 0 0 1 6 0V8"/></svg>'
CLOSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>'
CHECK = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
# The logo: a little storefront under a scalloped awning.
MARK = ('<svg viewBox="0 0 28 28" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M2.5 5.5h23"/><path d="M4 9a3.33 3.33 0 0 0 6.67 0a3.33 3.33 0 0 0 6.66 0a3.33 3.33 0 0 0 6.67 0"/>'
        '<path d="M5 14v11.5M23 14v11.5M2.5 25.5h23"/><path d="M11.5 25.5v-6h5v6"/></svg>')

def btn(text, href, kind="brass", extra=""):
    return f'<a class="btn btn-{kind}" href="{href}"{extra}>{text}<span class="arr">{ARR}</span></a>'

def addbtn(key, off="Add to quote", on="Added to quote", cls="add"):
    return f'<button type="button" class="{cls}" data-add="{key}" aria-pressed="false" data-off="{e(off)}" data-on="{e(on)}"><span class="pl" aria-hidden="true"></span><span class="t">{e(off)}</span></button>'

# ---------------------------------------------------------------- data
SERVICES = [
    # id, name, what it is, what it does for you, where it comes from, quote key, wide?, dark?, viz
    ("website", "Website", "Modern, fast and built for phones first, showing everything you offer.",
     "Look as good online as your work does in person.", ("Starter $349", "or in Business Online"), "website", True, False, "site"),
    ("booking", "Online booking", "Clients pick a time on your site. You approve it in one tap and they get an email.",
     "Fill your calendar without the back-and-forth.", ("Business Online $899", "booking included"), "booking", True, True, "rows"),
    ("dashboard", "Business dashboard", "One private page on your phone or computer: email, booking requests, visits and downloads.",
     "Answer clients and confirm bookings in seconds.", ("Business Online $899", "dashboard included"), "dashboard", False, True, "bars"),
    ("google", "Google Business Profile", "Show up on Google Search and Maps with your hours, photos and contact details.",
     "Get found when people nearby search for what you do.", ("Every plan", "from $349"), "google", False, False, "map"),
    ("seo", "SEO tools", "Search-ready pages, Google Search Console, and a monthly look at what people search to find you.",
     "Know which searches bring customers in, and get more of them.", ("Basic in Starter", "full in Business Online"), "seo", False, False, "search"),
    ("email", "Professional email", "A branded address that works on your phone and inside your dashboard.",
     "Look established in every reply, not like a personal inbox.", ("Business Online $899", "email included"), "email", False, False, "mail"),
    ("print", "Flyers & business cards", "Print-ready designs in your brand, downloadable from your dashboard any time.",
     "Hand out cards that match your site and send people to it.", ("Business Online $899", "extra flyer $35"), "print", False, True, "print"),
    ("social", "Instagram launch kit", "Your first month done for you: 9 branded posts, 2 animated Reels, 5 highlight covers, captions and hashtags, all scheduled.",
     "Launch with a feed that looks busy from day one.", ("Add-on $199", "works with any plan"), "launch", False, False, "grid"),
]
VIZ = {
    "site": '<div class="v-site"><i class="b1"></i><i class="b2"></i><i class="b3"></i><i class="b4"></i><i class="b5"></i></div>',
    "rows": '<div class="v-rows"><div><i></i><span><b style="background:none;color:inherit;padding:0;font-size:.8rem">Grace M.</b><br>Wed 2:00 pm, in person</span><b>Approve</b></div><div><i></i><span><b style="background:none;color:inherit;padding:0;font-size:.8rem">Daniel O.</b><br>Fri 6:00 pm, video call</span><b>Approve</b></div><div><i></i><span><b style="background:none;color:inherit;padding:0;font-size:.8rem">Ama B.</b><br>Thu 11:00 am, in person</span><b class="ok">Approved</b></div></div>',
    "bars": '<div class="v-top"><span>Visits this week</span><b>412</b></div><div class="v-bars"><i style="height:38%"></i><i style="height:52%"></i><i style="height:44%"></i><i style="height:66%"></i><i style="height:58%"></i><i style="height:74%"></i><i style="height:92%"></i></div>',
    "map": '<div class="v-map"><span class="pin"></span><div class="card"><b>Your Business</b><em>Open</em> until 7 pm, 4.9 stars</div></div>',
    "search": '<div class="v-search"><div class="q">salon near me</div><ol><li><b>1</b>Competitor A</li><li class="mine"><b>2</b>Your business</li><li><b>3</b>Competitor B</li></ol></div>',
    "mail": '<div class="v-mail"><div class="h"><b>Inbox</b>you@yourbusiness.com</div><div class="m new"><b>Can I book for Thursday?</b>12 min ago</div><div class="m"><b>Question about your prices</b>1 hour ago</div></div>',
    "print": '<div class="v-print"><span class="fly"></span><span class="bc"></span></div>',
    "grid": '<div class="v-grid">' + "<i></i>" * 9 + "</div>",
}
IND_ORDER = [
    ("restaurants", "Restaurants & cafés", "phone-afro.jpg", "Real client", "A menu you update from your phone, a sold-out switch and Google hours that match."),
    ("salons", "Salons & barbers", "phone-salon.jpg", "Example design", "Services and prices up front, booking requests you approve in one tap."),
    ("counsellors", "Counsellors & therapists", "phone-ron.jpg", "Real client", "A calm site that feels safe to reach out to, with private consultation requests."),
    ("cleaning-services", "Cleaning services", "phone-clean.jpg", "Example design", "Quote requests online, a spot on Google Maps and flyers that match."),
    ("contractors", "Contractors & trades", "phone-contractor.jpg", "Example design", "Your best jobs on show, estimate requests online and a strong Google profile."),
]
SLIDES = [
    ("phone-ron.jpg", "RON Counselling", "Real client", "Real client site: RON Family Agape Counselling.", "websites-for-counsellors.html", "Counsellor websites", "Booking approved", "Thu 2:00 pm, in person"),
    ("phone-afro.jpg", "Afro Continental", "Real client", "Real client site: Afro Continental, Etobicoke.", "websites-for-restaurants.html", "Restaurant websites", "Oxtail marked sold out", "Back on the menu tomorrow"),
    ("phone-salon.jpg", "Bloom Studio", "Example design", "Example design for a salon.", "websites-for-salons.html", "Salon websites", "New booking request", "Sat 11:00 am, silk press"),
    ("phone-clean.jpg", "Spotless Co.", "Example design", "Example design for a cleaning company.", "websites-for-cleaning-services.html", "Cleaning websites", "Quote request", "3-bedroom deep clean"),
    ("phone-contractor.jpg", "Oakline Reno", "Example design", "Example design for a renovation company.", "websites-for-contractors.html", "Contractor websites", "Estimate request", "Kitchen, photos attached"),
]
FAQ = [
    ("Do I need to know anything about tech?", "No. I set everything up and show you how your dashboard works in a short call. If you can use email, you can use it."),
    ("What do I need to give you to start?", "Your business name, logo (or I can design one), the services you offer, your hours and contact details, and any photos you have. I'll send a short checklist."),
    ("Do I own my website?", "Yes. The domain is registered in your name, and the site, content and designs are yours."),
    ("I already have a website. Can you redesign it?", "Yes. I keep what works, move your content over, and make sure your Google listing points to the new site."),
    ("Are there monthly costs?", "Only what the providers charge you directly for your domain and email account. Hosting is free, and the Care Plan is optional."),
    ("How do appointments work?", "Clients pick a time on your website. You get the request in your dashboard and by email, then approve or decline it with one tap. They're emailed automatically."),
    ("How does the quote bag work?", "Tap Add to quote on anything you're interested in. The bag adds up an estimate, and when you send it, everything you picked goes into your quote request. Nothing is charged online: I reply with a fixed price first."),
    ("Do you work with businesses outside Toronto?", "Yes. Everything is done online, by video call and email."),
]

# ---------------------------------------------------------------- shared parts
def head(title, desc, path, ld=None, og_title=None):
    url = SITE + "/" + (path if path != "index.html" else "")
    lds = "".join(f'\n<script type="application/ld+json">{x}</script>' for x in (ld or []))
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{e(og_title or title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
<meta property="og:image" content="{SITE}/images/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:site_name" content="Brass Awning">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#18232F">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/BigShoulders-Bold.woff" as="font" type="font/woff" crossorigin>
<link rel="preload" href="assets/fonts/InstrumentSans-Regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="assets/site.css?v={V}">{lds}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
'''

def header(home):
    h = "" if home else "index.html"
    svc_links = "".join(f'<li><a href="{h}#svc-{s[0]}"><b>{e(s[1])}</b><small>{e(s[4][0])}</small></a></li>' for s in SERVICES)
    ind_links = "".join(f'<li><a href="websites-for-{k}.html"><b>{e(n)}</b><small>{e(t)}</small></a></li>' for k, n, _, t, _ in IND_ORDER)
    sheet_svcs = "".join(f'<li><a href="{h}#svc-{s[0]}">{e(s[1])}</a></li>' for s in SERVICES)
    sheet_inds = "".join(f'<li><a href="websites-for-{k}.html">{e(n)}</a></li>' for k, n, *_ in IND_ORDER)
    return f'''<header class="top">
  <a class="logo" href="index.html" aria-label="Brass Awning, home">{MARK}<span>Brass Awning</span></a>
  <nav class="nav" aria-label="Main">
    <button type="button" class="navbtn" id="mega-btn" aria-expanded="false" aria-controls="mega">Services {CHEV}</button>
    <a href="{h}#plans">Prices</a>
    <a href="{h}#work">Work</a>
    <a href="{h}#process">How it works</a>
    <a href="{h}#faq">FAQ</a>
    <a href="about.html">About</a>
  </nav>
  <label class="cur"><span class="sr">Currency</span><select></select></label>
  <button type="button" class="bag" id="bag-btn" data-bag aria-expanded="false" aria-controls="drawer" aria-label="Your quote">{BAG}<span class="n" aria-hidden="true">0</span></button>
  {btn("Free quote", h + "#contact")}
  <button type="button" class="menubtn" id="menu-btn" aria-expanded="false" aria-controls="sheet" aria-label="Open menu"><i></i></button>
</header>
<div class="mega" id="mega">
  <div><h2>By service</h2><ul class="svcs">{svc_links}</ul></div>
  <div><h2>By business</h2><ul>{ind_links}</ul></div>
  <div class="call"><div><h3>Not sure what you need?</h3><p>Book a free 15-minute call. You get a fixed price the same day.</p></div>{btn("Get a free quote", h + "#contact")}</div>
</div>
<div class="sheet" id="sheet">
  <ul class="big"><li><a href="{h}#services">Services</a></li><li><a href="{h}#plans">Prices</a></li><li><a href="{h}#work">Work</a></li><li><a href="{h}#process">How it works</a></li><li><a href="{h}#faq">FAQ</a></li><li><a href="about.html">About</a></li></ul>
  <h2>Services</h2><ul class="list">{sheet_svcs}</ul>
  <h2>Who it's for</h2><ul class="list">{sheet_inds}</ul>
  <h2>Currency</h2><label class="cur"><span class="sr">Currency</span><select></select></label>
  <div class="btns">{btn("Get a free quote", h + "#contact")}</div>
</div>
'''

def footer(home):
    h = "" if home else "index.html"
    return f'''<footer class="screen light foot">
  <div class="wrap">
    <div class="cols">
      <div class="intro"><h2>Got a question?</h2><p>Websites, booking dashboards and Google setup for small businesses in Toronto and beyond. Designed and built by Dave.</p><div class="btns">{btn("Email Dave", "mailto:" + EMAIL, "ink")}</div></div>
      <div><h3>Services</h3><ul><li><a href="{h}#services">What you get</a></li><li><a href="{h}#plans">Plans and prices</a></li><li><a href="{h}#addons">Add-ons</a></li><li><a href="{h}#process">How it works</a></li><li><a href="{h}#faq">Questions</a></li></ul></div>
      <div><h3>Who it's for</h3><ul>{"".join(f'<li><a href="websites-for-{k}.html">{e(n)}</a></li>' for k, n, *_ in IND_ORDER)}</ul></div>
      <div><h3>Studio</h3><ul><li><a href="about.html">About Dave</a></li><li><a href="{h}#work">Work</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><a href="{IG}" target="_blank" rel="noopener">Instagram</a></li><li><a href="https://techbydave.com" target="_blank" rel="noopener">TechByDave</a></li></ul></div>
    </div>
    <p class="word" aria-hidden="true"><span>Brass Awning</span></p>
    <div class="base"><span>© <span class="year">2026</span> Brass Awning, Toronto, Canada</span><span>Fixed prices. You own your domain, site and content.</span></div>
  </div>
</footer>
'''

def tail(home, mbar=True):
    h = "" if home else "index.html"
    send_href = "#contact" if home else "index.html#contact"
    bar = f'<nav class="mbar" aria-label="Quick links"><a class="g" href="{h}#plans">See prices</a><a class="b" href="{h}#contact">Free quote</a></nav>' if mbar else ""
    return f'''{bar}
<div class="scrim" id="scrim"></div>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-labelledby="q-title">
  <div class="dh"><h2 id="q-title">Your quote <span id="q-count"></span></h2><button type="button" class="x" data-close aria-label="Close your quote">{CLOSE}</button></div>
  <div class="body" id="q-body" aria-live="polite"></div>
  <div class="df"><div id="q-tot"></div><p class="fine">An estimate, not a bill. Nothing is charged online: you get a fixed price first and pay half to start.</p>
  <a class="btn btn-brass" id="q-send" href="{send_href}">Send my quote request<span class="arr">{ARR}</span></a></div>
</aside>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="assets/site.js?v={V}"></script>
</body>
</html>
'''

def faq_html(items):
    return '<div class="faq">' + "".join(f'<details><summary>{e(q)}<i aria-hidden="true"></i></summary><div class="a"><p>{e(a)}</p></div></details>' for q, a in items) + "</div>"

def ready_block(home):
    sign = '<button type="button" class="sign" id="sign" role="switch" aria-checked="false" aria-label="Open sign"><span class="knob"></span></button>'
    if not home:
        return f'''<section class="screen dark glow ready" aria-labelledby="ready-h">
  <div class="wrap">
    <h2 id="ready-h"><span class="sr">Ready to open?</span><span aria-hidden="true">Ready to</span><span class="ow"><span class="sr">o</span>{sign}<span aria-hidden="true">pen?</span></span></h2>
    <p class="lede">Tell me about your business. I'll reply within one business day with a fixed price and a timeline.</p>
    <div class="btns" style="justify-content:center;margin-top:28px">{btn("Get a free quote", "index.html#contact")}<a class="btn btn-ghost" href="mailto:{EMAIL}">{EMAIL}</a></div>
  </div>
</section>
'''
    plans = ["Business Online", "Starter Website", "Care Plan", "Restaurant setup (Business Online)", "Business Online + add-ons", "Not sure yet"]
    return f'''<section class="screen dark glow ready" id="contact" aria-labelledby="ready-h">
  <div class="wrap">
    <h2 id="ready-h"><span class="sr">Ready to open?</span><span aria-hidden="true">Ready to</span><span class="ow"><span class="sr">o</span>{sign}<span aria-hidden="true">pen?</span></span></h2>
    <p class="lede">Tell me a little about your business. I'll reply within one business day with a fixed price and a timeline.</p>
    <div class="formwrap">
      <div class="aside">
        <h3>What happens next</h3>
        <ul><li><span><b>Free 15-minute call</b>No pressure, no sales pitch.</span></li><li><span><b>Fixed quote the same day</b>The price won't change later.</span></li><li><span><b>Half now, half when happy</b>You approve the finished site first.</span></li><li><span><b>You own everything</b>Domain, site and content.</span></li></ul>
        <p class="mail">Rather email? <a class="link" href="mailto:{EMAIL}">{EMAIL}</a></p>
      </div>
      <form class="form" id="quote" novalidate>
        <label>Your name<input id="f-name" name="name" autocomplete="name" required></label>
        <label>Business name<input name="business" autocomplete="organization" required></label>
        <label class="full">What are you looking for?<select id="f-plan" name="plan">{"".join(f"<option>{e(p)}</option>" for p in plans)}</select></label>
        <div class="picked" id="picked" hidden></div>
        <label class="full">Tell me about your business<textarea name="message" placeholder="What you do, where you are, and what you'd like customers to be able to do online."></textarea></label>
        <div class="send"><button class="btn btn-ink" type="submit">Send my request<span class="arr">{ARR}</span></button><small>Free, with no obligation. Sending opens your email app with your details filled in.</small></div>
      </form>
    </div>
  </div>
</section>
'''

# ---------------------------------------------------------------- home
def home():
    slides_img = "".join(f'<img src="images/{s[0]}" alt="{e(s[1])} website on a phone" width="560" height="1195"{" fetchpriority=high" if i == 0 else " loading=lazy"}>' for i, s in enumerate(SLIDES))
    picks = "".join(f'<li><button type="button" aria-pressed="{str(i == 0).lower()}" data-cap="{e(s[3])}" data-href="{s[4]}" data-more="{e(s[5])}" data-chip="{e(s[6])}" data-chipsub="{e(s[7])}"><img src="images/{s[0]}" alt="" width="46" height="46" loading="lazy"><span><b>{e(s[1])}</b><small>{e(s[2])}</small></span></button></li>' for i, s in enumerate(SLIDES))
    dots = "".join("<i></i>" for _ in SLIDES)
    tiles = ""
    for sid, name, what, why, where, key, wide, dark, viz in SERVICES:
        off = "Add to quote"
        tiles += f'''<article class="tile{" w6" if wide else ""}{" dk" if dark else ""}" id="svc-{sid}">
  <div class="viz" aria-hidden="true">{VIZ[viz]}</div>
  <h3>{e(name)}</h3><p>{e(what)}</p><p class="for">{e(why)}</p>
  <div class="foot"><span class="where"><b>{e(where[0])}</b>{e(where[1])}</span>{addbtn(key, off)}</div>
</article>'''
    inds = "".join(f'''<a class="ind" href="websites-for-{k}.html"><div class="pic"><img src="images/{img}" alt="" width="560" height="1195" loading="lazy"><span>{tag}</span></div><div class="txt"><h3>{e(n)}</h3><p>{e(d)}</p><span class="go">See what you get {ARR}</span></div></a>''' for k, n, img, tag, d in IND_ORDER)
    plans = f'''<div class="plans">
  <article class="plan"><h3>Starter Website</h3><p class="for">For a new business that needs to look legit, fast.</p><div class="price"><b>$349</b><small>one-time</small></div>
    <ul><li>Up to 5 pages, mobile-friendly</li><li>Contact form that emails you</li><li>Google Business Profile set up</li><li>Basic SEO and sitemap</li><li>Connected to your domain</li><li>2 rounds of changes, about 7 days</li><li class="no"><span class="sr">Not included: </span>Business dashboard</li><li class="no"><span class="sr">Not included: </span>Flyers &amp; business cards</li></ul>{addbtn("starter", "Add Starter to quote", "Starter is in your quote")}</article>
  <article class="plan hot"><span class="badge">Most popular</span><h3>Business Online</h3><p class="for">The complete package: everything set up and connected.</p><div class="price"><b>$899</b><small>one-time</small></div>
    <ul><li>Everything in Starter, up to 8 pages</li><li>Business dashboard: email, bookings, visits, downloads</li><li>Online booking you approve</li><li>Professional email (you@yourbusiness.com)</li><li>SEO tools and Google Search Console</li><li>Flyer and business card, print-ready</li><li>30-minute walkthrough call</li><li>3 rounds of changes, about 14 days</li></ul>{addbtn("business", "Add Business Online to quote", "Business Online is in your quote")}</article>
  <article class="plan"><h3>Care Plan</h3><p class="for">Keep it fast, safe and growing after launch.</p><div class="price"><b>$39</b><small>a month</small></div>
    <ul><li>Hosting set up and monitored</li><li>Small updates, up to 1 hour a month</li><li>Monthly visits and Google report</li><li>2 Google profile posts a month</li><li>Dashboard kept up to date</li><li>Replies within 1 business day</li><li>Cancel any time</li></ul>{addbtn("care", "Add Care Plan to quote", "Care Plan is in your quote")}</article>
</div>'''
    addons = [("launch", "Launch Content Kit", "Your first month on Instagram, done for you: 9 branded posts, 2 animated Reels, 5 highlight covers, captions and hashtags, all scheduled.", "$199", "one-time", False),
              ("reviews", "Google review requests", "After each approved appointment, your client gets a friendly email with a one-tap link to review you on Google.", "$79", "one-time", False),
              ("reminders", "Appointment reminders", "An automatic email the day before every appointment, with the time and your address. Fewer no-shows.", "$79", "one-time", False),
              ("ai", "AI assistant", "A chat on your website that answers questions about your prices, hours and services, day and night, and points people to booking.", "$149", "one-time", False)]
    ext = "".join(f'<article class="ext{" dk" if dk else ""}"><h3>{e(n)}</h3><p>{e(d)}</p><div class="row"><b>{p}<small>{s}</small></b>{addbtn(k, "Add", "Added")}</div></article>' for k, n, d, p, s, dk in addons)
    smalls = "".join(f'<button type="button" class="pill" data-add="{k}" aria-pressed="false" data-off="" data-on="">{e(n)} <b>{p}</b></button>' for k, n, p in [("page", "Extra page", "$40"), ("logo", "Logo design", "$75"), ("flyer", "Extra flyer", "$35"), ("rush", "Rush, half the time", "+$150"), ("pay", "Online payments", "from $120")])
    steps = [("Free 15-minute call", "Tell me about your business and your customers. You get a fixed quote the same day.", "Day 1"),
             ("Homepage preview", "I design your homepage first, so you approve the look before the full build starts.", "Days 2 to 4"),
             ("Build and connect", "Website, dashboard, Google profile and email are built and linked together.", "Days 5 to 12"),
             ("Launch and walkthrough", "You go live on your domain, and I show you how to use your dashboard.", "Day 14")]
    steps_html = "".join(f'<li><span class="no" aria-hidden="true">{i}</span><div><h3>{e(t)}</h3><p>{e(d)}</p><span class="day">{e(day)}</span></div></li>' for i, (t, d, day) in enumerate(steps, 1))
    log = '''<svg viewBox="0 0 520 300" role="img" aria-label="A line climbing from the free call on day 1 to going live on day 14">
<defs><linearGradient id="lg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5B6F82" stop-opacity=".55"/><stop offset="1" stop-color="#5B6F82" stop-opacity="0"/></linearGradient>
<linearGradient id="ll" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#9DB0C1"/><stop offset="1" stop-color="#F2C46D"/></linearGradient></defs>
<path d="M10 268 L70 250 L120 214 L170 226 L230 176 L280 188 L340 120 L390 134 L450 62 L510 36 L510 300 L10 300Z" fill="url(#lg)"/>
<path d="M10 268 L70 250 L120 214 L170 226 L230 176 L280 188 L340 120 L390 134 L450 62 L510 36" fill="none" stroke="url(#ll)" stroke-width="3" stroke-linejoin="round"/>
<g font-family="Instrument Sans,system-ui,sans-serif" font-weight="700" font-size="13">
<g transform="translate(70 250)"><path d="M0 0V-46" stroke="#F5F0E6" stroke-width="2"/><path d="M0 -46h26l-6 8 6 8H0z" fill="#9DB0C1"/><text x="-8" y="-56" fill="#F5F0E6">Day 1</text></g>
<g transform="translate(230 176)"><path d="M0 0V-46" stroke="#F5F0E6" stroke-width="2"/><path d="M0 -46h26l-6 8 6 8H0z" fill="#9DB0C1"/><text x="-8" y="-56" fill="#F5F0E6">Day 4</text></g>
<g transform="translate(390 134)"><path d="M0 0V-46" stroke="#F5F0E6" stroke-width="2"/><path d="M0 -46h26l-6 8 6 8H0z" fill="#C9A55E"/><text x="-12" y="-56" fill="#F5F0E6">Day 12</text></g>
<g transform="translate(510 36)"><circle r="7" fill="#F2C46D"/><circle r="16" fill="#F2C46D" opacity=".25"/><text x="-64" y="30" fill="#F2C46D">You're live</text></g>
</g></svg>'''
    rows = [("Custom business dashboard", "None", "Extra cost", "Included"),
            ("Online booking you approve", "Paid add-on", "Sometimes", "Included"),
            ("First month of Instagram content", "None", "None", "Add-on"),
            ("Automatic Google review requests", "None", "Rarely", "Add-on"),
            ("No monthly platform fee", "Monthly fee", "Varies", "Yes"),
            ("You own the site and domain", "Locked to platform", "Varies", "Yes"),
            ("Plain-English monthly report", "None", "Rarely", "Care Plan")]
    table = "".join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td><td>{e(c)}</td><td class="us"><span class="yes">{e(d)}</span></td></tr>' for a, b, c, d in rows)
    work = [("work-afro.jpg", "Afro Continental", "Ghanaian restaurant: website with a live menu, staff dashboard for prices and stock, team logins and print-ready flyers.", "afrocontinental.online", "https://afrocontinental.online"),
            ("work-ron.jpg", "RON Family Agape Counselling", "Counselling practice: website, booking dashboard, Google profile and email.", "ronagapecounselling.com", "https://ronagapecounselling.com"),
            ("work-techbydave.jpg", "TechByDave", "Tech review site: custom design, newsletter and automated publishing.", "techbydave.com", "https://techbydave.com")]
    work_html = "".join(f'<a class="wk" href="{u}" target="_blank" rel="noopener"><div class="pic"><img src="images/{img}" alt="The {e(n)} website" width="1200" height="750" loading="lazy"></div><div class="txt"><h3>{e(n)}</h3><p>{e(d)}</p><span class="url">{dom}<span class="sr"> (opens in a new tab)</span></span><span class="round" aria-hidden="true">{ARR}</span></div></a>' for img, n, d, dom, u in work)

    out = head("Small Business Website Design in Toronto | Brass Awning",
               "Website design for small businesses in Toronto and beyond. A modern website with online booking, your own dashboard, Google Business Profile, SEO and a professional email, live in about 14 days. Fixed prices from $349.",
               "index.html", LD["index.html"], "Your business, fully online. | Brass Awning")
    out += header(True)
    out += f'''<main id="main">
<section class="screen dark glow hero" aria-labelledby="hero-h">
  <p class="ghost" aria-hidden="true">Brass</p>
  <div class="wrap hgrid">
    <div class="copy">
      <h1 id="hero-h"><span class="ln"><span>Your business,</span></span><span class="ln"><span>fully online.</span></span></h1>
      <p class="lede">A website, online booking you approve, your Google profile and a professional email, set up and connected for you in about 14 days.</p>
      <div class="btns">{btn("Get a free quote", "#contact")}<a class="btn btn-ghost" href="#services">Browse services</a></div>
      <p class="note">From $349. Fixed price the same day. Pay half when you're happy.</p>
    </div>
    <div class="stage">
      <div class="phone"><div class="scr">{slides_img}</div></div>
      <p class="chip-float" aria-live="polite"><i aria-hidden="true">{CHECK}</i><span id="chip-text"></span></p>
    </div>
    <div class="pick">
      <ul class="picker" id="picker" aria-label="Sites I've built and example designs">{picks}</ul>
    </div>
  </div>
  <div class="wrap stagefoot">
    <span id="stage-cap" aria-live="polite"></span>
    <span class="dots" aria-hidden="true">{dots}</span>
    <span class="count" id="stage-num" aria-hidden="true"></span>
  </div>
  <ul class="wrap promises">
    <li><b>Free 15-minute call</b>No pressure, no sales pitch</li>
    <li><b>Fixed quote the same day</b>The price won't change later</li>
    <li><b>Half now, half when happy</b>You approve the finished site first</li>
    <li><b>You own everything</b>Domain, site and content</li>
  </ul>
</section>

<section class="screen light" id="services" aria-labelledby="svc-h">
  <span id="included" aria-hidden="true"></span>
  <div class="wrap">
    <div class="head"><h2 id="svc-h">What do you <span class="dim">need?</span></h2><p class="lede">Six pieces that usually come from six different companies, built together and run from one dashboard. Tap <b>Add to quote</b> on anything you want, and the bag adds up your estimate.</p></div>
    <div class="finder"><span>Or start with your business:</span>{"".join(f'<a class="pill" href="websites-for-{k}.html">{e(n)}</a>' for k, n, *_ in IND_ORDER)}</div>
    <div class="bento">{tiles}</div>
  </div>
</section>

<section class="screen dark" id="industries" aria-labelledby="ind-h">
  <div class="wrap">
    <div class="head"><h2 id="ind-h">Built for your <span class="dim">kind of business.</span></h2><p class="lede">The same package, set up around how your customers find and book you. Pick yours to see exactly what you get.</p></div>
    <div class="inds">{inds}</div>
    <p class="also">Don't see yours? It works for most local businesses: <b>coaches, churches, tutors, clinics, caterers, photographers, daycares, realtors</b> and more.</p>
  </div>
</section>

<section class="screen dark glow" id="process" aria-labelledby="proc-h">
  <div class="wrap">
    <div class="head"><h2 id="proc-h">How to <span class="dim">get started.</span></h2><p class="lede">From the first call to fully online in about two weeks. You see and approve the design before anything is built.</p></div>
    <div class="steps-wrap">
      <ol class="steps">{steps_html}</ol>
      <div class="log"><div class="t"><b>Launch log</b><span>About 14 days, start to live</span></div>{log}</div>
    </div>
  </div>
</section>

<section class="screen light" id="plans" aria-labelledby="plans-h">
  <div class="wrap">
    <div class="head"><h2 id="plans-h">Simple prices. <span class="dim">No surprises.</span></h2><p class="lede">Pay 50% to start and 50% when you're happy with the finished site. <span class="curnote">Prices in US dollars.</span></p></div>
    {plans}
    <div id="addons" style="scroll-margin-top:110px">
      <div class="extras">{ext}<article class="ext dk" style="grid-column:1/-1;flex-direction:row;flex-wrap:wrap;align-items:center;gap:18px"><div style="flex:1;min-width:240px"><h3>Growth Bundle</h3><p style="margin:0">Review requests, appointment reminders and the AI assistant together. Save $58.</p></div><div class="row" style="margin:0;gap:18px"><b>$249<small>one-time</small></b>{addbtn("bundle", "Add the bundle", "Bundle added")}</div></article></div>
    </div>
    <div class="smalls"><span class="small" style="font-weight:700;margin-right:6px">Small extras:</span>{smalls}</div>
    <p class="fine">Your domain and email account are billed to you at cost by the provider. Reminders and review requests work with Business Online booking. AI usage, if any, is billed to you at cost.</p>
  </div>
</section>

<section class="screen dark" id="work" aria-labelledby="work-h">
  <div class="wrap">
    <div class="head"><h2 id="work-h">Have a look at <span class="dim">what's possible.</span></h2><p class="lede">Live sites I've built. Each one runs on its own dashboard that the owner uses every day.</p></div>
    <div class="work">{work_html}</div>
  </div>
</section>

<section class="screen light" id="why" aria-labelledby="why-h">
  <div class="wrap">
    <div class="head"><h2 id="why-h">More than <span class="dim">a website.</span></h2><p class="lede">I'm a developer who also makes videos, and I grew up working in my family's restaurant. Your business gets all three.</p></div>
    <div class="why">
      <div class="only">
        <a href="#addons"><span class="k">Launch video</span><h3>Launch with an animated video.</h3><p>I make motion-graphics videos for my own tech channel. Your business gets animated Reels for Instagram, TikTok and your Google profile, made in-house.</p></a>
        <a href="#plans"><span class="k">You own it</span><h3>No monthly platform fee.</h3><p>Builders like Wix and Squarespace charge you every month. Your site and dashboard are yours. You only pay for your domain and email, at cost.</p></a>
        <a href="websites-for-restaurants.html"><span class="k">Restaurants</span><h3>Built by someone who's worked the dinner rush.</h3><p>A menu you update from your phone, a sold-out switch, Google hours that match your site, and links to your delivery apps.</p></a>
      </div>
      <div class="cmp"><table><caption class="sr">How Brass Awning compares with a website builder and a typical freelancer</caption><thead><tr><th scope="col"><span class="sr">Feature</span></th><th scope="col">DIY website builder</th><th scope="col">Typical freelancer</th><th scope="col" class="us">Brass Awning</th></tr></thead><tbody>{table}</tbody></table><p class="fine" style="margin-top:8px">Typical setups. Every builder and freelancer is different.</p></div>
    </div>
  </div>
</section>

<section class="screen light" id="faq" aria-labelledby="faq-h" style="padding-top:clamp(40px,5vw,72px)">
  <div class="wrap">
    <h2 id="faq-h" style="text-align:center;margin-bottom:36px">Any <span class="dim">questions?</span></h2>
    {faq_html(FAQ)}
  </div>
</section>

{ready_block(True)}
</main>
'''
    out += footer(True) + tail(True)
    return out

# ---------------------------------------------------------------- industry pages
PROB_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 7.5v5.5M12 16.5v.01"/></svg>'
def industry(slug):
    d = IND[slug]
    img = next(i for k, _, i, *_ in IND_ORDER if k == slug)
    card = "".join(f"<li>{e(x)}</li>" for x in d["card"])
    probs = "".join(f'<article><span class="ico">{PROB_ICON}</span><h3>{e(h)}</h3><p>{e(p)}</p></article>' for h, p in d["problems"])
    inc = "".join(f'<article><span class="ico">{CHECK}</span><h3>{e(h)}</h3><p>{e(p)}</p></article>' for h, p in d["included"])
    ex = ""
    if d.get("example"):
        x = d["example"]
        ex = f'''<section class="screen dark" id="example" aria-labelledby="ex-h">
  <div class="wrap">
    <div class="head"><h2 id="ex-h">{e(x["h"].rstrip("."))}<span class="dim">.</span></h2><p class="lede">{e(x["p"])}</p></div>
    <div class="example"><div class="pic"><img src="images/work-afro.jpg" alt="The Afro Continental website" width="1200" height="750" loading="lazy"></div>
    <div class="txt"><h3 style="margin-bottom:14px">What it does every day</h3><ul>{"".join(f"<li>{e(i)}</li>" for i in x["li"])}</ul><div class="btns">{btn("Visit the live site", "https://afrocontinental.online", "cream", ' target="_blank" rel="noopener"')}</div></div></div>
  </div>
</section>
'''
    how = d["how"]
    words = d["who"].split(",")[0].split("&")[0].strip().lower()
    out = head(d["title"], d["desc"], f"websites-for-{slug}.html", LD[f"websites-for-{slug}.html"])
    out += header(False)
    out += f'''<main id="main">
<section class="screen dark glow pagehero" aria-labelledby="h1">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Brass Awning</a><span aria-hidden="true">/</span><span aria-current="page">{e(d["who"])}</span></nav>
      <h1 id="h1">{e(d["h1"])}</h1>
      <p class="lede">{e(d["intro"])}</p>
      <div class="btns">{btn("Get a free quote", "index.html#contact")}<a class="btn btn-ghost" href="#included">What you get</a></div>
    </div>
    <div class="offer">
      <div class="phone"><div class="scr"><img src="images/{img}" alt="" width="560" height="1195"></div></div>
      <div><span class="k">Most popular: Business Online</span><div class="price"><b>$899</b><small>one-time</small></div><ul>{card}</ul>{addbtn("business", "Add to quote", "In your quote")}</div>
      <p class="note">{e(d["card_note"])}</p>
    </div>
  </div>
</section>
<section class="screen light" id="problems" aria-labelledby="pr-h">
  <div class="wrap">
    <div class="head"><h2 id="pr-h">What's costing you <span class="dim">customers.</span></h2><p class="lede">Sound familiar? Here's what usually goes wrong for {e(words)} online.</p></div>
    <div class="cards3">{probs}</div>
  </div>
</section>
{ex}<section class="screen light" id="included" aria-labelledby="inc-h">
  <div class="wrap">
    <div class="head"><h2 id="inc-h">Everything set up <span class="dim">and connected.</span></h2><p class="lede">{e(d["included_sub"])}</p></div>
    <div class="cards3 six">{inc}</div>
  </div>
</section>
<section class="screen dark" aria-labelledby="how-h">
  <div class="wrap">
    <div class="strip">
      <div><h3 id="how-h">About 14 days, start to live</h3><p>{e(how)}</p><a class="link" href="index.html#process">How it works</a></div>
      <div><h3>Fixed prices</h3><div class="pr"><span>Starter $349</span><span>Business Online $899</span><span>Care Plan $39 a month</span></div><p>Fixed before we start. Pay 50% to begin and 50% when you're happy. You own everything. <span class="curnote">Prices in US dollars.</span></p><a class="link" href="index.html#plans">Compare plans</a></div>
    </div>
  </div>
</section>
<section class="screen light" id="faq" aria-labelledby="faq-h">
  <div class="wrap">
    <h2 id="faq-h" style="text-align:center;margin-bottom:36px">{e(d["faq_h"].rstrip("."))}<span class="dim">.</span></h2>
    {faq_html(d["faq"])}
  </div>
</section>
{ready_block(False)}
</main>
'''
    out += footer(False) + tail(False)
    return out

# ---------------------------------------------------------------- about
def about():
    story = [("Where it started", "A tech blog called TechByDave", "I started TechByDave to write honest reviews of gadgets: is it worth it, or a waste of money? It grew into a consumer tech publication with a newsletter, videos and an audience across TikTok, Instagram, YouTube, X and Pinterest.", ["Reviews", "Newsletter", "Shorts"]),
             ("Learning by building", "I built everything behind it myself", "No templates. I wrote the site generator that publishes techbydave.com, automated the publishing schedule, and built a private analytics dashboard. Every tool I set up for clients, I use every day.", ["HTML, CSS & JavaScript", "Python", "Automation"]),
             ("First client", "A counselling practice goes fully online", "RON Family Agape Counselling Solutions needed more than a new website. I redesigned the site and built a dashboard where she answers email, approves bookings and sees her visits, plus her Google profile and email.", ["Website", "Booking dashboard", "Google profile"]),
             ("Restaurant client", "A Ghanaian restaurant with a menu staff can run", "Afro Continental in Etobicoke needed a website as warm as its food. Staff change prices, mark dishes sold out and upload photos from a dashboard, each with their own login.", ["Live menu", "Staff dashboard", "Flyers"]),
             ("Today", "Brass Awning opens to every small business", "The same complete package, at fixed prices, for counsellors, salons, cleaners, contractors, coaches, churches and anyone else who wants to be found, booked and trusted online.", ["Toronto", "Working worldwide"])]
    tl = "".join(f'<li{" class=now" if i == 4 else ""}><span class="when">{e(w)}</span><h3>{e(t)}</h3><p>{e(p)}</p><div class="chips">{"".join(f"<span>{e(c)}</span>" for c in cs)}</div></li>' for i, (w, t, p, cs) in enumerate(story))
    promises = [("Plain English", "No jargon. You'll always know what I'm doing and why it matters for your business."),
                ("Fixed prices", "You get a price before we start, and it doesn't change unless you ask for something new."),
                ("You own everything", "Your domain is in your name. The site, content and designs are yours to keep."),
                ("Phone first", "Most of your customers find you on their phone, so every page is designed for it first."),
                ("Real replies", "You talk to me, not a ticket system. I answer within one business day."),
                ("Half when happy", "You pay 50% to start and the rest only when you've approved the finished site.")]
    pr = "".join(f'<article><span class="ico">{CHECK}</span><h3>{e(t)}</h3><p>{e(p)}</p></article>' for t, p in promises)
    tools = ["HTML, CSS & JavaScript", "GitHub Pages hosting", "Supabase (logins & data)", "Resend (email)", "Cloudflare Web Analytics", "Google Search Console", "Google Business Profile", "Python automation"]
    out = head("About | Brass Awning", "Brass Awning is a web design studio in Toronto, run by Dave. Websites, booking dashboards and Google profiles for small businesses, built in plain English with fixed prices.", "about.html", LD["about.html"], "About Brass Awning")
    out += header(False)
    out += f'''<main id="main">
<section class="screen dark glow pagehero" aria-labelledby="h1">
  <p class="ghost" aria-hidden="true">Dave</p>
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Brass Awning</a><span aria-hidden="true">/</span><span aria-current="page">About</span></nav>
      <h1 id="h1">Hi, I'm Dave.<br><span class="dim">I build websites small businesses can actually run.</span></h1>
      <p class="lede">Brass Awning is my web design studio in Toronto. I design the site, set up the tools behind it, and hand you one simple dashboard, so you can get back to the work you're good at.</p>
      <div class="btns">{btn("Work with me", "index.html#contact")}<a class="btn btn-ghost" href="https://techbydave.com" target="_blank" rel="noopener">Visit TechByDave</a></div>
    </div>
    <figure class="me" style="margin:0"><img src="images/dave.jpg" alt="Dave, founder of Brass Awning" width="400" height="400"><figcaption><span><b>Dave</b>Founder, Toronto</span><span class="on">Taking projects</span></figcaption></figure>
  </div>
</section>
<section class="screen light" id="story" aria-labelledby="st-h">
  <div class="wrap">
    <div class="head"><h2 id="st-h">From a tech blog <span class="dim">to a web studio.</span></h2><p class="lede">I started TechByDave to explain technology in plain English. Building it taught me that most small businesses don't need more tech: they need the right few tools, set up properly, and someone who answers when they have a question.</p></div>
    <ol class="timeline">{tl}</ol>
  </div>
</section>
<section class="screen dark" id="promises" aria-labelledby="pm-h">
  <div class="wrap">
    <div class="head"><h2 id="pm-h">My promises <span class="dim">to every client.</span></h2><p class="lede">How every project runs, whatever the size.</p></div>
    <div class="cards3">{pr}</div>
  </div>
</section>
<section class="screen light" id="mission" aria-labelledby="ms-h">
  <div class="wrap">
    <div class="head"><h2 id="ms-h">Why <span class="dim">TechByDave exists.</span></h2><p class="lede">On techbydave.com that means honest verdicts on the tech people buy. At Brass Awning it means a website and tools a small business can run without a tech team.</p></div>
    <div class="mission">
      <div><span class="k">Our mission</span><h3>Make good technology easy to understand, and easy to use.</h3></div>
      <div class="dk"><span class="k">The bigger goal</span><h3>Grow TechByDave into a company that funds a foundation helping people around the world.</h3><p>Every project you trust me with is a step toward it.</p></div>
    </div>
    <h3 style="margin:clamp(40px,5vw,64px) 0 16px">The toolbox</h3>
    <p class="lede" style="margin-bottom:18px">Simple, reliable tools with generous free plans, so your monthly costs stay close to zero.</p>
    <div class="tools">{"".join(f"<span>{e(t)}</span>" for t in tools)}</div>
  </div>
</section>
{ready_block(False)}
</main>
'''
    out += footer(False) + tail(False)
    return out

def notfound():
    out = head("Page not found | Brass Awning", "That page isn't here. Head back to Brass Awning.", "404.html").replace('<link rel="canonical"', '<meta name="robots" content="noindex">\n<link rel="canonical"')
    # 404 can be served from any path, so its links and files start at the site root
    out = out.replace('href="assets/', 'href="/assets/').replace('href="favicon', 'href="/favicon').replace('href="apple-touch', 'href="/apple-touch').replace('href="site.webmanifest', 'href="/site.webmanifest')
    body = header(False) + f'''<main id="main">
<section class="screen dark glow lost" aria-labelledby="h1">
  <div class="wrap">
    <h1 id="h1">Closed <span class="dim">for now.</span></h1>
    <p class="lede" style="margin:22px auto 30px">That page isn't here. It may have moved when the site was redesigned.</p>
    <div class="btns" style="justify-content:center">{btn("Back to the home page", "index.html")}<a class="btn btn-ghost" href="index.html#plans">See prices</a></div>
  </div>
</section>
</main>
''' + footer(False) + tail(False, mbar=False)
    body = body.replace('href="index.html', 'href="/index.html').replace('href="about.html', 'href="/about.html').replace('href="websites-for-', 'href="/websites-for-').replace('src="assets/', 'src="/assets/')
    return out + body

if __name__ == "__main__":
    (ROOT / "index.html").write_text(home())
    (ROOT / "about.html").write_text(about())
    for s in IND:
        (ROOT / f"websites-for-{s}.html").write_text(industry(s))
    (ROOT / "404.html").write_text(notfound())
    print("built", 3 + len(IND), "pages")
