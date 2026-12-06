// The shell: one slide at a time, tap to move, the nine slides of the Wrapped or the slides of a Blend opened from it.
import { D, load } from "./store.js";
import { toast, tools } from "./extras.js";
import { background } from "./bg.js";
import { PALETTES, RENDER, el } from "./slides.js";
import { blendDeck } from "./blend.js";

const phone = document.getElementById("phone");
const root = document.getElementById("slide");
const bars = document.getElementById("bars");
const hint = document.getElementById("hint");
const tag = document.getElementById("tag");
const paint = background(document.getElementById("bg"));

let deck = [];       // the slides being shown
let at = 0;
let blend = null;    // the key of the Blend that's open, or null for the Wrapped
let home = 0;        // the Wrapped slide a Blend was opened from
const states = new Map(); // what a slide remembers when you come back to it: a quiz answer, a reveal already seen
let held = null, locked = null, timers = [];

const ctx = {
  get state() {
    const key = `${blend ?? ""}|${at}`;
    if (!states.has(key)) states.set(key, {});
    return states.get(key);
  },
  /** The next forward tap goes to fn first; it returns true if it used the tap. */
  hold: (fn) => (held = fn),
  /** Forward taps are refused, with this said, until the slide draws again. */
  lock: (message) => (locked = message),
  timer: (fn, ms) => timers.push(setTimeout(fn, ms)),
  rerender: () => render(),
  openBlend,
  closeBlend,
};

function render() {
  timers.forEach(clearTimeout);
  timers = [];
  held = locked = null;
  const slide = deck[at];
  const p = PALETTES[slide.p || slide.kind] || PALETTES.open;
  for (const key of ["ink", "paper", "ac", "onac", "ac2"]) phone.style.setProperty("--" + key, p[key]);
  phone.style.setProperty("--base", p.a);
  phone.classList.toggle("inky", Boolean(p.inky));
  paint({ a: p.a, b: p.b, c: p.c, index: at + (blend ? 2 : 0) });
  [...bars.children].forEach((bar, i) => bar.classList.toggle("on", i <= at));
  hint.style.display = at === 0 ? "" : "none";
  root.className = "";
  root.replaceChildren();
  RENDER[slide.kind](root, slide, ctx);
}

function show(slides, index) {
  deck = slides;
  at = index;
  bars.replaceChildren(...deck.map(() => el("i")));
  render();
}
function openBlend(key, offset = 0) {
  const data = D.blends?.[key];
  if (!data) return toast("That blend isn't made yet");
  if (!blend) home = at;
  blend = key;
  phone.classList.add("blending");
  tag.textContent = `Blend with ${data.name}`;
  for (const k of [...states.keys()]) if (k.startsWith(key + "|")) states.delete(k);
  show(blendDeck(data, D, offset), 0);
}
function closeBlend() {
  if (!blend || D.only) return;
  blend = null;
  phone.classList.remove("blending");
  tag.textContent = "Messages Wrapped" + (D.year ? " " + D.year : "");
  show(D.slides, home);
}

function go(by) {
  if (!deck.length) return; // still syncing
  if (by > 0) {
    if (held && held()) return;
    if (locked) return toast(locked);
    if (at + 1 >= deck.length) return;
  }
  const next = Math.max(0, at + by);
  if (next === at) return;
  at = next;
  render();
}
phone.addEventListener("click", (event) => {
  const box = phone.getBoundingClientRect();
  go(event.clientX - box.left < box.width * 0.3 ? -1 : 1);
});
window.addEventListener("keydown", (event) => {
  if (event.key === "ArrowRight" || event.key === " " || event.key === "Enter") go(1);
  if (event.key === "ArrowLeft") go(-1);
  if (event.key === "Escape") closeBlend();
});
// Big type is fitted to the phone's width, so a new width draws the slide again.
let wide = phone.clientWidth, resized;
window.addEventListener("resize", () => {
  clearTimeout(resized);
  resized = setTimeout(() => {
    if (phone.clientWidth === wide || !deck.length) return;
    wide = phone.clientWidth;
    render();
  }, 200);
});
tools(phone, () => deck[at] || {});
document.getElementById("close").addEventListener("click", closeBlend);
document.getElementById("full").addEventListener("click", () => {
  if (document.fullscreenElement) document.exitFullscreen();
  else document.documentElement.requestFullscreen?.().catch(() => {});
});

// The sync screen: shown while the skill is still reading and writing, checked every few seconds.
function syncing() {
  phone.classList.add("syncing");
  const p = PALETTES.open;
  paint({ a: p.a, b: p.b, c: p.c, index: D.step || 0 });
  hint.style.display = "none";
  const total = D.total || 5, step = Math.min(D.step || 0, total);
  const bar = el("div", "syncbar");
  const fill = el("u");
  fill.style.width = Math.max(4, (step / total) * 100) + "%";
  bar.append(fill);
  const title = el("div", "mega wrap", "Syncing your texts");
  title.style.setProperty("--fs", "58px");
  root.replaceChildren(
    el("div", "kicker", "Messages Wrapped"),
    title,
    bar,
    el("div", "line small", D.label || "Getting started"),
    el("div", "foot", "Your texts are read on this Mac by your own Blob. This takes a few minutes."),
  );
  setTimeout(boot, 3000);
}
async function boot() {
  await load();
  // Big type is sized to fit its line, so the font has to be there before the first slide is measured.
  await Promise.all([600, 800].map((weight) => document.fonts?.load(`${weight} 40px "Bricolage Grotesque"`))).catch(() => {});
  tag.textContent = "Messages Wrapped" + (D.year ? " " + D.year : "");
  if (D.status !== "ready") return syncing();
  phone.classList.remove("syncing");
  if (D.only) {
    phone.classList.add("only");
    return openBlend(D.only);
  }
  if (!D.slides?.length) return syncing();
  show(D.slides, 0);
}
boot();
