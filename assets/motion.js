/* Brass Awning: scroll motion layer.
   Adds smooth wheel scrolling, a progress line, scroll-scrubbed reveals,
   image drift, the 3D hero tilt, the rising "Hello" and magnetic buttons.
   It only adds to site.js and is skipped entirely for reduced motion. */
(() => {
const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
if (reduced) return;
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const root = document.documentElement;
const fine = matchMedia("(pointer: fine)").matches;
root.classList.add("motion");

/* ---------- progress line ---------- */
const bar = document.createElement("div");
bar.className = "sprog"; bar.setAttribute("aria-hidden", "true");
document.body.append(bar);

/* ---------- smooth wheel scrolling (mouse and trackpad, not touch) ---------- */
if (fine) {
  let target = scrollY, current = scrollY, running = false, last = 0, mine = -1;
  const maxY = () => root.scrollHeight - innerHeight;
  const locked = () => getComputedStyle(root).overflow === "hidden" || getComputedStyle(document.body).overflow === "hidden";
  const canScroll = (el, dy) => {
    for (; el && el !== document.body && el !== root; el = el.parentElement) {
      if (el.matches("select,textarea,dialog,[data-native-scroll]")) return true;
      const s = getComputedStyle(el);
      if (/(auto|scroll)/.test(s.overflowY) && el.scrollHeight > el.clientHeight + 1) {
        if (dy < 0 ? el.scrollTop > 0 : el.scrollTop + el.clientHeight < el.scrollHeight - 1) return true;
      }
    }
    return false;
  };
  const step = (t) => {
    const dt = last ? Math.min(64, t - last) : 16; last = t;
    current += (target - current) * (1 - Math.pow(1 - 0.12, dt / 16.67));
    if (Math.abs(target - current) < 0.4) current = target;
    mine = Math.round(current);
    window.scrollTo({ top: current, behavior: "instant" });
    if (current !== target) requestAnimationFrame(step); else { running = false; last = 0; }
  };
  addEventListener("wheel", (e) => {
    if (e.defaultPrevented || e.ctrlKey || locked()) return;
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    if (canScroll(e.target, e.deltaY)) return;
    e.preventDefault();
    const k = e.deltaMode === 1 ? 16 : e.deltaMode === 2 ? innerHeight : 1;
    if (!running) { target = current = scrollY; }
    target = clamp(target + e.deltaY * k, 0, maxY());
    if (!running) { running = true; requestAnimationFrame(step); }
  }, { passive: false });
  // Keyboard, scrollbar and in-page links take over cleanly.
  addEventListener("scroll", () => {
    if (running && Math.abs(scrollY - mine) > 2) { running = false; last = 0; }
    if (!running) target = current = scrollY;
  }, { passive: true });
}

/* ---------- scroll-scrubbed reveals ---------- */
const scrubSel = ".bento .tile, .ind, .plans .plan, .add.glass, .work .case, .case.glass, .chap, .val, .mcard, .faq .q, .cmp";
const scrubs = $$(scrubSel).filter((el) => !el.closest(".hz,.frame,.pnav"));
scrubs.forEach((el) => {
  el.classList.remove("rv", "reveal-up"); el.classList.add("scrub", "in");
  const sibs = [...el.parentElement.children];
  el._lag = (sibs.indexOf(el) % 3) * 0.07;
});

/* ---------- image drift inside frames ---------- */
const drifts = $$(".case .shot.web img, .case-shot img").filter((im, i, a) => a.indexOf(im) === i);
drifts.forEach((im) => im.classList.add("drift"));

/* ---------- big "Hello": letters rise ---------- */
const words = $$(".bigword");
words.forEach((w) => {
  const t = w.textContent.trim(); w.setAttribute("aria-hidden", "true");
  w.innerHTML = [...t].map((ch, i) => `<span class="lt" style="--i:${i}">${ch === " " ? "&nbsp;" : ch}</span>`).join("");
  w._lts = $$(".lt", w);
});

/* ---------- dark "how it works" panel opens up ---------- */
const nights = $$(".hz.night");

/* ---------- one frame loop for all of it ---------- */
let ticking = false;
const frame = () => {
  ticking = false;
  const vh = innerHeight;
  const toEnd = clamp(1 - (root.scrollHeight - vh - scrollY) / (vh * .3)); // everything settles at the bottom of the page
  scrubs.forEach((el) => {
    const r = el.getBoundingClientRect();
    if (r.top > vh * 1.2 || r.bottom < -vh * .2) { if (r.bottom < 0 && el._e !== 1) { el._e = 1; el.style.setProperty("--e", 1); } return; }
    const e = Math.max(toEnd, clamp((vh - r.top) / (vh * .42) - el._lag * 3));
    if (Math.abs((el._e ?? -1) - e) > .002) { el._e = e; el.style.setProperty("--e", e.toFixed(3)); }
  });
  drifts.forEach((im) => {
    const box = im.parentElement.getBoundingClientRect();
    if (box.bottom < 0 || box.top > vh) return;
    const p = ((box.top + box.height / 2) - vh / 2) / vh; // -0.5 .. 0.5 across the screen
    im.style.setProperty("--py", (p * -9).toFixed(2));
  });
  words.forEach((w) => {
    const r = w.parentElement.getBoundingClientRect();
    const p = clamp((vh - r.top) / (r.height * .9));
    w._lts.forEach((l, i) => l.style.setProperty("--l", clamp(p * 1.6 - i * .12).toFixed(3)));
  });
  nights.forEach((n) => {
    const r = n.getBoundingClientRect();
    n.style.setProperty("--nx", clamp((vh - r.top) / (vh * .85)).toFixed(3));
  });
};
const tick = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
addEventListener("scroll", tick, { passive: true });
addEventListener("resize", tick);
frame();

/* ---------- magnetic buttons and a light that follows the pointer ---------- */
if (fine) {
  $$(".btn-blue, .btn-white, .next, .case .arrow, .pnav .btn").forEach((b) => {
    b.classList.add("mag");
    b.addEventListener("pointermove", (e) => {
      const r = b.getBoundingClientRect();
      const x = (e.clientX - r.left - r.width / 2) / r.width, y = (e.clientY - r.top - r.height / 2) / r.height;
      b.style.setProperty("--mx", (x * 10).toFixed(1) + "px"); b.style.setProperty("--my", (y * 8).toFixed(1) + "px");
    });
    b.addEventListener("pointerleave", () => { b.style.setProperty("--mx", "0px"); b.style.setProperty("--my", "0px"); });
  });
  $$(".glass.tile, .plan, .ind, .add.glass, .case, .chap, .val.glass").forEach((c) => {
    if (getComputedStyle(c).backgroundImage !== "none") return; // keep cards that already have a gradient
    c.classList.add("spot");
    c.addEventListener("pointermove", (e) => {
      const r = c.getBoundingClientRect();
      c.style.setProperty("--sx", (e.clientX - r.left) + "px"); c.style.setProperty("--sy", (e.clientY - r.top) + "px");
    });
  });
}
})();
