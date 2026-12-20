/* Brass Awning: one script for every page.
   Menus, the client-site switcher, the quote bag, prices in the visitor's
   currency, the OPEN sign and the quote form. Every part checks that its
   elements exist, so pages without them are fine. */
(() => {
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
const store = {
  get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
  set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} },
};
$$(".year").forEach((el) => (el.textContent = new Date().getFullYear()));

/* ---------- services menu (desktop) ---------- */
const megaBtn = $("#mega-btn"), mega = $("#mega");
const setMega = (open) => {
  if (!megaBtn) return;
  megaBtn.setAttribute("aria-expanded", String(open));
  mega.classList.toggle("open", open);
};
megaBtn?.addEventListener("click", () => setMega(megaBtn.getAttribute("aria-expanded") !== "true"));
mega?.addEventListener("click", (e) => { if (e.target.closest("a")) setMega(false); });
document.addEventListener("click", (e) => { if (mega?.classList.contains("open") && !e.target.closest("#mega,#mega-btn")) setMega(false); });

/* ---------- full-screen menu (phones) ---------- */
const menuBtn = $("#menu-btn"), sheet = $("#sheet");
const setSheet = (open) => {
  if (!menuBtn) return;
  menuBtn.setAttribute("aria-expanded", String(open));
  menuBtn.setAttribute("aria-label", open ? "Close menu" : "Open menu");
  sheet.classList.toggle("open", open);
  sheet.inert = !open;
  document.documentElement.style.overflow = open ? "hidden" : "";
};
if (sheet) sheet.inert = true;
menuBtn?.addEventListener("click", () => setSheet(menuBtn.getAttribute("aria-expanded") !== "true"));
sheet?.addEventListener("click", (e) => { if (e.target.closest("a")) setSheet(false); });

/* ---------- client-site switcher in the hero ---------- */
const picker = $("#picker");
if (picker) {
  const btns = $$("button", picker), shots = $$(".phone .scr img"), dots = $$(".dots i");
  const cap = $("#stage-cap"), num = $("#stage-num"), chip = $("#chip-text");
  let i = 0, timer = null;
  const show = (n, user) => {
    i = (n + btns.length) % btns.length;
    btns.forEach((b, k) => b.setAttribute("aria-pressed", String(k === i)));
    shots.forEach((im, k) => im.classList.toggle("on", k === i));
    dots.forEach((d, k) => d.classList.toggle("on", k === i));
    const b = btns[i];
    if (cap) cap.innerHTML = `${b.dataset.cap} <a class="link" href="${b.dataset.href}">${b.dataset.more}</a>`;
    if (num) num.innerHTML = `${String(i + 1).padStart(2, "0")} <span>/ ${String(btns.length).padStart(2, "0")}</span>`;
    if (chip) chip.innerHTML = `<b>${b.dataset.chip}</b>${b.dataset.chipsub}`;
    if (user) stop();
  };
  const stop = () => { clearInterval(timer); timer = null; };
  const play = () => { if (!reduced && !timer) timer = setInterval(() => show(i + 1), 5200); };
  btns.forEach((b, k) => b.addEventListener("click", () => show(k, true)));
  picker.addEventListener("focusin", stop);
  document.addEventListener("visibilitychange", () => (document.hidden ? stop() : play()));
  show(0); play();
}

/* ---------- prices in the visitor's currency ----------
   Prices are written in USD. Every "$123" on the page is wrapped so it can be
   shown in CAD (fixed prices Dave bills in) or converted for other currencies. */
