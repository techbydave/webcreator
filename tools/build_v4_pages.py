"""Build about.html and the five websites-for-*.html pages in the v4 navy/silver design.
Wording comes from tools/pages.json; the nav, plans, quote form and footer are copied from index.html
(built by build_v4.py), so every page stays in step with the homepage.
Run after build_v4.py:  python3 tools/build_v4_pages.py"""
import html, json, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
D = json.loads((root / "tools" / "pages.json").read_text())
home = (root / "index.html").read_text()

ARR = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
NE = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 12L12 4M5.5 4H12v6.5"/></svg>'


def cut(start, end):
    i = home.index(start)
    return home[i:home.index(end, i) + len(end)]


LOGO_L = re.search(r'<a class="mark" href="#top" aria-label="Brass Awning, home">(<svg.*?</svg>)</a>', home, re.S).group(1)
DEFS = cut('<svg width="0" height="0"', '</defs></svg>')
PLANS = cut('<section class="plans" id="plans">', '</section>')
CONTACT = cut('<section class="contact" id="contact">', '</section>')
MCTA = cut('<a class="mcta"', '</a>')
LANYARD = cut('<div class="lanyard" id="lanyard"', '</div>\n  </div>')
ICONS = "\n".join(re.findall(r'<link rel="(?:icon|apple-touch-icon|manifest)"[^>]*>', home))
FOOT = cut('<footer class="foot">', '</footer>')
for a in ("work", "included", "process", "faq"):  # sections that only live on the homepage
    FOOT = FOOT.replace(f'href="#{a}"', f'href="index.html#{a}"')
assert LANYARD.count("<div") == LANYARD.count("</div>"), "lanyard markup cut badly"

NICHE_NAV = {"websites-for-restaurants": "Restaurants", "websites-for-salons": "Salons + barbers", "websites-for-counsellors": "Counsellors",
             "websites-for-cleaning-services": "Cleaning services", "websites-for-contractors": "Contractors"}
VIS = {  # hero photo, optional phone screenshot
    "websites-for-restaurants": ("images/v4/restaurant.jpg", "images/phone-afro.jpg", "Afro Continental website on a phone"),
    "websites-for-salons": ("images/v4/salon.jpg", "images/phone-salon.jpg", "A salon booking site on a phone"),
    "websites-for-counsellors": ("shot:images/work-ron.jpg|RON Family Agape Counselling|The RON Family Agape Counselling website, built by Brass Awning", "images/phone-ron.jpg", "RON Family Agape Counselling website on a phone"),
    "websites-for-cleaning-services": ("images/v4/sday.jpg", "images/phone-clean.jpg", "A cleaning company website on a phone"),
    "websites-for-contractors": ("mock:quotes", None, None),
}


def rich(t):  # plain text with <em> markers -> safe HTML, emphasis shown in soft silver
    return html.escape(t, quote=False).replace("&lt;em&gt;", '<span class="soft">').replace("&lt;/em&gt;", "</span>")


def plain(t):
    return html.escape(t.replace("<em>", "").replace("</em>", ""), quote=False)


def btn(cls, text, href, extra=""):
    return f'<a class="btn {cls}" href="{href}"{extra}><span class="t">{text}</span><span class="arr">{ARR}</span></a>'


def nav(local):
    items = [("Home", "index.html"), ("Work", "index.html#work"), ("Services", "index.html#included"), ("Process", "index.html#process"), ("Plans", "#plans"),
             ("FAQ", "#faq" if "faq" in local else "index.html#faq"), ("About", "about.html" if "about" not in local else "#top")]
    cur = ' aria-current="page"'
    lis = "".join(f'<li><a href="{h}"{cur if (l == "About" and "about" in local) else ""}>{l}</a></li>' for l, h in items)
    return f'''<nav class="v4nav" aria-label="Main">
  <a class="mark" href="index.html" aria-label="Brass Awning, home">{LOGO_L}</a>
  <span class="brandname">Brass Awning</span>
  <ul>{lis}</ul>
  {btn("btn-lunar", "Book a free call", "#contact")}
</nav>'''


