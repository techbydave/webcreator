"""One-off: pull the wording out of the old (v3) About and industry pages into tools/pages.json,
so build_v4_pages.py can rebuild them in the navy/silver design without retyping anything.
Run once before the old pages are overwritten: python3 tools/extract_pages.py"""
import html, json, pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
NICHES = ["restaurants", "salons", "counsellors", "cleaning-services", "contractors"]


def grab(pat, s, flags=re.S):
    m = re.search(pat, s, flags)
    return m.group(1).strip() if m else ""


def text(h):  # inner HTML -> plain text (entities decoded), keep <em> as a marker
    h = re.sub(r"<(?!/?em\b)[^>]+>", "", h)
    return html.unescape(re.sub(r"\s+", " ", h)).strip()


def head(s):
    hd = s[: s.index("</head>")]
    return {
        "title": text(grab(r"<title>(.*?)</title>", hd)),
        "desc": html.unescape(grab(r'<meta name="description" content="([^"]*)"', hd)),
        "canonical": grab(r'<link rel="canonical" href="([^"]*)"', hd),
        "jsonld": grab(r'<script type="application/ld\+json">(.*?)</script>', hd),
    }


def faqs(s):
    return [(text(q), text(a)) for q, a in re.findall(r'aria-controls="a\d+">(.*?)<i aria-hidden="true"></i></button><div class="a" id="a\d+"><div><p>(.*?)</p>', s, re.S)]


out = {}
for n in NICHES:
    s = (root / f"websites-for-{n}.html").read_text()
    p = head(s)
    p["slug"] = f"websites-for-{n}"
    p["label"] = text(grab(r'<nav class="crumbs[^"]*".*?<span>([^<]*)</span></nav>', s))
    p["h1"] = text(grab(r"<h1[^>]*>(.*?)</h1>", s))
    p["lead"] = text(grab(r'<p class="lead[^"]*"[^>]*>(.*?)</p>', s))
    p["hero_list"] = [text(x) for x in re.findall(r"<li>(.*?)</li>", grab(r'<aside class="nicard.*?<ul>(.*?)</ul>', s))]
    p["say"] = text(grab(r'<p class="say">(.*?)</p>', s))
    prob = s[s.index('id="problems"'):s.index('id="problems"') + 6000]
    p["problems_h2"] = text(grab(r"<h2>(.*?)</h2>", prob))
    p["problems"] = [(text(t), text(d)) for t, d in re.findall(r'<div class="val glass rv"><span class="big">\d+</span><h3>(.*?)</h3><p>(.*?)</p></div>', prob)]
    if 'id="example"' in s:
        ex = s[s.index('id="example"'):]
        ex = ex[: ex.index("</section>")]
        p["example"] = {
            "h2": text(grab(r"<h2>(.*?)</h2>", ex)),
            "intro": text(grab(r"</h2><p>(.*?)</p>", ex)),
            "url": html.unescape(grab(r'<a class="case-shot" href="([^"]*)"', ex)),
            "domain": text(grab(r"<b>([^<]*)</b></span>", ex)),
            "img": grab(r'<img src="([^"]*)"', ex),
            "alt": html.unescape(grab(r'<img src="[^"]*" alt="([^"]*)"', ex)),
            "items": [(text(b), text(r)) for b, r in re.findall(r"<li><b>(.*?)</b>(.*?)</li>", ex)],
        }
    inc = s[s.index('id="included"'):]
    inc = inc[: inc.index("</section>")]
    p["features_h2"] = text(grab(r"<h2>(.*?)</h2>", inc))
    p["features_intro"] = text(grab(r"</h2><p>(.*?)</p>", inc))
    p["features"] = [(text(t), text(d)) for t, d in re.findall(r'<span class="k">\d+</span><h3>(.*?)</h3><p>(.*?)</p>', inc)]
    p["how_q"] = text(grab(r'<span class="label">How it works</span><q>(.*?)</q>', s))
    p["how"] = text(grab(r'<span class="label">How it works</span><q>.*?</q><p>(.*?)</p>', s))
    p["faq_h2"] = text(grab(r'id="faq".*?<h2>(.*?)</h2>', s))
    p["faq"] = faqs(s)
    assert p["h1"] and p["problems"] and len(p["features"]) == 6 and p["faq"], (n, p)
    out[p["slug"]] = p

s = (root / "about.html").read_text()
a = head(s)
a["slug"] = "about"
a["h1"] = text(grab(r"<h1[^>]*>(.*?)</h1>", s))
a["lead"] = text(grab(r'<p class="lead[^"]*"[^>]*>(.*?)</p>', s))
a["say"] = text(grab(r'<p class="say">(.*?)</p>', s))
a["story_h2"] = text(grab(r'id="story".*?<h2>(.*?)</h2>', s))
a["story"] = [(text(k), text(h), text(p), [text(t) for t in re.findall(r"<li>(.*?)</li>", ul)])
              for k, h, p, ul in re.findall(r'<article class="chap glass rv">\s*<span class="k">(.*?)</span>\s*<h3>(.*?)</h3>\s*<p>(.*?)</p>\s*<ul>(.*?)</ul>', s, re.S)]
a["values_h2"] = text(grab(r'id="values".*?<h2>(.*?)</h2>', s))
a["values"] = [(text(t), text(d)) for t, d in re.findall(r'<div class="val glass rv"><span class="big">\d+</span><h3>(.*?)</h3><p>(.*?)</p></div>', s)]
a["mission_h2"] = text(grab(r'id="mission".*?<h2>(.*?)</h2>', s))
a["mission"] = [(text(l), text(q), text(p)) for l, q, p in re.findall(r'<div class="mcard[^"]*"><span class="label">(.*?)</span><q>(.*?)</q><p>(.*?)</p></div>', s)]
a["tools_h2"] = text(grab(r'<span class="label">Toolbox</span><h2>(.*?)</h2>', s))
a["tools_intro"] = text(grab(r'<span class="label">Toolbox</span><h2>.*?</h2><p>(.*?)</p>', s))
a["tools"] = [text(t) for t in re.findall(r'<span class="glass"><i></i>(.*?)</span>', s)]
assert len(a["story"]) == 5 and len(a["values"]) == 5 and len(a["mission"]) == 2 and a["tools"], a
out["about"] = a

(root / "tools" / "pages.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print({k: (len(v.get("faq", [])), len(v.get("features", v.get("story", [])))) for k, v in out.items()})