const CUR = [["USD", "$"], ["CAD", "$"], ["GBP", "£"], ["EUR", "€"], ["AUD", "$"], ["GHS", "₵"], ["NGN", "₦"]];
const RATES = { USD: 1, CAD: 1.38, GBP: 0.75, EUR: 0.87, AUD: 1.43, GHS: 11.2, NGN: 1375 };
const FIXED = { CAD: { 349: 479, 899: 1249, 39: 55, 40: 55, 75: 99, 35: 49, 150: 199, 120: 159, 199: 279, 79: 109, 149: 209, 249: 339, 58: 88, 1248: 1739 } };
const guess = () => {
  const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
  if (/^America\/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|St_Johns|Regina|Moncton|Montreal|Whitehorse|Yellowknife|Iqaluit)/.test(tz)) return "CAD";
  if (tz === "Europe/London") return "GBP";
  if (/^Europe\//.test(tz)) return "EUR";
  if (/^Australia\//.test(tz)) return "AUD";
  if (tz === "Africa/Accra") return "GHS";
  if (tz === "Africa/Lagos") return "NGN";
  return "USD";
};
let code = store.get("wc-cur");
if (!CUR.some(([c]) => c === code)) code = guess();
const nice = (v) => { if (v < 100) return Math.round(v); const step = Math.pow(10, Math.floor(Math.log10(v)) - 1) / 2; return Math.round(v / step) * step; };
const money = (usd) => {
  if (code === "USD") return "$" + usd.toLocaleString("en");
  const v = (FIXED[code] && FIXED[code][usd]) || nice(usd * (RATES[code] || 1));
  try { return new Intl.NumberFormat("en", { style: "currency", currency: code, maximumFractionDigits: 0, minimumFractionDigits: 0, currencyDisplay: code === "CAD" || code === "AUD" ? "symbol" : "narrowSymbol" }).format(v); }
  catch (e) { return code + " " + Math.round(v).toLocaleString("en"); }
};
{
  const skip = /^(SCRIPT|STYLE|TEXTAREA|OPTION|SELECT|NOSCRIPT)$/;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, {
    acceptNode: (n) => (/\$\d/.test(n.nodeValue) && !skip.test(n.parentNode.nodeName) && !n.parentNode.closest(".usd,[data-nocur]")) ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT });
  const nodes = []; while (walker.nextNode()) nodes.push(walker.currentNode);
  nodes.forEach((n) => {
    const frag = document.createDocumentFragment(), s = n.nodeValue; let last = 0;
    s.replace(/\$(\d[\d,]*)/g, (m, num, at) => {
      frag.append(s.slice(last, at));
      const sp = document.createElement("span"); sp.className = "usd"; sp.dataset.usd = num.replace(/,/g, ""); sp.textContent = m;
      frag.append(sp); last = at + m.length;
    });
    frag.append(s.slice(last)); n.replaceWith(frag);
  });
}
const renderPrices = () => {
  $$(".usd").forEach((el) => (el.textContent = money(+el.dataset.usd)));
  $$(".curnote").forEach((el) => (el.textContent = code === "USD" ? "Prices in US dollars." : FIXED[code] ? "Prices in Canadian dollars." : `Prices shown in ${code}, converted from US dollars and rounded. Your quote confirms the exact price.`));
  $$(".cur select").forEach((s) => (s.value = code));
  document.documentElement.dataset.currency = code;
};
$$(".cur select").forEach((s) => {
  s.innerHTML = CUR.map(([c, sym]) => `<option value="${c}">${c} ${sym}</option>`).join("");
  s.addEventListener("change", () => { code = s.value; store.set("wc-cur", code); renderPrices(); renderQuote(); });
});

/* ---------- the quote bag ---------- */
const CAT = {
  starter:   { n: "Starter Website", usd: 349, plan: 1 },
  business:  { n: "Business Online", usd: 899, plan: 1, sub: "Website, booking, dashboard, Google, email, print" },
  care:      { n: "Care Plan", usd: 39, per: "month" },
  launch:    { n: "Launch Content Kit", usd: 199, sub: "First month of Instagram" },
  reviews:   { n: "Google review requests", usd: 79, in: "bundle" },
  reminders: { n: "Appointment reminders", usd: 79, in: "bundle" },
  ai:        { n: "AI assistant", usd: 149, in: "bundle" },
  bundle:    { n: "Growth Bundle", usd: 249, sub: "Reviews, reminders and AI assistant" },
  page:      { n: "Extra page", usd: 40 },
  logo:      { n: "Logo design", usd: 75 },
  flyer:     { n: "Extra flyer", usd: 35 },
  rush:      { n: "Rush, half the time", usd: 150 },
  pay:       { n: "Online payments", usd: 120, from: 1 },
  website:   { n: "Website", need: "any" },
  google:    { n: "Google Business Profile", need: "any" },
  seo:       { n: "SEO tools", need: "any" },
  booking:   { n: "Online booking", need: "business" },
  dashboard: { n: "Business dashboard", need: "business" },
  email:     { n: "Professional email", need: "business" },
  print:     { n: "Flyers & business cards", need: "business" },
};
let quote = [];
try { quote = JSON.parse(store.get("ba-quote") || "[]").filter((k) => CAT[k]); } catch (e) { quote = []; }
const save = () => store.set("ba-quote", JSON.stringify(quote));
const has = (k) => quote.includes(k);
const toastEl = $("#toast");
let toastT;
const toast = (msg) => { if (!toastEl) return; toastEl.textContent = msg; toastEl.classList.add("on"); clearTimeout(toastT); toastT = setTimeout(() => toastEl.classList.remove("on"), 2200); };
const add = (k, quiet) => {
  if (has(k)) return;
  const it = CAT[k];
  if (it.in && has(it.in)) { toast(`${it.n} is already in your Growth Bundle`); return; }
  if (it.plan) quote = quote.filter((q) => !CAT[q].plan);
  if (k === "bundle") quote = quote.filter((q) => CAT[q].in !== "bundle");
  quote.push(k); save(); renderQuote();
  const bag = $("#bag-btn"); if (bag && !reduced) { bag.classList.remove("bump"); void bag.offsetWidth; bag.classList.add("bump"); }
  if (!quiet) toast(`Added ${it.n} to your quote`);
};
const remove = (k) => { quote = quote.filter((q) => q !== k); save(); renderQuote(); };
document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-add]"); if (!b) return;
  const k = b.dataset.add;
  if (has(k)) { remove(k); toast(`Removed ${CAT[k].n}`); } else add(k);
});

