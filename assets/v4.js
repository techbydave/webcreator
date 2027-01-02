/* Motion kit options (assets/micro.js reads these when it loads) */
window.MI_OPTS = { tabs: ".v4nav ul", magnet: ".btn-navy, .btn-lunar", spot: ".plan, .qi, .wcard", count: ".cur", roll: ".cur" };
/* Brass Awning v4 interactions */
(() => {
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, k) => a + (b - a) * k;
const ease = (k) => 1 - Math.pow(1 - k, 3);
const prog = (el) => { const r = el.getBoundingClientRect(); return clamp(-r.top / (r.height - innerHeight)); };

/* ---------- inertial wheel scrolling (mouse + trackpad; touch stays native) ---------- */
const root = document.documentElement;
if (!reduced && matchMedia("(pointer: fine)").matches) {
  root.classList.add("smooth");
  let target = scrollY, current = scrollY, running = false, last = 0, mine = -1;
  const maxY = () => root.scrollHeight - innerHeight;
  const inner = (el, dy) => { for (; el && el !== document.body; el = el.parentElement) { if (el.matches("select,textarea,[data-native-scroll]")) return true; const st = getComputedStyle(el); if (/(auto|scroll)/.test(st.overflowY) && el.scrollHeight > el.clientHeight + 1 && (dy < 0 ? el.scrollTop > 0 : el.scrollTop + el.clientHeight < el.scrollHeight - 1)) return true; } return false; };
  const step = (t) => { const dt = last ? Math.min(64, t - last) : 16; last = t;
    current += (target - current) * (1 - Math.pow(1 - .085, dt / 16.67));
    if (Math.abs(target - current) < .3) current = target;
    mine = Math.round(current); scrollTo(0, current);
    if (current !== target) requestAnimationFrame(step); else { running = false; last = 0; } };
  addEventListener("wheel", (e) => { if (e.defaultPrevented || e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY) || inner(e.target, e.deltaY)) return;
    e.preventDefault(); const k = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? innerHeight : 1;
    if (!running) target = current = scrollY;
    target = clamp(target + e.deltaY * k, 0, maxY());
    if (!running) { running = true; requestAnimationFrame(step); } }, { passive: false });
  addEventListener("scroll", () => { if (running && Math.abs(scrollY - mine) > 2) { running = false; last = 0; } if (!running) target = current = scrollY; }, { passive: true });
  // in-page links glide with the same easing
  document.addEventListener("click", (e) => { const a = e.target.closest('a[href^="#"]'); if (!a) return; const el = a.getAttribute("href") === "#top" ? document.body : document.querySelector(a.getAttribute("href")); if (!el) return;
    e.preventDefault(); target = clamp(el.getBoundingClientRect().top + scrollY - (el === document.body ? 0 : 20), 0, maxY()); current = scrollY; if (!running) { running = true; requestAnimationFrame(step); } history.replaceState(null, "", a.getAttribute("href")); });
}

/* ---------- headings rise word by word; blocks reveal ---------- */
$$(".rise").forEach((h) => {
  const walk = (n) => [...n.childNodes].forEach((c) => {
    if (c.nodeType === 3) { const f = document.createDocumentFragment(); c.nodeValue.split(/(\s+)/).forEach((w) => { if (!w) return; if (/^\s+$/.test(w)) f.append(w); else { const o = document.createElement("span"); o.className = "w"; const i = document.createElement("span"); i.textContent = w; o.append(i); f.append(o); } }); c.replaceWith(f); }
    else if (c.nodeType === 1 && c.tagName !== "BR") walk(c);
  });
  walk(h); $$(".w>span", h).forEach((s, i) => (s.style.transitionDelay = i * 60 + "ms"));
});
const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }), { threshold: .15, rootMargin: "0px 0px -6% 0px" });
$$(".rise,.rv,.after").forEach((el) => io.observe(el));
$$(".wcards .rv,.pgrid .rv,.agrid .rv").forEach((el, i) => (el.style.transitionDelay = (i % 3) * 90 + "ms"));

/* ---------- typed headline ---------- */
const typed = $("#typed");
if (typed && !reduced) {
  const words = ["launch.", "website.", "bookings.", "Google.", "launch."]; let wi = 0, ci = words[0].length, del = true, wait = 1700;
  const tick = () => {
    const w = words[wi];
    if (wait > 0) { wait -= 60; return setTimeout(tick, 60); }
    if (del) { ci--; typed.textContent = w.slice(0, ci); if (ci === 0) { del = false; wi = (wi + 1) % (words.length - 1); } setTimeout(tick, 45); }
    else { const nw = words[wi]; ci++; typed.textContent = nw.slice(0, ci); if (ci === nw.length) { del = true; wait = 1800; } setTimeout(tick, 85); }
  };
  setTimeout(tick, 1200);
}

