"""Search pages. Run after tools/build_plans.py:  python3 tools/build_seo.py
- puts the current prices (in Canadian dollars) into every description and the structured data,
- builds the two case studies under /work/ and the two guides under /guides/,
- adds the Toronto section, the page links and the sitemap.
Safe to run again: each step replaces what it wrote last time."""
import datetime, html, json, pathlib, re
root = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://brassawning.com"
TODAY = datetime.date.today().isoformat()
src = (root / "tools" / "build_plans.py").read_text()
P = eval(re.search(r"^P = (\{.*?^\})", src, re.S | re.M).group(1))
usd = lambda k: f"${P[k][0]:,}"
ca = lambda k: f"CA${P[k][1]:,}"
ARR = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
OUT = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 12L12 4M5.5 4H12v6.5"/></svg>'
btn = lambda href, t, x="": f'<a class="btn btn-navy" href="{href}"{x}><span class="t">{t}</span><span class="arr">{ARR}</span></a>'
ghost = lambda href, t, x="": f'<a class="btn btn-ghost" href="{href}"{x}>{t} {OUT if "http" in href else ARR}</a>'
OFFERS = [{"@type": "Offer", "name": n, "price": str(P[k][c]), "priceCurrency": cur, **({"description": "Per month"} if k == "care" else {})}
          for n, k in (("Starter Website", "starter"), ("Business Online", "business"), ("Care Plan", "care")) for c, cur in ((1, "CAD"), (0, "USD"))]

def ldjson(s, fn):
    m = re.search(r'(<script type="application/ld\+json">)(.*?)(</script>)', s, re.S)
    d = json.loads(m.group(2)); fn(d)
    return s[:m.start(2)] + json.dumps(d, ensure_ascii=False).replace("</", "<\\/") + s[m.end(2):]

# ---- 1. prices in descriptions and structured data ----
def fix_offers(d):
    for g in d.get("@graph", [d]):
        if "makesOffer" in g: g["makesOffer"] = OFFERS
        if g.get("@type") == "Service" and "offers" in g: g["offers"] = [o for o in OFFERS if o["name"] != "Care Plan" or len(g["offers"]) == 3]

def metas(s):
    def one(m):
        t = m.group(0)
        t = re.sub(r"[Ff]ixed prices from \$\d+ \(CA\$[\d,]+\)", f'Fixed prices from {ca("starter")}', t)
        t = re.sub(r"([Ff]rom) \$\d[\d,]*", lambda x: f'{x.group(1)} {ca("starter")}', t)
        for n, k in (("Starter Website", "starter"), ("Business Online", "business"), ("Care Plan", "care")):
            t = re.sub(rf"{n} \$\d+(?:,\d{{3}})*", f"{n} {ca(k)}", t)
        return t
    return re.sub(r'<meta (?:name|property)="(?:og:)?description" content="[^"]*"', one, s)

KICK = {"restaurants": "Restaurant website design in Toronto", "salons": "Salon and barbershop website design in Toronto", "counsellors": "Therapist and counsellor website design in Toronto",
        "cleaning-services": "Cleaning company website design in Toronto", "contractors": "Contractor website design in Toronto"}
pages = [root / "index.html", root / "about.html", root / "plans" / "index.html", *sorted(root.glob("websites-for-*.html"))]
for f in pages:
    s = metas(ldjson(f.read_text(), fix_offers))
    k = f.stem.replace("websites-for-", "")
    if k in KICK:
        s = re.sub(r'<h1 class="anim d1">(?:<span class="hk">.*?</span>)?', f'<h1 class="anim d1"><span class="hk">{KICK[k]}</span>', s, count=1)
    f.write_text(re.sub(r"v4\.js\?v=\d+", "v4.js?v=9", re.sub(r"v4\.css\?v=\d+", "v4.css?v=6", s)))

# ---- 2. links to the new pages ----
MORE = [("/work/afro-continental/", "Case study: Afro Continental"), ("/work/ron-counselling/", "Case study: RON Counselling"), ("/guides/website-cost-toronto/", "What a website costs in Toronto"), ("/guides/choose-a-web-designer-toronto/", "How to choose a web designer")]
foot_nav = '<nav aria-label="Learn"><h4>Learn</h4>' + "".join(f'<a href="{u}">{t}</a>' for u, t in MORE) + "</nav>"
def footer(s):
    s = re.sub(r'\s*<nav aria-label="Learn">.*?</nav>', "", s, flags=re.S)
    return s.replace('<nav aria-label="Contact"><h4>Contact</h4>', foot_nav + '\n    <nav aria-label="Contact"><h4>Contact</h4>', 1)

