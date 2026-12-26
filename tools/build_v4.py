"""Build preview.html (Brass Awning v4, midnight navy + lunar silver).
SEO head, structured data and FAQ answers are taken from index.html so nothing is retyped."""
import re, html, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
src = (root / "tools" / "v3-index.html").read_text()  # content source: the previous homepage

head_meta = src[src.index('<title>'):src.index('<link rel="preconnect"')]
jsonld = re.search(r'<script type="application/ld\+json">.*?</script>', src, re.S).group(0)
faqs = re.findall(r'<button type="button" aria-expanded="false" aria-controls="a\d+">(.*?)<i aria-hidden="true"></i></button><div class="a" id="a\d+"><div><p>(.*?)</p>', src, re.S)
assert len(faqs) >= 8, len(faqs)

ARR = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M3 8h10M9 4l4 4-4 4"/></svg>'
NE = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 12L12 4M5.5 4H12v6.5"/></svg>'
LOGO = '<svg viewBox="0 0 40 40" aria-hidden="true"><defs><linearGradient id="lgn" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#0a1124"/><stop offset="1" stop-color="#2a3a68"/></linearGradient></defs><path d="M6 30A24 24 0 0 1 30 6" fill="none" stroke="url(#lgn)" stroke-width="7" stroke-linecap="round"/><circle cx="31" cy="29" r="4.4" fill="currentColor"/></svg>'
LOGO_L = '<svg viewBox="0 0 40 40" aria-hidden="true"><defs><linearGradient id="lg1" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#a8b0bd"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="#c6ccd6"/></linearGradient></defs><path d="M6 30A24 24 0 0 1 30 6" fill="none" stroke="url(#lg1)" stroke-width="7" stroke-linecap="round"/><circle cx="31" cy="29" r="4.4" fill="#e6e9ef"/></svg>'

def btn(cls, text, href, extra=''):
    return f'<a class="btn {cls}" href="{href}"{extra}><span class="t">{text}</span><span class="arr">{ARR}</span></a>'

strip = [("phone", "images/phone-salon.jpg", "Salon booking site on a phone"), ("photo", "images/v4/cafe.jpg", ""),
         ("laptop", "images/work-afro.jpg", "Afro Continental restaurant website"), ("photo", "images/v4/barista.jpg", ""),
         ("laptop", "images/work-ron.jpg", "RON Family Agape Counselling website"), ("phone", "images/phone-afro.jpg", "Afro Continental on a phone"),
         ("photo", "images/v4/florist.jpg", ""), ("laptop", "images/work-techbydave.jpg", "TechByDave website"), ("phone", "images/phone-clean.jpg", "Cleaning company site on a phone")]
strip_html = ''.join(f'<div class="card3 {k}"><img src="{s}" alt="{a}" loading="{"eager" if i in (2,4) else "lazy"}"></div>' for i, (k, s, a) in enumerate(strip))

services = [
    ("Website design", "Pages · mobile first", "A modern site that shows everything you offer and looks as good online as your work does in person.", ["Up to 8 pages", "Fast on phones", "Your domain"], "images/v4/sday.jpg"),
    ("Online booking + dashboard", "Approve in one tap", "Clients pick a time on your site. You get the request on your phone and approve it in one tap. Email, bookings and visits in one place.", ["Booking requests", "Business dashboard", "Team logins"], "images/v4/salon.jpg"),
    ("Google profile + SEO", "Get found nearby", "Show up on Google Search and Maps with your hours, photos and reviews, plus search-ready pages and Search Console.", ["Business Profile", "Search Console", "AI-search ready"], "images/v4/storefront.jpg"),
    ("Professional email", "you@yourbusiness.com", "A branded address that works on your phone and inside your dashboard, so every reply looks established.", ["Branded address", "Phone + dashboard"], "images/v4/owner.jpg"),
    ("Flyers + business cards", "Print-ready", "Designs that match your site, with a QR code that sends people straight to it. Download them any time.", ["Flyers", "Business cards", "QR codes"], "images/v4/restaurant.jpg"),
    ("Launch videos", "Reels made in-house", "Animated Reels for Instagram, TikTok and your Google profile, made by the same person who builds your site.", ["Reels", "Highlight covers", "Captions"], "images/v4/barber.jpg"),
]
svc_html = ''.join(f'''<div class="srow rv" data-img="{i}"><span class="n">0{i+1}</span><h3>{t}<small>{s}</small></h3><div><p class="d">{d}</p><div class="tags">{''.join(f"<span>{g}</span>" for g in tags)}</div></div><span class="plus" aria-hidden="true">{NE}</span></div>'''
                   for i, (t, s, d, tags, img) in enumerate(services))