const drawer = $("#drawer"), scrim = $("#scrim");
let lastFocus = null;
const setDrawer = (open) => {
  if (!drawer) return;
  drawer.classList.toggle("open", open); scrim.classList.toggle("open", open);
  drawer.inert = !open;
  $$("[data-bag]").forEach((b) => b.setAttribute("aria-expanded", String(open)));
  document.documentElement.style.overflow = open ? "hidden" : "";
  if (open) { lastFocus = document.activeElement; setTimeout(() => $(".x", drawer)?.focus(), 60); }
  else if (lastFocus) lastFocus.focus();
};
if (drawer) drawer.inert = true;
$$("[data-bag]").forEach((b) => b.addEventListener("click", () => { setSheet(false); setDrawer(true); }));
scrim?.addEventListener("click", () => setDrawer(false));
$$("[data-close]").forEach((b) => b.addEventListener("click", () => setDrawer(false)));
drawer?.addEventListener("keydown", (e) => {
  if (e.key !== "Tab") return;
  const f = $$("button,a[href],select,input", drawer).filter((x) => x.offsetParent);
  if (!f.length) return;
  if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
  else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
});
document.addEventListener("keydown", (e) => {
  if (e.key !== "Escape") return;
  if (drawer?.classList.contains("open")) setDrawer(false);
  else if (sheet?.classList.contains("open")) setSheet(false);
  else if (mega?.classList.contains("open")) { setMega(false); megaBtn.focus(); }
});

const X = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>';
const lines = () => quote.map((k) => {
  const it = CAT[k];
  const p = it.usd ? (it.from ? "from " : "") + money(it.usd) + (it.per ? " a " + it.per : "") : (it.need === "business" ? "In Business Online" : "In every plan");
  return { k, it, p };
});
function renderQuote() {
  const n = quote.length;
  $$(".bag .n").forEach((el) => { el.textContent = n; el.classList.toggle("on", n > 0); });
  $$("[data-bag]").forEach((b) => b.setAttribute("aria-label", n ? `Your quote, ${n} item${n > 1 ? "s" : ""}` : "Your quote, empty"));
  $$("[data-add]").forEach((b) => {
    const on = has(b.dataset.add);
    b.setAttribute("aria-pressed", String(on));
    const t = $(".t", b); if (t) t.textContent = on ? (b.dataset.on || "Added to quote") : (b.dataset.off || "Add to quote");
  });
  const cnt = $("#q-count"); if (cnt) cnt.textContent = n ? `(${n})` : "";
  const body = $("#q-body"); if (!body) return;
  if (!n) {
    body.innerHTML = `<div class="empty"><p>Nothing here yet. Tap <b>Add to quote</b> on any service, plan or add-on, and it lands here with its price.</p><div class="btns"><a class="btn btn-ink" href="index.html#plans" data-close-go>See prices<span class="arr">${ARR}</span></a></div></div>`;
  } else {
    const L = lines();
    let html = `<ul class="items">` + L.map(({ k, it, p }) => `<li><span><b>${it.n}</b>${it.sub ? `<small>${it.sub}</small>` : ""}</span><span class="p">${p}</span><button type="button" data-rm="${k}" aria-label="Remove ${it.n}">${X}</button></li>`).join("") + `</ul>`;
    const needBiz = quote.some((k) => CAT[k].need === "business" || ["reviews", "reminders", "bundle"].includes(k)) && !has("business");
    const needAny = quote.some((k) => CAT[k].need === "any") && !has("starter") && !has("business");
    if (needBiz) html += `<div class="hint"><b>Booking, your dashboard, email and print come with Business Online.</b> Review requests and reminders work with its booking too.<br><button type="button" class="add" data-add="business"><span class="pl"></span><span class="t">Add Business Online, ${money(899)}</span></button></div>`;
    else if (needAny) html += `<div class="hint"><b>Pick a plan to go with it.</b> Starter (${money(349)}) covers a website, Google profile and basic SEO. Business Online (${money(899)}) adds booking, a dashboard and email.<br><button type="button" class="add" data-add="starter"><span class="pl"></span><span class="t">Add Starter</span></button> <button type="button" class="add" data-add="business"><span class="pl"></span><span class="t">Add Business Online</span></button></div>`;
    body.innerHTML = html;
  }
  const once = quote.reduce((s, k) => s + (CAT[k].usd && !CAT[k].per ? CAT[k].usd : 0), 0);
  const month = quote.reduce((s, k) => s + (CAT[k].per ? CAT[k].usd : 0), 0);
  const tot = $("#q-tot");
  if (tot) tot.innerHTML = `<div class="tot"><span>One-time estimate</span><b>${money(once)}</b></div>` + (month ? `<div class="tot m"><span>Monthly</span><b>${money(month)}</b></div>` : "");
  const picked = $("#picked");
  if (picked) {
    picked.hidden = !n;
    picked.innerHTML = n ? `<b>From your quote bag:</b><ul>${lines().map(({ it, p }) => `<li>${it.n}: ${p}</li>`).join("")}</ul>` : "";
  }
  const sel = $("#f-plan");
  if (sel && n) { if (has("business")) sel.value = "Business Online"; else if (has("starter")) sel.value = "Starter Website"; else if (has("care") && quote.length === 1) sel.value = "Care Plan"; }
}
const ARR = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
$("#q-body")?.addEventListener("click", (e) => {
  const r = e.target.closest("[data-rm]"); if (r) { remove(r.dataset.rm); return; }
  if (e.target.closest("[data-close-go]")) setDrawer(false);
});
$("#q-send")?.addEventListener("click", (e) => {
  setDrawer(false);
  if (!$("#contact")) return; // other pages follow the link to the home page form
  e.preventDefault();
  $("#contact").scrollIntoView({ behavior: reduced ? "auto" : "smooth" });
  setTimeout(() => $("#f-name")?.focus({ preventScroll: true }), reduced ? 0 : 700);
});