/* ---------- hero strip: a fan of devices that spreads as you scroll ---------- */
const track = $("#track"), cards = track ? $$(".card3", track) : [];
let mx = 0, smx = 0;
addEventListener("pointermove", (e) => { mx = e.clientX / innerWidth - .5; }, { passive: true });
function layoutStrip(t, sp) {
  const W = track.clientWidth, H = track.clientHeight, n = cards.length, mid = (n - 1) / 2;
  const base = Math.min(H * .78, 300), gap = Math.min(W / (n - .5), 230) * (1 + sp * .12);
  cards.forEach((c, i) => {
    const d = i - mid, k = c.classList.contains("phone") ? .5 : c.classList.contains("laptop") ? 1.25 : .78;
    const h = base * (c.classList.contains("laptop") ? .72 : 1) * (1 - Math.abs(d) * .045), w = c.classList.contains("laptop") ? h * 1.55 : h * k;
    const drift = reduced ? 0 : Math.sin(t / 2400 + i) * 6;
    const intro = reduced ? 1 : ease(clamp((t - t0 - 500 - Math.abs(d) * 90) / 1400));
    c.style.opacity = intro;
    const x = d * gap + smx * -40 * (1 + Math.abs(d) * .2), y = Math.pow(Math.abs(d), 1.6) * 7 * (1 - sp * .6) + drift - sp * 30;
    const ry = d * -7 * (1 - sp * .5) + smx * 8, rz = d * 1.4 * (1 - sp);
    c.style.width = w + "px"; c.style.height = h + "px";
    c.style.transform = `translate(-50%,-50%) translate3d(${x}px,${y + (1 - intro) * 220}px,${-Math.abs(d) * 40}px) rotateY(${ry}deg) rotateZ(${rz}deg)`;
    c.style.zIndex = 20 - Math.round(Math.abs(d) * 2);
  });
}

/* ---------- statement lights up word by word ---------- */
const stmt = $("#stmt"); let sw = [];
if (stmt) { const words = stmt.textContent.split(" "); stmt.innerHTML = words.map((w) => `<span class="sw">${w}</span>`).join(" "); sw = $$(".sw", stmt); }

/* ---------- services: hover preview follows the cursor ---------- */
const peek = $("#peek"), pimgs = peek ? $$("img", peek) : []; let px = 0, py = 0, tx = 0, ty = 0;
$$(".srow").forEach((r) => {
  r.addEventListener("pointerenter", () => { if (!peek) return; peek.classList.add("on"); pimgs.forEach((im, i) => im.classList.toggle("on", i === +r.dataset.img)); });
  r.addEventListener("pointerleave", () => peek && peek.classList.remove("on"));
});
addEventListener("pointermove", (e) => { tx = e.clientX + 24; ty = e.clientY - 140; }, { passive: true });

/* ---------- process: the path draws as you scroll, stops light up ---------- */
const proc = $("#process"), pline = $("#pline"), pbox = $("#pathbox"), stops = $$(".stop"), dayn = $("#dayn");
const STOP_AT = [.02, .26, .5, .78, .985], DAYS = ["Day 1", "Day 2", "Day 5", "Day 12", "Day 14"];
let plen = 0;
function placeStops() {
  if (!pline || innerWidth <= 900) { stops.forEach((s) => { s.style.left = s.style.top = ""; s.classList.remove("left", "up", "down"); }); return; }
  plen = pline.getTotalLength(); pline.style.strokeDasharray = plen;
  const vb = { w: 800, h: 600 }, bw = pbox.clientWidth, bh = pbox.clientHeight;
  stops.forEach((s, i) => { const p = pline.getPointAtLength(plen * STOP_AT[i]); const x = p.x / vb.w * bw, y = p.y / vb.h * bh;
    s.style.left = x + "px"; s.style.top = y + "px"; s.classList.toggle("left", i === 0 || i === 2); s.classList.toggle("up", i === 3); s.classList.toggle("down", i === 4); });
}