TORONTO = f'''<!-- toronto -->
<section class="isec tight" id="toronto"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Web design in Toronto</span><h2 class="rise" style="margin-top:12px">Made for the shops, kitchens<br><span class="soft">and practices down the street.</span></h2></div><p class="lead">We work with small businesses across Toronto, Etobicoke, Scarborough, North York, Mississauga, Brampton, Vaughan and Markham. Most of your customers will find you on a phone, close by, and in a hurry, so that is who we design for.</p></div>
  <div class="pcards three"><div class="pc rv"><span class="n">01</span><h3>You talk to the builder</h3><p>No account manager and no hand-offs. The person on your first call designs the site, builds it and answers after launch.</p></div><div class="pc rv"><span class="n">02</span><h3>Found nearby</h3><p>Every site comes with your Google Business Profile set up, pages named for what you do and where, and hours that match everywhere.</p></div><div class="pc rv"><span class="n">03</span><h3>A price you can plan for</h3><p>Websites start at {ca("starter")} and the quote is fixed before we begin. Read <a href="/guides/website-cost-toronto/" style="text-decoration:underline">what a website costs in Toronto</a> before you call anyone.</p></div></div>
  <div class="alsofor"><span>Made for</span><a href="websites-for-restaurants.html">Restaurants</a><a href="websites-for-salons.html">Salons + barbers</a><a href="websites-for-counsellors.html">Counsellors</a><a href="websites-for-cleaning-services.html">Cleaning services</a><a href="websites-for-contractors.html">Contractors</a></div>
</div></section>
<!-- /toronto -->

'''
STORIES = '<div class="alsofor" id="stories"><span>How we built them</span><a href="/work/afro-continental/">Afro Continental, Etobicoke</a><a href="/work/ron-counselling/">RON Counselling, Brampton</a></div>'
f = root / "index.html"; s = f.read_text()
s = re.sub(r"<!-- toronto -->.*?<!-- /toronto -->\s*", "", s, flags=re.S)
s = s.replace('<section class="faq" id="faq">', TORONTO + '<section class="faq" id="faq">', 1)
s = re.sub(r'\s*<div class="alsofor" id="stories">.*?</div>', "", s, flags=re.S)
i = s.index('<section class="statement">'); j = s.rindex("</div></section>", 0, i)
s = s[:j] + "  " + STORIES + "\n" + s[j:]
f.write_text(s)
for f in pages: f.write_text(footer(f.read_text()))
CASE = {"restaurants": ("/work/afro-continental/", "Read the full case study"), "counsellors": ("/work/ron-counselling/", "Read the RON Counselling case study")}
for k, (u, t) in CASE.items():
    f = root / f"websites-for-{k}.html"; s = f.read_text()
    s = re.sub(r'<a href="/work/[^"]*" class="cs">.*?</a>', "", s)
    s = s.replace('<div class="alsofor"><span>Also built for</span>', f'<div class="alsofor"><a href="{u}" class="cs">{t}</a><span>Also built for</span>', 1); f.write_text(s)