peek_html = ''.join(f'<img src="{img}" alt="" loading="lazy">' for (_, _, _, _, img) in services)

ICON = {
 'call': '<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7A2 2 0 0 1 22 16.9z"/>',
 'eye': '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
 'build': '<rect x="3" y="4" width="18" height="14" rx="2"/><path d="M8 21h8M7 9l3 3-3 3M13 15h4"/>',
 'check': '<path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11"/>',
 'rocket': '<path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1-.1-2.9a2.2 2.2 0 0 0-2.9-.1z"/><path d="M12 15l-3-3a22 22 0 0 1 2-3.9A12.9 12.9 0 0 1 22 2c0 2.7-.8 7.5-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.6-3 2-4c1.6-1.1 5 0 5 0M12 15v5s3-.6 4-2c1.1-1.6 0-5 0-5"/>',
}
steps = [("Day 1", "Free 15-minute call", "No pressure, no sales pitch. You get a fixed price the same day.", "call"),
         ("Days 2–4", "Homepage preview", "We design your homepage first, so you approve the look before the build.", "eye"),
         ("Days 5–11", "Build + booking", "Pages, booking, dashboard, Google profile and email, all connected.", "build"),
         ("Days 12–13", "Your review", "You click through everything and ask for changes.", "check"),
         ("Day 14", "Launch", "Your business goes fully online. Pay the second half only when you're happy.", "rocket")]
stops_html = ''.join(f'<div class="stop" data-i="{i}"><span class="dotp"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{ICON[ic]}</svg></span><span class="lab"><small>{w}</small><b>{t}</b><span>{d}</span></span></div>' for i, (w, t, d, ic) in enumerate(steps))

faq_html = ''.join(f'<div class="qi"><button type="button" aria-expanded="false" aria-controls="fa{i}"><span class="n">{i+1:02d}</span>{q}<i aria-hidden="true"></i></button><div class="a" id="fa{i}"><div><p>{a}</p></div></div></div>' for i, (q, a) in enumerate(faqs))

promises = ["A fixed price, quoted the same day. It won't change later.", "Pay half to start, and half only when you're happy with the finished site.",
            "You own everything: your domain, your site and your content.", "One person from the first call to launch day, and after it."]
prom_html = ''.join(f'<span class="{"on" if i == 0 else ""}">{p}</span>' for i, p in enumerate(promises))
dots_html = ''.join(f'<button type="button" class="{"on" if i == 0 else ""}" aria-label="Promise {i+1}"></button>' for i in range(len(promises)))

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{head_meta}<meta name="robots" content="noindex">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
{jsonld}
<link rel="stylesheet" href="assets/v4.css?v=3">
</head>
<body>
<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>
 <linearGradient id="lunarG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#a8b0bd"/><stop offset=".35" stop-color="#ffffff"/><stop offset=".6" stop-color="#c6ccd6"/><stop offset="1" stop-color="#f1f3f7"/></linearGradient>
 <linearGradient id="cordG" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0a1124"/><stop offset=".5" stop-color="#2a3a68"/><stop offset="1" stop-color="#0a1124"/></linearGradient>
</defs></svg>

<nav class="v4nav" aria-label="Main">
  <a class="mark" href="#top" aria-label="Brass Awning, home">{LOGO_L}</a>
  <span class="brandname">Brass Awning</span>
  <ul><li><a class="on" href="#top">Home</a></li><li><a href="#work">Work</a></li><li><a href="#included">Services</a></li><li><a href="#process">Process</a></li><li><a href="#plans">Plans</a></li><li><a href="#faq">FAQ</a></li></ul>
  {btn("btn-lunar", "Book a free call", "#contact")}
</nav>

<main>
<section class="hero" id="top">
  <div class="wrap">
    <h1><span class="h1k">Toronto web design for small businesses</span>From first call<br>to <span class="typed" id="typed">launch.</span><span class="caret" aria-hidden="true"></span></h1>
    <p class="lead">We design and build websites with online booking, your own dashboard, Google profile and email, for small businesses in Toronto. Fixed price, live in about 14 days.</p>
    <div class="ctas">{btn("btn-navy", "Book a free call", "#contact")}<a class="btn btn-ghost" href="#work">See the work {ARR}</a></div>
  </div>
  <div class="strip" aria-label="Websites we've built"><div class="track" id="track">{strip_html}</div></div>
  <div class="wrap trust"><small>Built for businesses like</small><span>Afro Continental</span><span class="ron">RON Counselling</span><span class="tdb">TechByDave</span><span class="you">Your business next</span></div>