/* ---------- lanyard badge: a damped pendulum you can grab ---------- */
const lan = $("#lanyard"), badge = $("#badge"), cord = $("#cord");
let ang = 0, vel = 0, drag = null, lastSY = scrollY, sv = 0;
if (badge) {
  badge.addEventListener("pointerdown", (e) => { drag = { x: e.clientX }; badge.setPointerCapture(e.pointerId); badge.style.cursor = "grabbing"; });
  badge.addEventListener("pointermove", (e) => { if (!drag) return; const r = lan.getBoundingClientRect(); const ax = r.left + r.width / 2; ang = clamp(Math.atan2(e.clientX - ax, 300) * 1.2, -.9, .9); vel = 0; });
  const up = () => { drag = null; badge.style.cursor = ""; };
  badge.addEventListener("pointerup", up); badge.addEventListener("pointercancel", up);
}
function swing(dt) {
  if (!badge) return;
  if (!drag) { const acc = -9 * Math.sin(ang) - 1.6 * vel - sv * .0009 + (smx * .25 - ang) * .6; vel += acc * dt; ang += vel * dt; }
  ang = clamp(ang, -1, 1);
  const L = clamp(lan.clientHeight - 380, 130, 300), w = lan.clientWidth, top = 0, ax = w / 2, bx = ax + Math.sin(ang) * L, by = top + Math.cos(ang) * L - 34;
  badge.style.left = bx + "px"; badge.style.top = (by + 34) + "px"; badge.style.transform = `rotate(${-ang * 57.3 * .85}deg)`;
  badge.style.transformOrigin = "50% 0";
  const sag = 30 * (1 - Math.abs(ang));
  cord.setAttribute("d", `M ${ax - 34} ${top - 10} Q ${(ax + bx) / 2 - 20} ${by / 2 + sag} ${bx - 8} ${by + 6} M ${ax + 34} ${top - 10} Q ${(ax + bx) / 2 + 20} ${by / 2 + sag} ${bx + 8} ${by + 6}`);
}

/* ---------- promise rotator ---------- */
const prom = $("#prom"), pdots = $$("#pdots button"); let pi = 0, ptimer;
const showP = (i) => { pi = i; $$("span", prom).forEach((s, k) => s.classList.toggle("on", k === i)); pdots.forEach((d, k) => d.classList.toggle("on", k === i)); };
pdots.forEach((d, i) => d.addEventListener("click", () => { showP(i); clearInterval(ptimer); ptimer = setInterval(() => showP((pi + 1) % pdots.length), 4200); }));
if (prom && !reduced) ptimer = setInterval(() => showP((pi + 1) % pdots.length), 4200);

/* ---------- FAQ ---------- */
$$(".qi button").forEach((b) => b.addEventListener("click", () => { const q = b.parentElement, open = !q.classList.contains("open"); q.classList.toggle("open", open); b.setAttribute("aria-expanded", String(open)); }));

/* ---------- plans pick the form option; quote form sends to the dashboard ---------- */
$$("[data-plan]").forEach((a) => a.addEventListener("click", () => { const p = $("#p"); if (p) p.value = a.dataset.plan; }));
const QUOTE_URL = "https://cumnaymqcdhfsnklcsbx.supabase.co/functions/v1/ba-quote", loadedAt = Date.now();
$("#quote")?.addEventListener("submit", async (e) => {
  e.preventDefault(); const f = e.target, err = $("#err"), btn = f.querySelector('button[type="submit"]');
  const need = (el, msg) => { err.textContent = msg; el.focus(); return false; };
  const digits = f.phone.value.replace(/\D/g, "");
  if (!f.name.value.trim()) return need(f.name, "Please add your name.");
  if (!f.business.value.trim()) return need(f.business, "Please add your business name.");
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(f.email.value.trim())) return need(f.email, "Please add a valid email address.");
  if (digits.length < 10 || digits.length > 15) return need(f.phone, "Please add a phone number with area code.");
  err.textContent = ""; btn.disabled = true; btn.querySelector(".t").textContent = "Sending…";
  const data = { name: f.name.value, business: f.business.value, email: f.email.value, phone: f.phone.value, plan: f.plan.value, message: f.message.value, website: f.website?.value || "", page: location.pathname, t: Date.now() - loadedAt };
  try {
    const r = await fetch(QUOTE_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) });
    const j = await r.json().catch(() => ({}));
    if (!r.ok || !j.ok) throw new Error(j.error || "We couldn't send that. Please email info@brassawning.com.");
    f.classList.add("sent");
    f.innerHTML = `<div class="done" role="status"><span class="tick" aria-hidden="true">✓</span><h3>Thanks, ${f.name.value.trim().split(" ")[0].replace(/[<>&"]/g, "")}. We've got your request.</h3><p>We'll reply within one business day with a fixed price and a timeline. Need us sooner? Email <a href="mailto:info@brassawning.com">info@brassawning.com</a>.</p></div>`;
  } catch (x) {
    err.textContent = x.message || "We couldn't send that. Please email info@brassawning.com.";
    btn.disabled = false; btn.querySelector(".t").textContent = "Send my request";
  }
});