def shell(p, body, local):
    e = lambda s: html.escape(s, quote=True)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p["title"])}</title>
<meta name="description" content="{e(p["desc"])}">
<link rel="canonical" href="{p["canonical"]}">
<meta property="og:title" content="{e(p["title"])}">
<meta property="og:description" content="{e(p["desc"])}">
<meta property="og:url" content="{p["canonical"]}">
<meta property="og:type" content="website">
<meta property="og:image" content="https://brassawning.com/images/og.jpg">
<meta name="twitter:card" content="summary_large_image">
{ICONS}
<meta name="theme-color" content="#0a1124">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<script type="application/ld+json">{p["jsonld"]}</script>
<link rel="stylesheet" href="assets/v4.css?v=3">
</head>
<body>
{DEFS}

{nav(local)}

<main>
{body}

{PLANS}

{CONTACT}
</main>

{FOOT}

{MCTA}
<script src="assets/v4.js?v=8"></script>
<script defer src="assets/micro.js?v=1"></script>
<script async src="https://dashboard.brassawning.com/t.js"></script>
</body>
</html>
'''


def faq_block(title, items, side_lead):
    qs = "".join(f'<div class="qi"><button type="button" aria-expanded="false" aria-controls="fa{i}"><span class="n">{i + 1:02d}</span>{html.escape(q, quote=False)}<i aria-hidden="true"></i></button><div class="a" id="fa{i}"><div><p>{html.escape(a, quote=False)}</p></div></div></div>' for i, (q, a) in enumerate(items))
    return f'''<section class="faq" id="faq"><div class="wrap fqgrid">
  <div class="side"><span class="eyebrow">FAQ</span><h2 class="rise" style="margin-top:12px">{rich(title)}</h2><p class="lead">{side_lead}</p>{btn("btn-navy", "Ask a question", "#contact")}</div>
  <div class="qs" id="qs">{qs}</div>
</div></section>'''


def go_card(title, text):
    return f'<a class="pc pgo rv" href="#contact"><span class="arrc">{ARR}</span><h3>{title}</h3><p>{text}</p></a>'


MOCK_QUOTES = [("Kitchen renovation", "Etobicoke", "2 min ago"), ("Deck repair", "Scarborough", "1 hr ago"), ("Bathroom refit", "North York", "Today, 9:14"), ("Basement waterproofing", "Mississauga", "Yesterday")]


def visual(spec):
    if spec.startswith("shot:"):
        src, label, alt = spec[5:].split("|")
        return f'<div class="photo shot"><span class="bar" aria-hidden="true"><i></i><i></i><i></i><b>{label}</b></span><img src="{src}" alt="{html.escape(alt)}" loading="eager"></div>'
    if spec == "mock:quotes":
        rows = "".join(f'<li><span class="ic" aria-hidden="true"></span><span><b>{j}</b><small>{a}</small></span><em>{t}</em></li>' for j, a, t in MOCK_QUOTES)
        return f'<div class="photo mock" role="img" aria-label="Example: quote requests arriving in a contractor\'s dashboard"><div class="mh"><span>Quote requests</span><em>4 new</em></div><ul>{rows}</ul><div class="mf">Example dashboard view</div></div>'
    return f'<div class="photo"><img src="{spec}" alt="" loading="eager"></div>'


def niche(p):
    slug = p["slug"]
    photo, phone, phone_alt = VIS[slug]
    hero_list = "".join(f"<li>{html.escape(x, quote=False)}</li>" for x in p["hero_list"])
    vis = f'''<div class="ivis anim d3" aria-label="Business Online package">
      {visual(photo)}
      {f'<div class="phone"><img src="{phone}" alt="{phone_alt}" loading="eager"></div>' if phone else ''}
      <div class="pkg"><span class="k">Most popular · Business Online</span><div class="pr"><b>$899</b><small>one-time</small></div><ul>{hero_list}</ul><span class="live"><i></i>Live in about 14 days</span></div>
    </div>'''
    probs = "".join(f'<div class="pc rv"><span class="n">{i + 1:02d}</span><h3>{html.escape(t, quote=False)}</h3><p>{html.escape(d, quote=False)}</p></div>' for i, (t, d) in enumerate(p["problems"]))
    probs += go_card("Let's fix it", "Book a free 15-minute call and get a fixed quote the same day.")
    example = ""
    if p.get("example"):
        x = p["example"]
        items = "".join(f"<li><b>{html.escape(b, quote=False)}</b>{'' if r[:1] in ',.;:' else ' '}{html.escape(r, quote=False)}</li>" for b, r in x["items"])
        example = f'''<section class="isec tight" id="example"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Real example</span><h2 class="rise" style="margin-top:12px">{rich(x["h2"])}</h2></div><p class="lead">{html.escape(x["intro"], quote=False)}</p></div>
  <div class="case">
    <a class="shot rv" href="{html.escape(x["url"])}" target="_blank" rel="noopener" aria-label="Visit the {plain(x["h2"]).replace("Built for ", "").rstrip(".")} website (opens in a new tab)"><span class="bar" aria-hidden="true"><i></i><i></i><i></i><b>{html.escape(x["domain"])}</b></span><img src="{x["img"]}" alt="{html.escape(x["alt"])}" width="1200" height="716" loading="lazy"></a>
    <div class="info rv"><ul>{items}</ul><a class="btn btn-ghost" href="{html.escape(x["url"])}" target="_blank" rel="noopener">Visit the live site {NE}</a></div>
  </div>