</section>

<section class="work" id="work"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">Selected work</span><h2 class="rise" style="margin-top:12px">Real websites for<br><span class="soft">real businesses.</span></h2></div><p class="lead">Every project is a working business: a restaurant, a counselling practice and a tech publication, each with its own dashboard.</p></div>
  <div class="wcards">
    <a class="wcard rv" href="https://afrocontinental.online" target="_blank" rel="noopener"><div class="dev"><div class="lap"><img src="images/work-afro.jpg" alt="Afro Continental website" loading="lazy"></div><div class="ph"><img src="images/phone-afro.jpg" alt="" loading="lazy"></div></div><div class="meta"><div><h3>Afro Continental</h3><p>Restaurant: live menu, staff dashboard, team logins, flyers</p></div><span class="go">{NE}</span></div></a>
    <a class="wcard rv" href="https://ronagapecounselling.com" target="_blank" rel="noopener"><div class="dev"><div class="lap"><img src="images/work-ron.jpg" alt="RON Family Agape Counselling website" loading="lazy"></div><div class="ph"><img src="images/phone-ron.jpg" alt="" loading="lazy"></div></div><div class="meta"><div><h3>RON Counselling</h3><p>Counselling practice: booking dashboard, Google profile, email</p></div><span class="go">{NE}</span></div></a>
    <a class="wcard next rv" href="#contact"><div><span class="eyebrow">Next project</span><p class="big" style="margin-top:16px">Your business<br>could be next.</p></div><div class="meta"><p>Tell us what you do. We'll reply within one business day with a fixed price.</p><span class="go">{ARR}</span></div></a>
  </div>
</div></section>

<section class="statement"><div class="wrap"><p id="stmt">One studio. One process. From your first call to a business that's fully online, booked and found on Google.</p></div></section>

<section class="services" id="included"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">What you get</span><h2 class="rise" style="margin-top:12px">Everything your business<br><span class="soft">needs online.</span></h2></div><p class="lead">Six things that usually come from six different companies, set up and connected by one person.</p></div>
  <div class="srows" id="srows">{svc_html}</div>
</div><div class="peek" id="peek" aria-hidden="true">{peek_html}</div></section>

<section class="process" id="process"><div class="pin">
  <div class="ptxt"><span class="eyebrow">How it works</span><h2>From first call to launch,<br><span style="color:var(--s400)">step by step.</span></h2><p class="lead">One person from the first call to launch day. Clear steps, no surprises.</p><div class="count"><b id="dayn">Day 1</b>of about 14</div></div>
  <div class="pathbox" id="pathbox">
    <svg viewBox="0 0 800 600" preserveAspectRatio="none" aria-hidden="true"><path class="ghost" d="M60 70 C 260 -10, 420 150, 330 250 S 150 430, 360 470 S 680 330, 730 540"/><path class="line" id="pline" d="M60 70 C 260 -10, 420 150, 330 250 S 150 430, 360 470 S 680 330, 730 540"/></svg>
    <div class="stops-m" id="stops">{stops_html}</div>
  </div>
</div></section>

<section class="founder" id="about"><div class="wrap fgrid">
  <div><span class="eyebrow">Available for new projects</span><h2 class="rise" style="margin-top:14px">Meet<br>our founder, <span class="nm">Dave.</span></h2>
    <p class="role">Founder of Brass Awning, Toronto</p>
    <p class="lead">Every Brass Awning site is designed and built by Dave, from the first call to launch day, and he stays on after. He also works in his family's restaurant, so we build for owners who don't have time to learn tech.</p>
    <div class="ctas" style="display:flex;gap:22px;align-items:center;flex-wrap:wrap">{btn("btn-navy", "Book a free call", "#contact")}<a class="btn btn-ghost" href="about.html">More about us {ARR}</a></div></div>
  <div class="lanyard" id="lanyard" aria-label="Dave's badge">
    <svg class="cord" aria-hidden="true"><path class="cordp" id="cord"/></svg>
    <div class="badge" id="badge"><div class="photo"><img src="images/dave.jpg" alt="Dave, founder of Brass Awning" loading="lazy"></div>
      <div class="bm"><div><b>Dave</b><small>Founder · Brass Awning</small></div>{LOGO_L}</div>
      <div class="live"><i></i>Taking new projects</div></div>
  </div>
</div></section>