# ---- 3. new pages, inside the About page's frame ----
shell = (root / "about.html").read_text()
shell = shell.replace('<a href="#top" aria-current="page">About</a>', '<a href="/about.html">About</a>')
head0, foot0 = shell[:shell.index("<main>")], shell[shell.index('<section class="contact" id="contact">'):]
absol = lambda t: re.sub(r'((?:href|src)=")(?!https?:|/|#|mailto:|tel:|data:)', r"\1/", t)
def rows(items): return '<div class="srows">' + "".join(f'<div class="srow rv"><span class="n">{i+1:02d}</span><h3>{a}</h3><div><p class="d">{b}</p></div><span class="plus" aria-hidden="true">{OUT}</span></div>' for i, (a, b) in enumerate(items)) + "</div>"
def sec(eye, h, soft, body, lead="", cls="isec tight", id=""): return f'<section class="services {cls}"{f" id={chr(34)}{id}{chr(34)}" if id else ""}><div class="wrap">\n  <div class="whead"><div><span class="eyebrow">{eye}</span><h2 class="rise" style="margin-top:12px">{h} <span class="soft">{soft}</span></h2></div>{f"<p class={chr(34)}lead{chr(34)}>{lead}</p>" if lead else ""}</div>\n  {body}\n</div></section>\n\n'
def faq(items, side): return f'<section class="faq" id="faq"><div class="wrap fqgrid">\n  <div class="side"><span class="eyebrow">FAQ</span><h2 class="rise" style="margin-top:12px">{side}</h2></div>\n  <div class="qs" id="qs">' + "".join(f'<div class="qi"><button type="button" aria-expanded="false" aria-controls="gq{i}"><span class="n">{i+1:02d}</span>{q}<i aria-hidden="true"></i></button><div class="a" id="gq{i}"><div><p>{a}</p></div></div></div>' for i, (q, a) in enumerate(items)) + "</div>\n</div></section>\n\n"
def stmt(t): return f'<section class="statement"><div class="wrap"><p id="stmt">{t}</p></div></section>\n\n'
def hero(crumb, h, soft, lead, ctas, img, alt, phone="", palt="", pkg=""):
    ph = f'<div class="phone"><img src="{phone}" alt="{palt}" loading="eager"></div>' if phone else ""
    return f'''<section class="ihero" id="top"><div class="wrap">
  <div><nav class="crumbs anim" aria-label="Breadcrumb"><a href="/">Brass Awning</a><span aria-hidden="true">›</span><span>{crumb}</span></nav>
    <h1 class="anim d1">{h} <span class="soft">{soft}</span></h1><p class="lead anim d2">{lead}</p><div class="ctas anim d3">{ctas}</div></div>
  <div class="ivis anim d3"><div class="photo"><img src="{img}" alt="{alt}" loading="eager"></div>{ph}{pkg}</div>
</div></section>

'''
def page(path, title, desc, crumb, main, graph, image="/images/og.jpg"):
    url = SITE + path; h = absol(footer(head0))
    h = re.sub(r"<title>.*?</title>", lambda _: f"<title>{html.escape(title)}</title>", h)
    for a in ('name="description"', 'property="og:description"'): h = re.sub(rf'(<meta {a} content=")[^"]*', lambda m: m.group(1) + html.escape(desc), h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title), h)
    h = h.replace(SITE + "/about.html", url)
    g = [*graph, {"@type": "BreadcrumbList", "itemListElement": [{"@type": "ListItem", "position": 1, "name": "Brass Awning", "item": SITE + "/"}, {"@type": "ListItem", "position": 2, "name": crumb, "item": url}]}]
    h = re.sub(r'(<script type="application/ld\+json">).*?(</script>)', lambda m: m.group(1) + json.dumps({"@context": "https://schema.org", "@graph": g}, ensure_ascii=False).replace("</", "<\\/") + m.group(2), h, flags=re.S)
    out = root / path.strip("/") / "index.html"; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(h + "<main>\n" + main + absol(foot0))
ORG = {"@type": "ProfessionalService", "@id": SITE + "/#business", "name": "Brass Awning", "url": SITE + "/"}
def article(path, title, desc, img): return {"@type": "Article", "headline": title, "description": desc, "url": SITE + path, "image": SITE + img, "datePublished": "2027-01-01", "dateModified": TODAY, "author": {"@type": "Person", "name": "Dave", "url": SITE + "/about.html"}, "publisher": ORG}
def faqld(items): return {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in items]}
def shot(href, label, img, alt, lis): return f'<div class="case"><a class="shot rv" href="{href}" target="_blank" rel="noopener" aria-label="Visit {label} (opens in a new tab)"><span class="bar" aria-hidden="true"><i></i><i></i><i></i><b>{label}</b></span><img src="{img}" alt="{alt}" loading="lazy"></a><div class="info rv"><ul>' + "".join(f"<li><b>{a}</b>{b}</li>" for a, b in lis) + f'</ul>{ghost(href, "Visit the live site", chr(32) + "target=" + chr(34) + "_blank" + chr(34) + " rel=" + chr(34) + "noopener" + chr(34))}</div></div>'