/* ---------- nav: hides on the way down, active section ---------- */
const nav = $(".v4nav"), links = $$(".v4nav ul a"), mcta = $("#mcta");
const secs = links.map((a) => { const h = a.getAttribute("href") || ""; return /^#[\w-]+$/.test(h) ? $(h) : null; }).filter(Boolean);
let lastY = scrollY;

/* ---------- one frame loop ---------- */
let prevT = performance.now(), sy = scrollY, pp = 0, gg = 0, spread = 0; const t0 = performance.now();
function frame(t) {
  const real = Math.min(.5, (t - prevT) / 1000), dt = Math.min(.033, real); prevT = t;
  const damp = (k) => 1 - Math.pow(1 - k, real * 60);
  smx = lerp(smx, mx, Math.min(1, .06 * real * 60));
  const y = scrollY;
  sv = lerp(sv, y - lastSY, .2); lastSY = y;
  sy = lerp(sy, y, 1 - Math.pow(1 - .14, dt * 60));
  if (track) { spread = lerp(spread, clamp(y / (innerHeight * .9)), damp(.08)); layoutStrip(t, spread); }
  if (sw.length) { const r = stmt.getBoundingClientRect(); const k = clamp((innerHeight * .85 - r.top) / (r.height + innerHeight * .45)); const n = Math.round(k * sw.length); sw.forEach((s, i) => s.classList.toggle("lit", i < n)); }
  if (peek) { px = lerp(px, tx, .12); py = lerp(py, ty, .12); peek.style.transform = `translate(${px}px,${py}px)`; }
  if (proc && innerWidth > 900 && plen) { pp = lerp(pp, clamp((prog(proc) - .05) / .85), damp(.07)); const p = pp; pline.style.strokeDashoffset = plen * (1 - p); let last = 0; stops.forEach((s, i) => { const on = p >= STOP_AT[i] - .01; s.classList.toggle("on", on); if (on) last = i; }); if (dayn) dayn.textContent = DAYS[last]; }
  if (proc && innerWidth <= 900) stops.forEach((s) => { const r = s.getBoundingClientRect(); s.classList.toggle("on", r.top < innerHeight * .75); });
  swing(dt);
  const studio = $("#studio"), grow = $("#grow");
  if (studio && innerWidth > 700) { gg = lerp(gg, ease(clamp(prog(studio) / .75)), damp(.08)); const g = gg; grow.style.setProperty("--g", lerp(.16, 1, g)); grow.style.setProperty("--gi", clamp((g - .7) / .3)); }
  if (nav) { const down = y > lastY + 2, upw = y < lastY - 2; if (down && y > 300) nav.classList.add("hide"); else if (upw || y < 300) nav.classList.remove("hide"); }
  lastY = y;
  if (mcta) mcta.classList.toggle("show", y > innerHeight * .8 && (innerHeight + y) < document.body.scrollHeight - 900);
  let cur = secs[0]; secs.forEach((s) => { if (s.getBoundingClientRect().top < innerHeight * .4) cur = s; });
  if (cur) links.forEach((a) => { if (a.getAttribute("href").startsWith("#")) a.classList.toggle("on", a.getAttribute("href") === "#" + cur.id); });
  requestAnimationFrame(frame);
}
addEventListener("resize", placeStops);
addEventListener("load", placeStops);
placeStops();
requestAnimationFrame(frame);
$$(".year").forEach((y) => (y.textContent = new Date().getFullYear()));
})();