<section class="plans" id="plans"><div class="wrap">
  <div class="phead"><span class="eyebrow">Plans</span><h2 class="rise" style="margin-top:12px">Simple prices.<br><span class="soft">No surprises.</span></h2><p class="lead">Pay 50% to start and 50% when you're happy with the finished site. <span class="curnote">Prices in USD.</span></p></div>
  <div class="pgrid">
    <div class="plan rv"><h3>Starter Website</h3><p class="for">For a new business that needs to look legit, fast.</p><div class="price"><b>$349</b><small>one-time</small></div>
      <ul><li>Up to 5 pages, mobile-friendly</li><li>Contact form that emails you</li><li>Google Business Profile set up</li><li>Basic SEO and sitemap</li><li>Connected to your domain</li><li>2 rounds of changes · ~7 days</li><li class="no">Business dashboard</li><li class="no">Flyers &amp; business cards</li></ul>
      {btn("btn-navy", "Choose Starter", "#contact", ' data-plan="Starter Website"')}</div>
    <div class="plan feat rv"><span class="badge2">Most popular</span><h3>Business Online</h3><p class="for">The complete package: everything set up and connected.</p><div class="price"><b>$899</b><small>one-time</small></div>
      <ul><li>Everything in Starter, up to 8 pages</li><li>Business dashboard: email, bookings, visits, downloads</li><li>Online booking you approve</li><li>Professional email (you@yourbusiness.com)</li><li>SEO tools + Google Search Console</li><li>Flyer + business card, print-ready</li><li>30-minute walkthrough call</li><li>3 rounds of changes · ~14 days</li></ul>
      {btn("btn-lunar", "Choose Business Online", "#contact", ' data-plan="Business Online"')}</div>
    <div class="plan rv"><h3>Care Plan</h3><p class="for">Keep it fast, safe and growing after launch.</p><div class="price"><b>$39</b><small>/ month</small></div>
      <ul><li>Hosting set up and monitored</li><li>Small updates, up to 1 hour a month</li><li>Monthly visits + Google report</li><li>2 Google profile posts a month</li><li>Dashboard kept up to date</li><li>Replies within 1 business day</li><li>Cancel any time</li></ul>
      {btn("btn-navy", "Add a Care Plan", "#contact", ' data-plan="Care Plan"')}</div>
  </div>
  <div class="addons"><a href="#contact" id="addon-launch" data-plan="Business Online + Launch Content Kit">Launch Content Kit <b>$199</b></a><a href="#contact" data-plan="Business Online + Google review requests">Google review requests <b>$79</b></a><a href="#contact" data-plan="Business Online + Growth Bundle">Growth Bundle <b>$249</b></a><span>Extra page <b>$40</b></span><span>Logo design <b>$75</b></span><span>Rush, half the time <b>+$150</b></span></div>
  <p class="fine">Your domain and email account are billed to you at cost by the provider. You own everything.</p>
</div></section>

<section class="promise"><div class="wrap"><div class="pcard rv"><span class="eyebrow" style="color:var(--s400)">Our promise</span><p class="q" id="prom">{prom_html}</p><div class="dots" id="pdots">{dots_html}</div></div></div></section>

<section class="after" id="after"><div class="wrap">
  <div class="whead"><div><span class="eyebrow">After launch</span><h2 class="rise" style="margin-top:12px">Launching is just<br><span class="soft">the beginning.</span></h2></div><p class="lead">We keep your site fast, safe and up to date, and help you grow with a plan built for your business.</p></div>
  <div class="agrid">
    <div class="acard rv"><ul><li>Site speed check <em>Monthly</em></li><li>Security + backups <em>Protected</em></li><li>Small updates <em>1 hr / month</em></li><li>Replies <em>Within 1 day</em></li></ul><div><h3>We don't disappear.</h3><p>One person who knows your site, a message away.</p></div></div>
    <div class="acard navy rv"><div class="bars" aria-hidden="true"><i style="--h:28"></i><i style="--h:40"></i><i style="--h:36"></i><i style="--h:55"></i><i style="--h:62"></i><i style="--h:78"></i><i style="--h:94"></i></div><div><h3>Grow on Google.</h3><p>A monthly report on visits and searches, plus two Google profile posts a month on the Care Plan.</p></div></div>
  </div>
</div></section>

<section class="faq" id="faq"><div class="wrap fqgrid">
  <div class="side"><span class="eyebrow">FAQ</span><h2 class="rise" style="margin-top:12px">Questions<br><span class="soft">owners ask.</span></h2><p class="lead">Still have a question? Ask us directly and we'll answer within one business day.</p>{btn("btn-navy", "Ask a question", "#contact")}</div>
  <div class="qs" id="qs">{faq_html}</div>
