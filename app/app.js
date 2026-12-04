import { D, load } from "./store.js";

// A cut: the cards kept in every one, plus the groups seen least so far (two "remember when"s at most).
const SEEN_KEY = "mw-seen";
const GROUPS_PER_CUT = 11;
function deal() {
  const seen = JSON.parse(localStorage.getItem(SEEN_KEY) || "{}");
  const groups = [...new Set(D.cards.filter((card) => card.g).map((card) => card.g))];
  const order = groups.map((g) => [g, (seen[g] || 0) + Math.random() * 0.9]).sort((x, y) => x[1] - y[1]);
  const picked = new Set();
  let whens = 0;
  for (const [g] of order) {
    if (picked.size >= GROUPS_PER_CUT) break;
    if (g.startsWith("when-") && ++whens > 2) continue;
    picked.add(g);
  }
  for (const g of picked) seen[g] = (seen[g] || 0) + 1;
  localStorage.setItem(SEEN_KEY, JSON.stringify(seen));
  const unseen = groups.filter((g) => !seen[g]).length;
  return { cards: D.cards.filter((card) => card.keep || picked.has(card.g)), unseen };
}
let cards = [], unseen = 0;
import { actions, pairsCard, shareWith, tools, unroll } from "./extras.js";
import { background } from "./bg.js";

const phone = document.getElementById("phone");
const card = document.getElementById("panel");
const paint = background(document.getElementById("bg"));
const DARK = new Set(["#0e0e10", "#6b2bd9", "#2b4bff"]);
const bars = document.getElementById("bars");
const hint = document.getElementById("hint");
let at = 0;
const answered = new Map(); // card index -> whether the guess was right

const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
};
const num = (n) => (typeof n === "number" ? n.toLocaleString("en-US") : n);