/* ---------- currency switcher (same rules as the rest of the site) ---------- */
(() => {
  const CUR = [["USD","$"],["CAD","$"],["GBP","£"],["EUR","€"],["AUD","$"],["GHS","₵"],["NGN","₦"]];
  const FALLBACK = { USD: 1, CAD: 1.38, GBP: 0.75, EUR: 0.87, AUD: 1.43, GHS: 11.2, NGN: 1375 };
  const FIXED = { CAD: { 349: 479, 899: 1249, 39: 55, 40: 55, 75: 99, 35: 49, 150: 199, 120: 159, 199: 279, 79: 109, 149: 199, 249: 339, 58: 88, 590: 790, 1490: 1990, 59: 79, 99: 139, 299: 399, 250: 349 } };
  let rates = { ...FALLBACK }, live = false;
  const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  const guess = () => { const tz = (Intl.DateTimeFormat().resolvedOptions().timeZone || "");
    if (/^America\/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|St_Johns|Regina|Moncton|Montreal|Whitehorse|Yellowknife|Iqaluit)/.test(tz)) return "CAD";
    if (tz === "Europe/London") return "GBP"; if (/^Europe\//.test(tz)) return "EUR"; if (/^Australia\//.test(tz)) return "AUD";
    if (tz === "Africa/Accra") return "GHS"; if (tz === "Africa/Lagos") return "NGN"; return "USD"; };
  let code = store.get("wc-cur"); if (!CUR.some(([c]) => c === code)) code = guess();
  const skip = /^(SCRIPT|STYLE|TEXTAREA|OPTION|SELECT|NOSCRIPT)$/;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (/\$\d/.test(n.nodeValue) && !skip.test(n.parentNode.nodeName) && !n.parentNode.closest(".cur,[data-fixed]")) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT });
  const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
  nodes.forEach((n) => { const frag = document.createDocumentFragment(); let last = 0; const s = n.nodeValue;
    s.replace(/(?<!CA|US)\$(\d[\d,]*)/g, (m, num, i) => { frag.append(s.slice(last, i)); const sp = document.createElement("span"); sp.className = "cur"; sp.dataset.usd = num.replace(/,/g, ""); sp.textContent = m; frag.append(sp); last = i + m.length; });
    frag.append(s.slice(last)); n.replaceWith(frag); });
  const prices = [...document.querySelectorAll(".cur")];
  const nice = (v) => { if (v < 100) return Math.round(v); const step = Math.pow(10, Math.floor(Math.log10(v)) - 1) / 2; return Math.round(v / step) * step; };
  const fmt = (v, c) => { try { return new Intl.NumberFormat("en", { style: "currency", currency: c, maximumFractionDigits: 0, minimumFractionDigits: 0, currencyDisplay: (c === "CAD" || c === "AUD") ? "symbol" : "narrowSymbol" }).format(v); } catch (e) { return c + " " + Math.round(v).toLocaleString("en"); } };
  const render = () => { const r = rates[code] || 1;
    prices.forEach((el) => { const usd = +el.dataset.usd, fixed = FIXED[code] && FIXED[code][usd]; const txt = code === "USD" ? "$" + usd.toLocaleString("en") : fmt(fixed || nice(usd * r), code); el.textContent = txt;
      const big = el.closest(".price b"); el.style.fontSize = big && txt.length > 6 ? (6.4 / txt.length).toFixed(2) + "em" : ""; });
    document.querySelectorAll(".curnote").forEach((el) => { el.innerHTML = code === "USD" ? "Prices in USD." : FIXED[code] ? `Prices in ${code === "CAD" ? "Canadian dollars" : code}.` : `Prices shown in ${code}, converted from USD at ${live ? "today's" : "a recent"} exchange rate and rounded. Your quote confirms the exact price.`; });
    document.querySelectorAll(".cursel").forEach((s) => (s.value = code)); };
  const navBtn = document.querySelector(".v4nav > .btn");
  if (navBtn) { const wrap = document.createElement("label"); wrap.className = "curpick";
    wrap.innerHTML = `<span class="sr">Currency</span><select class="cursel" id="cur-top">${CUR.map(([c, sym]) => `<option value="${c}">${c} ${sym}</option>`).join("")}</select>`;
    wrap.querySelector("select").addEventListener("change", (e) => { code = e.target.value; store.set("wc-cur", code); render(); }); navBtn.before(wrap); }
  render();
  const apply = (data) => { CUR.forEach(([c]) => { if (data && data[c]) rates[c] = data[c]; }); live = true; render(); };
  let cached = null; try { cached = JSON.parse(store.get("wc-rates") || "null"); } catch (e) {}
  if (cached && Date.now() - cached.t < 432e5) apply(cached.r);
  else if (window.fetch) { const ctl = window.AbortController ? new AbortController() : null; if (ctl) setTimeout(() => ctl.abort(), 5000);
    fetch("https://open.er-api.com/v6/latest/USD", ctl ? { signal: ctl.signal } : {}).then((r) => r.json()).then((d) => { if (d && d.result === "success" && d.rates) { store.set("wc-rates", JSON.stringify({ t: Date.now(), r: d.rates })); apply(d.rates); } }).catch(() => {}); }
})();