/* ---------- the quote form: opens the visitor's email app ---------- */
$("#quote")?.addEventListener("submit", (e) => {
  e.preventDefault();
  const f = e.target;
  if (!f.reportValidity()) return;
  const picked = quote.length ? "\n\nFrom my quote bag:\n" + lines().map(({ it, p }) => `- ${it.n}: ${p}`).join("\n") + `\n(${code})` : "";
  const body = `Name: ${f.name.value}\nBusiness: ${f.business.value}\nLooking for: ${f.plan.value}${picked}\n\n${f.message.value}`;
  location.href = `mailto:dave@techbydave.com?subject=${encodeURIComponent("Website quote: " + f.business.value)}&body=${encodeURIComponent(body)}`;
});

/* ---------- the OPEN sign ---------- */
const sign = $("#sign");
if (sign) {
  const set = (on) => { sign.setAttribute("aria-checked", String(on)); };
  sign.addEventListener("click", () => set(sign.getAttribute("aria-checked") !== "true"));
  if (!reduced && "IntersectionObserver" in window) {
    const io = new IntersectionObserver((es) => es.forEach((en) => { if (en.isIntersecting) { setTimeout(() => set(true), 500); io.disconnect(); } }), { threshold: .6 });
    io.observe(sign);
  } else set(true);
}

/* ---------- highlight the section you're in ---------- */
const navLinks = $$(".nav a[href*='#']").filter((a) => a.hash && document.querySelector(a.hash));
if (navLinks.length) {
  const io = new IntersectionObserver((es) => es.forEach((en) => {
    if (!en.isIntersecting) return;
    navLinks.forEach((a) => a.setAttribute("aria-current", String(a.hash === "#" + en.target.id)));
  }), { rootMargin: "-45% 0px -50% 0px" });
  navLinks.forEach((a) => io.observe(document.querySelector(a.hash)));
}

/* ---------- phone bar steps aside near the form and footer ---------- */
const mbar = $(".mbar");
if (mbar) {
  const ends = $$("#contact,.foot");
  const vis = new Set();
  const io = new IntersectionObserver((es) => { es.forEach((en) => (en.isIntersecting ? vis.add(en.target) : vis.delete(en.target))); mbar.classList.toggle("away", vis.size > 0); }, { threshold: .05 });
  ends.forEach((el) => io.observe(el));
}

renderPrices();
renderQuote();
})();