</div></section>

<section class="studio" id="studio"><div class="pin">
  <div class="word" aria-hidden="true"><span>Brass</span>{LOGO}<span>Awning</span></div>
  <div class="sub" aria-hidden="true"><span>Web studio · Toronto</span><span>From first call to launch</span></div>
  <div class="grow" id="grow"><div class="in">
    <span class="pills"><i></i><i></i><i></i>Websites built for real businesses</span>
    <h2>Have a business?<br><span class="sil">Let's get it online.</span></h2>
    <p>Book a free 15-minute call. No commitment. We reply within one business day.</p>
    <div class="ctas">{btn("btn-lunar", "Book a free call", "#contact")}<a class="btn btn-ghost" href="mailto:info@brassawning.com">Send a message {ARR}</a></div>
  </div></div>
</div></section>

<section class="contact" id="contact"><div class="wrap cgrid">
  <div><span class="eyebrow">Free quote</span><h2 class="rise" style="margin-top:12px">Let's get your<br><span class="soft">business online.</span></h2><p class="lead" style="margin-top:16px">Tell us a little about your business. We'll reply within one business day with a fixed price and a timeline.</p><a class="mail" href="mailto:info@brassawning.com">info@brassawning.com</a></div>
  <form id="quote" novalidate>
    <div class="field"><input id="n" name="name" placeholder=" " autocomplete="name" required><label for="n">Your name</label></div>
    <div class="field"><input id="b" name="business" placeholder=" " autocomplete="organization" required><label for="b">Business name</label></div>
    <div class="field sel"><select id="p" name="plan"><option>Business Online</option><option>Restaurant setup (Business Online)</option><option>Starter Website</option><option>Care Plan</option><option>Business Online + Launch Content Kit</option><option>Business Online + Google review requests</option><option>Business Online + Appointment reminders</option><option>Business Online + AI assistant</option><option>Business Online + Growth Bundle</option><option>Not sure yet</option></select><label for="p">Plan</label></div>
    <div class="field"><textarea id="m" name="message" placeholder=" "></textarea><label for="m">What do you need?</label></div>
    <p class="err" id="err" role="status"></p>
    <button class="btn btn-navy" type="submit" style="justify-self:start"><span class="t">Send my request</span><span class="arr">{ARR}</span></button>
    <span class="formnote">Free, with no obligation. Sending opens your email app with your details filled in.</span>
  </form>
</div></section>
</main>

<footer class="foot">
  <div class="wrap ftop">
    <div><a class="brand" href="/">{LOGO_L}Brass Awning</a><p>Websites, booking dashboards and Google setup for small businesses in Toronto and beyond.</p>{btn("btn-lunar", "Book a free call", "#contact")}</div>
    <nav aria-label="Studio"><h4>Studio</h4><a href="#work">Work</a><a href="#included">Services</a><a href="#process">Process</a><a href="#plans">Plans</a><a href="about.html">About</a></nav>
    <nav aria-label="Who it's for"><h4>Who it's for</h4><a href="websites-for-restaurants.html">Restaurants</a><a href="websites-for-salons.html">Salons + barbers</a><a href="websites-for-counsellors.html">Counsellors</a><a href="websites-for-cleaning-services.html">Cleaning services</a><a href="websites-for-contractors.html">Contractors</a></nav>
    <nav aria-label="Contact"><h4>Contact</h4><a href="mailto:info@brassawning.com">info@brassawning.com</a><a href="https://www.instagram.com/brassawning/" target="_blank" rel="noopener">Instagram</a><a href="https://techbydave.com">TechByDave</a></nav>
  </div>
  <div class="wrap fbase"><span>© <span class="year">2026</span> Brass Awning, Toronto, Canada</span><a href="#top">Back to top ↑</a></div>
  <div class="dotword" data-t="brass awning" aria-hidden="true">brass awning</div>
</footer>

<a class="mcta" id="mcta" href="#contact" aria-hidden="true" tabindex="-1"><span><b>Free quote, same day</b><small>From $349 · fixed price</small></span><span class="btn btn-lunar"><span class="t">Get started</span><span class="arr">{ARR}</span></span></a>
<div class="peekpos" hidden></div>
<script src="assets/v4.js?v=8"></script>
<script defer src="assets/micro.js?v=1"></script>
<script async src="https://dashboard.brassawning.com/t.js"></script>
</body>
</html>
'''
(root / "index.html").write_text(page.replace('<meta name="robots" content="noindex">\n', ""))
print("index.html", len(page), "bytes,", len(faqs), "FAQs")