</div></section>'''
    feats = "".join(f'<div class="srow rv"><span class="n">{i + 1:02d}</span><h3>{html.escape(t, quote=False)}</h3><div><p class="d">{html.escape(d, quote=False)}</p></div><span class="plus" aria-hidden="true">{NE}</span></div>' for i, (t, d) in enumerate(p["features"]))
    others = "".join(f'<a href="{s}.html">{n}</a>' for s, n in NICHE_NAV.items() if s != slug)
    steps = re.findall(r"(Days? [\d–]+): (.*?)(?=\s*Days? [\d–]+:|$)", p["how"])
    steps_html = "".join(f"<li><em>{d}</em><span>{html.escape(t[0].upper() + t[1:], quote=False)}</span></li>" for d, t in steps)
    trade = NICHE_NAV[slug].lower()
    body = f'''<section class="ihero" id="top"><div class="wrap">
  <div>
    <nav class="crumbs anim" aria-label="Breadcrumb"><a href="index.html">Brass Awning</a><span aria-hidden="true">›</span><span>{html.escape(p["label"], quote=False)}</span></nav>
    <h1 class="anim d1">{rich(p["h1"])}</h1>
    <p class="lead anim d2">{html.escape(p["lead"], quote=False)}</p>
    <div class="ctas anim d3">{btn("btn-navy", "Get a free quote", "#contact")}<a class="btn btn-ghost" href="#plans">See plans {ARR}</a></div>
  </div>
  {vis}
</div></section>

<section class="statement"><div class="wrap"><p id="stmt">{plain(p["say"])}</p></div></section>

<section class="isec" id="problems"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Sound familiar?</span><h2 class="rise" style="margin-top:12px">{rich(p["problems_h2"])}</h2></div></div>
  <div class="pcards">{probs}</div>
</div></section>

{example}

<section class="services isec tight" id="included"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">What you get</span><h2 class="rise" style="margin-top:12px">{rich(p["features_h2"])}</h2></div><p class="lead">{html.escape(p["features_intro"], quote=False)}</p></div>
  <div class="srows">{feats}</div>
  <div class="alsofor"><span>Also built for</span>{others}</div>
</div></section>