// Count a number up from zero as its card arrives.
function countUp(node, to, unit = "") {
  const start = performance.now();
  const step = (now) => {
    const t = Math.min(1, (now - start) / 900);
    const eased = 1 - Math.pow(1 - t, 3);
    node.firstChild.textContent = Math.round(to * eased).toLocaleString("en-US") + unit;
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function render() {
  const data = cards[at];
  const [base, , ac, ac2] = data.c;
  const dark = DARK.has(base);
  phone.classList.toggle("dark", dark);
  paint({ a: ac, b: ac2, dark, index: at });
  [...bars.children].forEach((bar, i) => bar.classList.toggle("on", i <= at));
  hint.style.display = at === 0 ? "" : "none";
  card.replaceChildren();

  phone.classList.toggle("asking", Boolean(data.guess) && !answered.has(at));
  if (data.end) return finale();
  if (data.guess && !answered.has(at)) return ask(data);
  if (data.pairs) return pairsCard(card, data, render);
  if (answered.has(at)) card.append(el("div", "verdict", answered.get(at) ? "You got it" : "Nope"));
  card.append(el("div", "kicker", data.kicker));
  if (data.said) {
    const said = el("div", "bubbles said");
    const bubble = el("p", data.said[0], data.said[1]);
    unroll(bubble, data.said[1], data.said[0]);
    said.append(bubble);
    card.append(said);
  }
  if (data.big !== undefined) {
    const big = el("div", data.small ? "big name" : data.word ? "big word" : data.big >= 10000 ? "big long" : "big");
    big.append(document.createTextNode(typeof data.big === "number" ? "0" : data.big));
    if (data.sub) big.append(el("small", "", data.sub));
    card.append(big);
    if (typeof data.big === "number") countUp(big, data.big, data.unit);
  }
  if (data.rows) {
    const rows = el("div", data.plain ? "rows plain" : "rows");
    data.rows.forEach(([label, value, tag], i) => {
      const row = el("div", "row");
      const name = el("span", "", label);
      if (tag) name.append(el("em", "", tag));
      row.append(el("span", "i", data.plain ? "" : String(i + 1)), name, el("span", "v", num(value)));
      rows.append(row);
    });
    card.append(rows);
  }
  if (data.bars) {
    const wrap = el("div", "bars");
    const max = Math.max(...data.bars.map(([, pct]) => pct));
    data.bars.forEach(([label, pct, quote]) => {
      const bar = el("div", "bar");
      const fill = el("u");
      const track = el("span");
      track.append(fill);
      bar.append(el("span", "", label), track, el("span", "", pct + "%"));
      wrap.append(bar);
      if (quote) {
        const said = el("div", "said", "\u201c" + quote + "\u201d");
        unroll(said, quote);
        wrap.append(said);
      }
      requestAnimationFrame(() => (fill.style.width = Math.max(3, (pct / max) * 100) + "%"));
    });
    card.append(wrap);
  }
  if (data.bubbles) {
    const wrap = el("div", "bubbles");
    data.bubbles.forEach(([who, text]) => wrap.append(el("p", who, text)));
    card.append(wrap);
  }
  if (data.quotes) {
    const wrap = el("div", "quotes");
    data.quotes.forEach(([text, who]) => {
      const quote = el("div", "quote");
      const bubble = el("p", "", text);
      unroll(bubble, text, /^from /.test(who) ? "them" : "me");
      quote.append(bubble, el("span", "", who));
      wrap.append(quote);
    });
    card.append(wrap);
  }
  if (data.vs) {
    const wrap = el("div", "vs");
    data.vs.forEach(([value, label]) => {
      const side = el("div");
      side.append(document.createTextNode(num(value)), el("small", "", label));
      wrap.append(side);
    });
    card.append(wrap);
  }
  if (data.line) card.append(el("div", "line", data.line));
  if (data.actions) card.append(actions(data.actions));
  if (data.share) card.append(shareWith(data.share[0], data.share[1]));
  if (data.score) {
    const right = [...answered.values()].filter(Boolean).length;
    const total = cards.filter((entry) => entry.guess).length;
    card.append(el("div", "foot", `You guessed ${right} of ${total} of the who's-who texts.`));
  } else if (data.foot) card.append(el("div", "foot", data.foot));
}

// The last card: deal a new cut from the cards not shown yet, or ask Blob for brand new ones.
function generate() {
  ({ cards, unseen } = deal());
  answered.clear();
  at = 0;
  segments();
  render();
}
function finale() {
  card.append(el("div", "kicker", "That's this cut"), el("div", "big name", "Generate new"));
  card.append(el("div", "line", unseen ? `there are ${unseen} more sets of cards you haven't seen` : "you've seen every card. the next cut reshuffles them"));
  const row = el("div", "draft-row noshot");
  const again = el("button", "", "Generate new");
  again.type = "button";
  again.addEventListener("click", (event) => { event.stopPropagation(); generate(); });
  const fresh = el("button", "ghost", "Ask Blob for brand new ones");
  fresh.type = "button";
  fresh.addEventListener("click", (event) => {
    event.stopPropagation();
    window.blob?.ask?.("Make new Messages Wrapped cards from my texts: funny, friends first, things I haven't seen yet.");
  });
  row.append(again, fresh);
  card.append(row);
}

// A quiz card: one real text and four people; picking one shows the answer, then the card.
function ask(data) {
  const [options, correct] = data.guess;
  const index = at;
  card.append(el("div", "kicker", data.kicker));
  const said = el("div", "bubbles said");
  said.append(el("p", data.said[0], data.said[1]));
  card.append(said);
  const wrap = el("div", "options");
  options.forEach((label, i) => {
    const option = el("button", "option", label);
    option.type = "button";
    option.addEventListener("click", (event) => {
      event.stopPropagation();
      if (wrap.dataset.done) return;
      wrap.dataset.done = "1";
      wrap.children[correct].classList.add("right");
      if (i !== correct) option.classList.add("wrong");
      setTimeout(() => {
        answered.set(index, i === correct);
        if (at === index) render();
      }, 850);
    });
    wrap.append(option);
  });
  card.append(wrap);
}

function go(by) {
  if (!cards.length) return; // still syncing
  const next = at + by;
  if (by > 0 && phone.classList.contains("asking")) return; // answer the guess first
  if (next >= cards.length) return generate();
  at = Math.max(0, next);
  render();
}

const segments = () => bars.replaceChildren(...cards.map(() => el("i")));
phone.addEventListener("click", (event) => {
  const box = phone.getBoundingClientRect();
  go(event.clientX - box.left < box.width * 0.3 ? -1 : 1);
});
window.addEventListener("keydown", (event) => {
  if (event.key === "ArrowRight" || event.key === " " || event.key === "Enter") go(1);
  if (event.key === "ArrowLeft") go(-1);
});
tools(phone, () => cards[at]);

// The sync screen: shown while the skill is still reading and writing, checked every few seconds.
function syncing() {
  phone.classList.add("dark", "syncing");
  paint({ a: "#ff4b1f", b: "#2b4bff", dark: true, index: D.step || 0 });
  hint.style.display = "none";
  const total = D.total || 6, step = Math.min(D.step || 0, total);
  const bar = el("div", "syncbar");
  const fill = el("u");
  fill.style.width = Math.max(4, (step / total) * 100) + "%";
  bar.append(fill);
  card.replaceChildren(
    el("div", "kicker", "Messages Wrapped"),
    el("div", "big name", "Syncing your texts"),
    bar,
    el("div", "line small", D.label || "Getting started"),
    el("div", "foot", "Your texts are read on this Mac by your own Blob. This takes about ten minutes."),
  );
  setTimeout(boot, 3000);
}
async function boot() {
  await load();
  document.getElementById("tag").textContent = "Messages Wrapped" + (D.year ? " " + D.year : "");
  if (D.status !== "ready" || !D.cards.length) return syncing();
  phone.classList.remove("syncing");
  ({ cards, unseen } = deal());
  at = 0;
  segments();
  render();
}
document.getElementById("full").addEventListener("click", () => {
  if (document.fullscreenElement) document.exitFullscreen();
  else document.documentElement.requestFullscreen?.().catch(() => {});
});
boot();