# Afro Continental
t, d, u = "Restaurant Website Design in Etobicoke: Afro Continental | Brass Awning", "How we built a website for Afro Continental, a Ghanaian restaurant in Etobicoke: a live menu staff change from a phone, a sold-out switch and one dashboard.", "/work/afro-continental/"
page(u, t, d, "Afro Continental case study",
 hero("Case study: Afro Continental", "A restaurant website", "the kitchen can run.", "Afro Continental is a Ghanaian and West African kitchen on Albion Road in Etobicoke. They needed a menu people could read on a phone, and a way to change it without calling anyone.", btn("#contact", "Get a site like this") + ghost("https://afrocontinental.online", "Visit the site", ' target="_blank" rel="noopener"'), "/images/v4/jollof.jpg", "A bowl of Ghanaian jollof rice", "/images/phone-afro.jpg", "The Afro Continental website on a phone")
 + stmt("A restaurant menu changes every day. Dishes run out, prices move, holidays happen. So we built the site around the people in the kitchen, not around us.")
 + sec("The problem", "What the site", "had to do.", rows([("Show the whole menu", "Every dish with its price, options and add-ons, in text a phone can read and Google can search. No PDF, no photo of a board."), ("Be right today", "If a dish runs out at seven, the website should know at seven."), ("Work with delivery", "Customers who want delivery go straight to the restaurant's Uber Eats page. Everyone else gets a big call button and directions."), ("Sound like them", "The food comes with names and stories. The words on the page had to be as warm as the room.")]))
 + sec("What we built", "One site,", "one dashboard.", shot("https://afrocontinental.online", "afrocontinental.online", "/images/work/afro-continental.jpg", "The Afro Continental homepage with order and menu buttons", [("Menu with search", ", which staff edit from their phone"), ("Sold-out switch", " that takes one tap, and one tap to undo"), ("Open or closed right now", ", worked out from their hours"), ("Announcement bar", " for holiday hours and specials"), ("Catering section", " for party trays and big orders"), ("A login for each staff member", ", so nobody shares a password")]), id="built")
 + sec("Worth copying", "Three ideas for", "your own restaurant site.", rows([("Put the menu in words", "Google can read text. It struggles with a photo of your menu, and so do your customers."), ("Show if you are open", "It is the first thing people check. Answer it before they scroll."), ("Give staff their own logins", "The person who knows the oxtail is gone is rarely the owner. Let them fix it.")]))
 + f'<section class="isec tight"><div class="wrap"><div class="alsofor"><span>Keep reading</span><a href="/websites-for-restaurants.html">Websites for restaurants</a><a href="/work/ron-counselling/">RON Counselling case study</a><a href="/guides/website-cost-toronto/">What a website costs in Toronto</a></div></div></section>\n\n',
 [article(u, t.split(" | ")[0], d, "/images/work/afro-continental.jpg")])

# RON Counselling
t, d, u = "Counselling Website Design in Brampton: RON Counselling | Brass Awning", "How we redesigned the website for RON Family Agape Counselling Solutions in Brampton: a calm site, consultation requests and a private dashboard.", "/work/ron-counselling/"
page(u, t, d, "RON Counselling case study",
 hero("Case study: RON Counselling", "A counselling website", "that feels safe to open.", "RON Family Agape Counselling Solutions is a practice in Brampton. We redesigned the website, then set up the tools behind it, so a request for help never gets lost in an inbox.", btn("#contact", "Plan your practice's site") + ghost("https://ronagapecounselling.com", "Visit the site", ' target="_blank" rel="noopener"'), "/images/work-ron.jpg", "The RON Family Agape Counselling website", "/images/phone-ron.jpg", "The RON Counselling website on a phone")
 + stmt("People often look for a counsellor late at night, on a phone, on a hard day. Every choice on this site starts there.")
 + sec("The design", "Calm first,", "clever never.", rows([("Say what you help with", "Twelve areas of support, grouped in plain language, so someone can recognise their own situation without knowing the clinical word."), ("Make the first step small", "A free consultation request asks for a name, a way to reply and a preferred time. The message is optional."), ("Explain what happens next", "Four short steps, from the first request to the first session. Not knowing is half the worry."), ("Be careful in a crisis", "The site says clearly that it is not an emergency service and points to 911 and 988.")]))
 + sec("Behind the site", "One private place", "for the practice.", shot("https://ronagapecounselling.com", "ronagapecounselling.com", "/images/work-ron.jpg", "The RON Counselling homepage", [("Consultation requests", " arrive in the dashboard and by email"), ("Approve or decline", " with one tap"), ("Professional email", " on the practice's own domain"), ("Google Business Profile", " set up to match the site"), ("Visits at a glance", ", without digging through reports")]))
 + sec("Worth copying", "Three ideas for", "your own practice.", rows([("Put your hours and phone number up top", "Some people will only ever call."), ("Write your policies down", "Cancellations, insurance and receipts answered on the page means fewer awkward emails."), ("Skip the stock sadness", "Nobody needs a photo of a person with their head in their hands. Show calm instead.")]))
 + f'<section class="isec tight"><div class="wrap"><div class="alsofor"><span>Keep reading</span><a href="/websites-for-counsellors.html">Websites for counsellors</a><a href="/work/afro-continental/">Afro Continental case study</a><a href="/guides/choose-a-web-designer-toronto/">How to choose a web designer</a></div></div></section>\n\n',
 [article(u, t.split(" | ")[0], d, "/images/work-ron.jpg")])