<section class="after isec tight"><div class="wrap">
  <div class="agrid">
    <div class="acard rv"><ul class="steps">{steps_html}</ul><div><h3>How it works</h3><p>One person from the first call to launch day, and after it.</p></div></div>
    <div class="acard navy rv"><div class="bars" aria-hidden="true"><i style="--h:28"></i><i style="--h:40"></i><i style="--h:36"></i><i style="--h:55"></i><i style="--h:62"></i><i style="--h:78"></i><i style="--h:94"></i></div><div><h3>{html.escape(p["how_q"], quote=False)}</h3><p>A fixed price before we start. Pay 50% to begin and 50% when you're happy. You own everything.</p></div></div>
  </div>
</div></section>

{faq_block(p["faq_h2"], p["faq"], f"Have a question about a website for {trade}? Ask us directly and we'll answer within one business day.")}'''
    return shell(p, body, {"faq"})


def about(p):
    story = "".join(f'<div class="srow rv"><span class="n">{i + 1:02d}</span><h3>{html.escape(h, quote=False)}<small>{html.escape(k, quote=False)}</small></h3><div><p class="d">{html.escape(t, quote=False)}</p><div class="tags">{"".join(f"<span>{html.escape(g, quote=False)}</span>" for g in tags)}</div></div><span class="plus" aria-hidden="true">{NE}</span></div>' for i, (k, h, t, tags) in enumerate(p["story"]))
    vals = "".join(f'<div class="pc rv"><span class="n">{i + 1:02d}</span><h3>{html.escape(t, quote=False)}</h3><p>{html.escape(d, quote=False)}</p></div>' for i, (t, d) in enumerate(p["values"]))
    vals += go_card("Have a project?", "Book a free 15-minute call and get a fixed quote the same day.")
    (l1, q1, t1), (l2, q2, t2) = p["mission"]
    tools = "".join(f"<span>{html.escape(t, quote=False)}</span>" for t in p["tools"])
    body = f'''<section class="founder abt" id="top"><div class="wrap fgrid">
  <div><span class="eyebrow anim">About Brass Awning</span>
    <h1 class="anim d1">{rich(p["h1"])}</h1>
    <p class="lead anim d2" style="margin-top:20px">{html.escape(p["lead"], quote=False)}</p>
    <div class="ctas anim d3" style="display:flex;gap:22px;align-items:center;flex-wrap:wrap">{btn("btn-navy", "Work with us", "#contact")}<a class="btn btn-ghost" href="https://techbydave.com" target="_blank" rel="noopener">Visit TechByDave {NE}</a></div></div>
  {LANYARD}
</div></section>

<section class="statement"><div class="wrap"><p id="stmt">{plain(p["say"])}</p></div></section>

<section class="services isec" id="story"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">The story</span><h2 class="rise" style="margin-top:12px">{rich(p["story_h2"])}</h2></div></div>
  <div class="srows">{story}</div>
</div></section>

<section class="isec tight" id="values"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">How we work</span><h2 class="rise" style="margin-top:12px">{rich(p["values_h2"])}</h2></div></div>
  <div class="pcards three">{vals}</div>
</div></section>

<section class="after isec" id="mission"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Mission</span><h2 class="rise" style="margin-top:12px">{rich(p["mission_h2"])}</h2></div></div>
  <div class="agrid">
    <div class="acard rv"><span class="eyebrow">{html.escape(l1, quote=False)}</span><div><h3>{html.escape(q1, quote=False)}</h3><p>{html.escape(t1, quote=False)}</p></div></div>
    <div class="acard navy rv"><span class="eyebrow" style="color:var(--s400)">{html.escape(l2, quote=False)}</span><div><h3>{html.escape(q2, quote=False)}</h3><p>{html.escape(t2, quote=False)}</p></div></div>
  </div>
</div></section>

<section class="isec tight" id="tools"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Toolbox</span><h2 class="rise" style="margin-top:12px">{rich(p["tools_h2"])}</h2></div><p class="lead">{html.escape(p["tools_intro"], quote=False)}</p></div>
  <div class="chips rv">{tools}</div>
</div></section>'''
    return shell(p, body, {"about"})


for slug, p in D.items():
    out = about(p) if slug == "about" else niche(p)
    (root / f"{slug}.html").write_text(out)
    print(slug, len(out))