# Cost guide
t, d, u = "How Much Does a Website Cost in Toronto? (2027 Guide) | Brass Awning", f"What a small business website costs in Toronto, what changes the price, the yearly bills nobody mentions, and our own prices from {ca('starter')}.", "/guides/website-cost-toronto/"
Q = [("How much does a small business website cost in Toronto?", f"It depends on who builds it and what it has to do. Ours are {ca('starter')} for a five-page site and {ca('business')} with booking, a dashboard and professional email. Larger agencies often quote many times that for custom work."),
     ("Is a cheap website worth it?", "It can be, if it is fast, yours, and easy to change. Ask three things: who owns the domain, can I edit it myself, and what do I pay every month after launch."),
     ("What does a website cost per year?", "A domain is usually about $15 to $25 a year. Hosting ranges from free to a monthly fee, depending on how the site is built. Business email is a small fee for each address."),
     ("How long does it take?", "Ours take about 7 days for a small site and about 14 with booking and a dashboard. Custom agency projects often run for months.")]
page(u, t, d, "What a website costs in Toronto",
 hero("Guide: website cost", "What a website costs", "in Toronto.", "Ask three people and you will get three very different numbers. Here is what you are paying for, what you can skip, and what we charge.", btn("#prices", "See real prices") + ghost("#contact", "Get a fixed quote"), "/images/v4/barista.jpg", "A barista at work in a small cafe")
 + stmt("The price is rarely about the number of pages. It is about what the website has to do while you are busy.")
 + sec("Your options", "Three ways", "to get a website.", rows([("Build it yourself", "Website builders charge every month. The real cost is your evenings, and it stays your job when something breaks. Good if you have more time than money."), ("Hire a freelancer or a small studio", "You talk to the person doing the work, and prices are usually fixed. Look at finished sites, not mock-ups. This is where we sit."), ("Hire an agency", 'A team, a process and a bigger bill. Agencies listed in <a href="https://clutch.co/ca/web-designers/toronto" rel="noopener" style="text-decoration:underline">Clutch\'s Toronto directory</a> often show project sizes of <span data-fixed>$10,000</span> and up. Worth it for large or complicated work.')]), id="options")
 + sec("Real numbers", "What we", "charge.", rows([(f'Starter Website<small>{ca("starter")} one-time</small>', "Up to five pages, a contact form, your Google Business Profile, basic SEO and your own domain. About seven days."), (f'Business Online<small>{ca("business")} one-time</small>', "Everything above, up to eight pages, online booking, a dashboard, professional email and print designs. About fourteen days."), (f'Care Plan<small>{ca("care")} a month, optional</small>', "Small updates, monitoring and a monthly report. Cancel any time.")]) + f'<p style="margin-top:26px">{ghost("/plans/", "Compare every plan and add-on")}</p>', "In Canadian dollars, fixed before we start. Half to begin, half when you are happy with the finished site.", id="prices")
 + sec("What moves the price", "Five things that", "make it cost more.", rows([("Online payments and stores", "Products, shipping, taxes and refunds all need building and testing."), ("Booking with rules", "One calendar is simple. Six staff with different hours is not."), ("Writing and photos", "If you have good ones, you save money. If not, somebody has to make them."), ("Moving an old site", "Old addresses should point to the new ones, or you lose the Google standing you have."), ("A rush", f"Half the time means other work waits. We charge a flat {ca('rush')} for it.")]))
 + sec("Before you sign", "Ask these", "five questions.", rows([("Whose name is the domain in?", "It should be yours. If it is theirs, they can hold your address."), ("What do I pay after launch?", "Get every monthly and yearly cost in writing."), ("Can I change the words myself?", "You should not need to pay someone to fix your holiday hours."), ("How many rounds of changes do I get?", "Two or three is normal. None is a warning."), ("What happens if I leave?", "You should be able to take the site, the content and the domain with you.")]))
 + faq(Q, 'Short <span class="soft">answers.</span>')
 + '<section class="isec tight"><div class="wrap"><div class="alsofor"><span>Keep reading</span><a href="/guides/choose-a-web-designer-toronto/">How to choose a web designer</a><a href="/plans/">Our plans</a><a href="/work/afro-continental/">A real restaurant site</a></div></div></section>\n\n',
 [article(u, t.split(" | ")[0], d, "/images/v4/barista.jpg"), faqld(Q)])

# Choosing guide
t, d, u = "How to Choose a Web Designer in Toronto | Brass Awning", "A plain checklist for hiring a web designer in Toronto: what to look at, what to ask on the first call, red flags, and when not to hire us.", "/guides/choose-a-web-designer-toronto/"
Q = [("Do I need a web designer near me?", "Not strictly. Most of the work happens online. Someone local does know your area, your customers and what other shops on your street look like on Google."),
     ("Should I pick a freelancer or an agency?", "Pick a freelancer or small studio for a clear, small job. Pick an agency if you need a large team, a long project or many people to approve things."),
     ("What should I prepare before I call?", "Your services, your hours, three websites you like and one you cannot stand. That is plenty."),
     ("Can a designer promise me first place on Google?", "No. Nobody controls Google's results. A good designer sets up your site and your Google profile properly and shows you the numbers.")]
page(u, t, d, "How to choose a web designer",
 hero("Guide: choosing a designer", "How to choose a web designer", "in Toronto.", "There are hundreds of us. Most can make something pretty. Here is how to find one who will still answer in six months, even if it is not us.", btn("#checklist", "Get the checklist") + ghost("#contact", "Ask us anything"), "/images/v4/owner.jpg", "A shop owner in her clothing store")
 + stmt("Hire the person whose finished websites you have used on your own phone, and enjoyed.")
 + sec("Look first", "Before you", "call anyone.", rows([("Open their work on your phone", "Not screenshots. Real, live sites. Tap the menu, find the phone number, count how long it takes."), ("Check that the businesses are real", "Look them up on Google Maps. A portfolio of invented shops should say so."), ("See if they publish prices", "You do not need an exact figure. You do need to know if you are in the right room."), ("Read how they write", "If their own website is full of jargon, yours will be too.")]), id="checklist")
 + sec("On the call", "Six things", "to ask.", rows([("Who does the work?", "Ask to meet that person before you pay."), ("What will I be able to change myself?", "Ask them to show you, on a real site."), ("Who owns the domain and the site?", "The only good answer is you."), ("Will you set up my Google profile?", "For a local business, it matters as much as the website."), ("What does it cost in year two?", "Year one is easy to make look cheap."), ("What do you need from me, and when?", "Late photos and missing prices delay more sites than code does.")]))
 + sec("Red flags", "Walk away", "if you hear this.", rows([("We guarantee number one on Google", "Nobody can. Google says so too."), ("You rent the website from us", "Stop paying and it disappears."), ("We will send a price later", "After the meeting, the deposit and the second meeting."), ("Trust us, you do not need to see it on a phone", "That is where your customers are.")]))
 + sec("To be fair", "When not", "to hire us.", rows([("You need a large online store", "Hundreds of products and a warehouse need a team that does only that."), ("You need it tomorrow", "Our fastest honest answer is a few days."), ("You want a big agency process", "Workshops, research and many rounds. Some businesses need it. We keep it simple.")]))
 + faq(Q, 'Good <span class="soft">questions.</span>')
 + '<section class="isec tight"><div class="wrap"><div class="alsofor"><span>Keep reading</span><a href="/guides/website-cost-toronto/">What a website costs in Toronto</a><a href="/work/ron-counselling/">A real counselling site</a><a href="/about.html">About us</a></div></div></section>\n\n',
 [article(u, t.split(" | ")[0], d, "/images/v4/owner.jpg"), faqld(Q)])

# ---- 4. sitemap and llms.txt ----
urls = ["/", "/plans/", "/about.html", *sorted("/" + p.name for p in root.glob("websites-for-*.html")), *[u for u, _ in MORE]]
(root / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls) + "</urlset>\n")
f = root / "llms.txt"; s = re.sub(r"\n## Case studies and guides\n.*?(?=\n## |\Z)", "", f.read_text(), flags=re.S)
f.write_text(s.rstrip() + "\n\n## Case studies and guides\n\n" + "".join(f"- [{t}]({SITE}{u})\n" for u, t in MORE))
