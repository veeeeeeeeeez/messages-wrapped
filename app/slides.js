// The nine slides, always in this order, and the slides a Blend is made of. Each draws one kind of slide
// into the root from numbers and words already in data.json: nothing here is random.
import { toast, unroll } from "./extras.js";

/** Three colours for the liquid background, the ink on top of it, and two accents. inky = dark ink on a light slide. */
export const PALETTES = {
  open: { a: "#ff4b1f", b: "#ff2e93", c: "#ffb300", ink: "#fff6e6", paper: "#3a0d12", ac: "#ffe14d", onac: "#141216", ac2: "#2b4bff" },
  top: { a: "#2b4bff", b: "#6b2bd9", c: "#00b7ff", ink: "#f4f1ff", paper: "#120b3d", ac: "#c6f432", onac: "#141216", ac2: "#ff7ac6" },
  called: { a: "#ff7ac6", b: "#ff9e6b", c: "#ff4b8b", ink: "#2a0620", paper: "#ffe9f4", ac: "#2b4bff", onac: "#ffffff", ac2: "#6b2bd9", inky: true },
  quiz: { a: "#c6f432", b: "#3be0b2", c: "#f4ff61", ink: "#0f1f14", paper: "#f1ffd0", ac: "#6b2bd9", onac: "#ffffff", ac2: "#ff4b1f", inky: true },
  words: { a: "#6b2bd9", b: "#c026ff", c: "#ff4bd8", ink: "#fbefff", paper: "#2a0b4f", ac: "#ffd23f", onac: "#141216", ac2: "#5cffb0" },
  potty: { a: "#e8202e", b: "#ff5a1f", c: "#a30f4a", ink: "#fff0e6", paper: "#3d0508", ac: "#ffd23f", onac: "#141216", ac2: "#ffb3d1" },
  personality: { a: "#0b5fe0", b: "#00a99d", c: "#3a2bd9", ink: "#f2fbff", paper: "#06202e", ac: "#7dffbf", onac: "#06202e", ac2: "#ffe14d" },
  group: { a: "#ffd400", b: "#ff9e1f", c: "#fff06b", ink: "#1a1033", paper: "#fff6c9", ac: "#e0115f", onac: "#ffffff", ac2: "#5b1cff", inky: true },
  blends: { a: "#1b1040", b: "#3a0d6e", c: "#10246b", ink: "#f4efe6", paper: "#121214", ac: "#ff7ac6", onac: "#141216", ac2: "#c6f432" },
};
/** The order a Blend's slides take their colours in, starting from its card's place in the carousel. */
export const BLEND_ORDER = ["top", "open", "quiz", "words", "called", "personality", "group", "potty"];
const FRAMES = [
  { fa: "#ff4b1f", fb: "#ff2e93", fc: "#ffd23f", fc2: "#6b2bd9", fi: "#fff6e6", fp: "#3a0d12" },
  { fa: "#2b4bff", fb: "#6b2bd9", fc: "#00d5ff", fc2: "#ff4bd8", fi: "#f4f1ff", fp: "#120b3d" },
  { fa: "#c6f432", fb: "#3be0b2", fc: "#f4ff61", fc2: "#00a2ff", fi: "#0f1f14", fp: "#eaffc2" },
  { fa: "#ff7ac6", fb: "#ff9e6b", fc: "#ffe14d", fc2: "#ff4b8b", fi: "#2a0620", fp: "#ffe9f4" },
  { fa: "#6b2bd9", fb: "#c026ff", fc: "#ff4bd8", fc2: "#2b4bff", fi: "#fbefff", fp: "#2a0b4f" },
];
const WHO_ELSE = { fa: "#f4efe6", fb: "#e6dccb", fc: "#ffffff", fc2: "#ffd23f", fi: "#17131f", fp: "#f4efe6" };
const ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';

export const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined && text !== null) node.textContent = text;
  return node;
};
const num = (n) => (typeof n === "number" ? n.toLocaleString("en-US") : n);
const hour = (h) => `${h % 12 || 12} ${h < 12 ? "AM" : "PM"}`;
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const rise = (node, delay = 0, kind = "rise") => {
  node.classList.add(kind);
  node.style.setProperty("--d", delay + "s");
  return node;
};
const soon = (fn) => setTimeout(fn, 40); // after the first paint, so a width or height animates from zero

/** Shrinks one line of big type until it fits the width it has. */
export function fit(node, max, min = 30, width = node.parentElement.clientWidth) {
  let size = max;
  node.style.fontSize = size + "px";
  while (size > min && Math.max(node.scrollWidth, node.offsetWidth) > width) node.style.fontSize = (size -= 3) + "px";
}
function countUp(node, to, suffix = "") {
  const start = performance.now();
  const step = (now) => {
    const t = Math.min(1, (now - start) / 1000);
    node.textContent = Math.round(to * (1 - Math.pow(1 - t, 3))).toLocaleString("en-US") + suffix;
    if (t < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}
/** A huge number that counts up, sized to fit. */
function mega(root, value, max, delay, suffix = "") {
  const node = rise(el("div", "mega"), delay);
  const digits = el("span", "", num(value) + suffix);
  node.append(digits);
  root.append(node);
  fit(node, max);
  if (typeof value === "number") countUp(digits, value, suffix);
  return node;
}
function quote(text, cls = "bubble", who = "me") {
  const node = el("p", cls, text);
  unroll(node, text, who);
  return node;
}
function ask(message) {
  if (window.blob?.ask) return window.blob.ask(message);
  navigator.clipboard?.writeText(message).catch(() => {});
  toast("Copied. Paste it to Blob");
}

/** The first of a list alone in the middle, then it moves up and the rest come in under it. A tap skips the wait. */
function reveal(ctx, root, hero, onOpen) {
  if (ctx.state.open) return onOpen?.();
  root.classList.add("solo");
  const box = document.getElementById("card").getBoundingClientRect();
  const at = hero.getBoundingClientRect();
  hero.style.transition = "none";
  hero.style.setProperty("--dy", Math.round(box.top + box.height / 2 - (at.top + at.height / 2)) + "px");
  void hero.offsetHeight;
  hero.style.transition = "";
  const open = () => {
    if (ctx.state.open) return false;
    ctx.state.open = true;
    root.classList.remove("solo");
    onOpen?.();
    return true;
  };
  ctx.hold(open);
  ctx.timer(open, 2800);
}

function awardList(awards, delay = 0.2) {
  const list = el("div", "awards");
  awards.forEach((a, i) => {
    const row = rise(el("div", "award"), delay + i * 0.16);
    const title = el("div", "an");
    title.append(el("b", "", a.label + ": "), a.name);
    row.append(title, el("div", "aw", a.why));
    list.append(row);
  });
  return list;
}
function monthBars(months) {
  const top = months.indexOf(Math.max(...months));
  const wrap = el("div", "months");
  months.forEach((n, m) => {
    const bar = el("i", m === top ? "top" : "");
    bar.style.setProperty("--i", m);
    bar.append(el("b", "", MONTHS[m][0]));
    wrap.append(bar);
    soon(() => (bar.style.height = Math.max(3, (100 * n) / Math.max(1, months[top])) + "%"));
  });
  return wrap;
}
/** Who sent a chat's texts, as a pie with its legend: slices clockwise from the top, biggest first, in tints of the ink. */
const TINTS = [1, 0.8, 0.62, 0.46, 0.32, 0.2];
function pie(parts, size = 112) {
  const total = parts.reduce((sum, [, n]) => sum + n, 0) || 1;
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", "-50 -50 100 100");
  svg.setAttribute("width", size);
  svg.setAttribute("height", size);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Share of the chat's texts: " + parts.map(([name, n]) => `${name} ${Math.round((100 * n) / total)}%`).join(", "));
  const legend = el("div", "pie-l");
  const point = (turn, r = 50) => `${(r * Math.sin(turn * 2 * Math.PI)).toFixed(2)} ${(-r * Math.cos(turn * 2 * Math.PI)).toFixed(2)}`;
  const gap = parts.length > 1 ? 0.004 : 0;
  let from = 0;
  parts.forEach(([name, n], i) => {
    const share = n / total, to = from + share;
    const pct = share > 0 && share < 0.01 ? "<1%" : Math.round(100 * share) + "%";
    const path = document.createElementNS(ns, "path");
    const a = from + gap, b = Math.max(a, to - gap);
    path.setAttribute("d", share >= 0.999 ? "M0 -50A50 50 0 1 1 0 50A50 50 0 1 1 0 -50Z" : `M0 0L${point(a)}A50 50 0 ${b - a > 0.5 ? 1 : 0} 1 ${point(b)}Z`);
    path.setAttribute("fill", "currentColor");
    path.setAttribute("opacity", TINTS[i % TINTS.length]);
    const title = document.createElementNS(ns, "title");
    title.textContent = `${name}: ${num(n)} texts, ${pct}`;
    path.append(title);
    svg.append(path);
    const row = el("div", "");
    const dot = el("i");
    dot.style.opacity = TINTS[i % TINTS.length];
    row.append(dot, el("span", "", name), el("b", "", pct));
    legend.append(row);
    from = to;
  });
  const wrap = el("div", "pie");
  wrap.append(svg, legend);
  return wrap;
}
const withShare = (n, of) => `${num(n)} (${Math.round((100 * n) / Math.max(of, 1))}%)`;

function confetti() {
  const phone = document.getElementById("phone");
  const burst = el("div", "confetti noshot");
  const colors = ["var(--ac)", "var(--ac2)", "var(--ink)", "var(--paper)"];
  for (let i = 0; i < 22; i++) {
    const piece = el("i");
    const angle = (i / 22) * Math.PI * 2, far = 110 + ((i * 37) % 90);
    piece.style.setProperty("--c", colors[i % colors.length]);
    piece.style.setProperty("--x", Math.round(Math.cos(angle) * far) + "px");
    piece.style.setProperty("--y", Math.round(Math.sin(angle) * far - 40) + "px");
    piece.style.setProperty("--t", (i % 2 ? 1 : -1) * (180 + i * 20) + "deg");
    burst.append(piece);
  }
  phone.append(burst);
  setTimeout(() => burst.remove(), 1300);
}

export const RENDER = {
  // 1. one beat at a time: the total, then sent against received, then a wild text they got, then one only they would send.
  // The two bubbles carry no names.
  open(root, s, ctx) {
    root.append(rise(el("div", "kicker", s.kicker)));
    mega(root, s.texts, 118, 0.1);
    root.append(rise(el("div", "unit", "texts"), 0.25));
    const split = rise(el("div", "split"), 1.2);
    const received = el("i", "a"), sent = el("i", "b");
    for (const part of [received, sent]) part.style.transition = "flex-grow 0.8s cubic-bezier(0.2, 0.8, 0.2, 1)";
    split.append(received, sent);
    const labels = rise(el("div", "split-l"), 1.5);
    labels.append(el("span", "", `${withShare(s.received, s.texts)} received`), el("span", "", `${withShare(s.sent, s.texts)} sent`));
    root.append(split, labels);
    ctx.timer(() => { received.style.flexGrow = s.received; sent.style.flexGrow = s.sent; }, 1300);
    const thread = el("div", "duet");
    thread.append(rise(el("small", "", "you got texts like"), 2.3), rise(el("p", "bubble", s.got), 2.45, "pop"),
      rise(el("small", "me", "and sent ones only you would"), 3.3), rise(el("p", "bubble me", s.gave), 3.45, "pop"));
    root.append(thread);
  },

  // 2. the top five: number one alone first, then it moves up and the other four list in
  top(root, s, ctx) {
    const kicker = rise(el("div", "kicker", "Your #1"));
    const rows = el("div", "prows");
    s.people.forEach((p, i) => {
      const row = el("div", i ? "prow later" : "prow hero");
      row.style.setProperty("--i", i);
      const who = el("div");
      who.append(el("div", "pname", p.name), el("div", "plabel", p.label));
      if (p.quote) who.append(quote(p.quote, "bubble tiny"));
      row.append(el("div", "rank", String(i + 1)), who, el("div", "pcount", num(p.texts)));
      rows.append(row);
    });
    const line = el("div", "line small later", `${num(s.got_a_text)} people got a text from you. these 5 got ${s.share}% of them`);
    line.style.setProperty("--i", 5);
    root.append(kicker, rows, line);
    reveal(ctx, root, rows.firstChild, () => (kicker.textContent = s.kicker));
  },

  // 3. what they call you, and who says it
  called(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)));
    const list = el("div", "nicks");
    s.names.forEach((n, i) => {
      const row = rise(el("div", i ? "nick" : "nick first"), 0.15 + i * 0.15, "pop");
      const name = el("b", "", n.name);
      name.style.setProperty("--r", [-3, 2, -1.5, 2.5, -2][i % 5] + "deg");
      const by = el("span", "", n.who + " ");
      by.append(el("em", "", `${num(n.times)} times`));
      row.append(name, by);
      list.append(row);
    });
    root.append(list);
    if (list.firstChild) fit(list.firstChild.firstChild, 76, 40, root.clientWidth - 12);
    const panel = rise(el("div", "panel"), 1);
    panel.append(el("div", "line small", s.fact));
    root.append(panel);
  },

  // 4. the quiz: one real text, and who sent it. A Blend's group quiz uses this too.
  quiz(root, s, ctx) {
    const done = ctx.state.picked !== undefined;
    const enter = (node, delay) => (done ? node : rise(node, delay));
    if (done) root.append(rise(el("div", "verdict", ctx.state.picked === s.answer ? "You got it" : `Nope. It was ${s.options[s.answer]}`)));
    else root.append(rise(el("div", "ask", s.kicker)));
    root.append(enter(quote(s.said, "bubble big", "them"), 0.22));
    const wrap = enter(el("div", "options" + (s.options.length === 3 ? " three" : "") + (done ? " done" : "")), 0.4);
    s.options.forEach((label, i) => {
      const option = el("button", "option", label);
      option.type = "button";
      if (done && i === s.answer) option.classList.add("right");
      else if (done && i === ctx.state.picked) option.classList.add("wrong");
      option.addEventListener("click", (event) => {
        event.stopPropagation();
        if (ctx.state.picked !== undefined) return;
        ctx.state.picked = i;
        wrap.classList.add("done");
        wrap.children[s.answer].classList.add("right");
        if (i === s.answer) confetti();
        else option.classList.add("wrong");
        ctx.timer(ctx.rerender, 900);
      });
      wrap.append(option);
    });
    root.append(wrap);
    if (done && s.line) root.append(rise(el("div", "line small", s.line), 0.15));
    if (!done) ctx.lock("Pick one first");
  },

  // 5. words only you say: the first one alone, then the rest
  words(root, s, ctx) {
    const [first, ...rest] = s.words;
    root.append(rise(el("div", "kicker", s.kicker)));
    const hero = el("div", "hero");
    const word = el("div", "mega wword", first.word);
    const stat = el("div", "wstat");
    stat.append(el("b", "", num(first.sent)), " sent. ", el("b", "", num(first.received)), " sent back to you");
    hero.append(word, stat);
    if (first.quote) hero.append(quote(first.quote));
    root.append(hero);
    const rows = el("div", "wrows");
    rest.forEach((x, i) => {
      const row = el("div", "wrow later");
      row.style.setProperty("--i", i);
      row.append(el("span", "", x.word), el("span", "", `${num(x.sent)} sent, ${num(x.received)} back`));
      rows.append(row);
    });
    const line = el("div", "line small later", s.line);
    line.style.setProperty("--i", rest.length);
    root.append(rows, line);
    fit(word, 104, 44);
    reveal(ctx, root, hero);
  },

  // 6. potty mouth: how many, which words, what they were aimed at, and a roast
  potty(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)));
    mega(root, s.texts, 104, 0.1);
    root.append(rise(el("div", "unit", `texts with a curse. about 1 in every ${s.one_in} you sent`), 0.2));
    const rows = el("div", "crows");
    const most = Math.max(...s.words.map((w) => w.times), 1);
    s.words.forEach((w, i) => {
      const row = rise(el("div", "crow"), 0.4 + i * 0.14);
      const track = el("div", "ctrack"), fill = el("u");
      track.append(fill);
      const on = el("div", "con");
      on.append(el("b", "", "on"), w.on);
      row.append(el("div", "cw", w.word), el("div", "cn", num(w.times)), track, on);
      rows.append(row);
      soon(() => (fill.style.width = Math.max(4, 100 * Math.sqrt(w.times / most)) + "%"));
    });
    root.append(rows);
    const panel = rise(el("div", "panel"), 1.15);
    panel.append(el("div", "roast", s.roast));
    root.append(panel);
  },

  // 7. texting personality: how they type and the mood of it, then ghost vs ghosted, typical reply, and peak hours
  personality(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)));
    const name = rise(el("div", "mega wrap", s.name), 0.1);
    name.style.setProperty("--fs", (s.name.length <= 12 ? 70 : s.name.length <= 20 ? 58 : 48) + "px");
    root.append(name);
    const voice = rise(el("div", "panel"), 0.3);
    [["How you type", s.types], ["The mood", s.mood]].forEach(([label, text]) => {
      const row = el("div", "trait");
      row.append(el("div", "kicker", label), el("div", "", text));
      voice.append(row);
    });
    root.append(voice);
    const duel = rise(el("div", "duel"), 0.55);
    [[`${100 - s.you_reply}%`, "you ghost"], [`${100 - s.they_reply}%`, "ghost you"], [s.reply || "n/a", "your typical reply"]].forEach(([value, label]) => {
      const tile = el("div", "stat3");
      tile.append(el("strong", "", value), el("span", "", label));
      duel.append(tile);
    });
    root.append(duel);
    const panel = rise(el("div", "panel"), 0.75);
    const head = el("div", "peak");
    head.append(el("div", "kicker", "Peak hour"), el("strong", "", hour(s.peak_hour)));
    const bars = el("div", "hours");
    const most = Math.max(...s.hours, 1);
    s.hours.forEach((n, h) => {
      const bar = el("i", h === s.peak_hour ? "top" : "");
      bar.style.setProperty("--i", h);
      bars.append(bar);
      soon(() => (bar.style.height = Math.max(4, (100 * n) / most) + "%"));
    });
    const axis = el("div", "hours-l");
    ["12 AM", "6 AM", "12 PM", "6 PM", "11 PM"].forEach((label) => axis.append(el("span", "", label)));
    panel.append(head, bars, axis);
    root.append(panel);
  },

  // 8. group chat of the year, and its awards
  group(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)));
    const name = rise(el("div", "mega", s.name), 0.1);
    root.append(name);
    fit(name, 84, 40);
    if (s.texts) root.append(rise(el("div", "unit", `${num(s.texts)} texts, ${s.people} people`), 0.2));
    if (s.line) root.append(rise(el("div", "line", s.line), 0.3));
    root.append(awardList(s.awards, 0.4));
  },

  // 9. the blends: the group chat first, then the rest, then who else could get one
  blends(root, s, ctx) {
    root.append(rise(el("div", "ask", s.kicker)));
    const frames = rise(el("div", "frames"), 0.2);
    const style = (frame, colors) => Object.entries(colors).forEach(([key, value]) => frame.style.setProperty("--" + key, value));
    s.cards.forEach((card, i) => {
      const frame = el("div", "frame");
      style(frame, FRAMES[i % FRAMES.length]);
      const name = el("div", "fname", card.name);
      frame.append(el("div", "kicker", "Your blend with"), name);
      if (card.type === "group") frame.append(el("div", "fk", "Who did the talking"), pie(card.pie));
      else frame.append(el("div", "fk", "Your relationship in one word"), el("div", "fword", card.word));
      frame.append(el("div", "fstat", card.stat));
      const see = el("button", "go");
      see.type = "button";
      see.innerHTML = "See our Blend" + ARROW;
      see.addEventListener("click", () => ctx.openBlend(card.key, i));
      frame.append(see);
      frames.append(frame);
    });
    const picked = (ctx.state.picked ??= new Set(s.more.map((m) => m.name)));
    if (s.more.length) {
      const frame = el("div", "frame");
      style(frame, WHO_ELSE);
      const picks = el("div", "picks");
      s.more.forEach((m) => {
        const pick = el("button", picked.has(m.name) ? "pick on" : "pick", m.name);
        pick.type = "button";
        pick.addEventListener("click", () => {
          picked.has(m.name) ? picked.delete(m.name) : picked.add(m.name);
          pick.classList.toggle("on", picked.has(m.name));
        });
        picks.append(pick);
      });
      const make = el("button", "go");
      make.type = "button";
      make.innerHTML = "Make these blends" + ARROW;
      make.addEventListener("click", () => {
        if (!picked.size) return toast("Pick someone first");
        ask(`Hey Blob, make me blended Messages Wrapped for ${s.more.map((m) => m.name).filter((n) => picked.has(n)).join(", ")}`);
      });
      frame.append(el("div", "fname", "Who else gets a blend?"), el("div", "fsay", "You frequently text\u2026"), picks, make);
      frames.append(frame);
    }
    frames.addEventListener("click", (event) => event.stopPropagation());
    root.append(frames);
    frames.querySelectorAll(".fword").forEach((word) => fit(word, 46, 26, word.parentElement.clientWidth - 40));

    const dots = rise(el("div", "fdots noshot"), 0.35);
    const all = [...frames.children];
    const middle = (frame) => frame.offsetLeft + frame.offsetWidth / 2;
    const centred = (frame) => middle(frame) - frames.clientWidth / 2;
    const go = (to) => frames.scrollTo({ left: centred(all[Math.max(0, Math.min(all.length - 1, to))]), behavior: "smooth" });
    const current = () => all.reduce((best, frame, i) => (Math.abs(centred(frame) - frames.scrollLeft) < Math.abs(centred(all[best]) - frames.scrollLeft) ? i : best), 0);
    const nav = (label, by) => {
      const button = el("button", "fnav", label);
      button.type = "button";
      button.setAttribute("aria-label", by < 0 ? "Previous blend" : "Next blend");
      button.addEventListener("click", (event) => { event.stopPropagation(); go(current() + by); });
      return button;
    };
    const marks = all.map(() => el("i"));
    dots.append(nav("‹", -1), ...marks, nav("›", 1));
    root.append(dots);
    const mark = () => { ctx.state.frame = current(); marks.forEach((dot, i) => dot.classList.toggle("on", i === ctx.state.frame)); };
    frames.addEventListener("scroll", mark, { passive: true });
    if (ctx.state.frame) frames.scrollLeft = centred(all[ctx.state.frame]);
    mark();
  },

  // ---- a Blend's slides
  cover(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)));
    const name = rise(el("div", "mega", s.name), 0.1);
    root.append(name);
    fit(name, 96, 40);
    if (s.word) {
      root.append(rise(el("div", "kicker", "Us, in one word"), 0.35));
      const word = rise(el("div", "mega ac", s.word), 0.45, "pop");
      root.append(word);
      fit(word, 84, 36);
    } else if (s.pie) root.append(rise(el("div", "kicker", "Who did the talking"), 0.35), rise(pie(s.pie, 150), 0.45));
    root.append(rise(el("div", "unit", s.stat), 0.7));
  },
  stat(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)));
    if (typeof s.big === "number") mega(root, s.big, 116, 0.1, s.suffix || "");
    else {
      const word = rise(el("div", "mega", s.big), 0.1);
      root.append(word);
      fit(word, 104, 40);
    }
    if (s.unit) root.append(rise(el("div", "unit", s.unit), 0.25));
    if (s.split) {
      const split = rise(el("div", "split"), 0.4);
      const a = el("i", "a"), b = el("i", "b");
      split.append(a, b);
      const labels = rise(el("div", "split-l"), 0.45);
      const all = s.split[0] + s.split[1];
      labels.append(el("span", "", `${s.split[2]} ${withShare(s.split[0], all)}`), el("span", "", `${s.split[3]} ${withShare(s.split[1], all)}`));
      root.append(split, labels);
      soon(() => { a.style.flexGrow = s.split[0]; b.style.flexGrow = s.split[1]; });
    }
    if (s.line) root.append(rise(el("div", "line", s.line), 0.55));
  },
  months(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)), rise(monthBars(s.months), 0.15));
    const top = s.months.indexOf(Math.max(...s.months));
    const line = rise(el("div", "line", `${MONTHS[top]} ${s.loudest}: ${num(s.months[top])} texts`), 0.8);
    line.style.marginTop = "14px";
    root.append(line);
    if (s.reviver) root.append(awardList([{ label: "Brings it back to life", name: s.reviver[0], why: `revived the chat ${num(s.reviver[1])} times after 6 hours of quiet` }], 1));
  },
  awards(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)), awardList(s.awards, 0.15));
  },
  wordlist(root, s) {
    const [first, ...rest] = s.words;
    root.append(rise(el("div", "kicker", s.kicker)));
    const word = rise(el("div", "mega", first[0]), 0.1, "pop");
    root.append(word);
    fit(word, 104, 44);
    root.append(rise(el("div", "unit", `said ${num(first[1])} times in here, and almost nowhere else`), 0.3));
    const rows = rise(el("div", "wrows"), 0.5);
    rest.forEach(([w, n]) => {
      const row = el("div", "wrow");
      row.append(el("span", "", w), el("span", "", num(n)));
      rows.append(row);
    });
    root.append(rows);
  },
  say(root, s) {
    root.append(rise(el("div", "kicker", s.kicker)), rise(el("div", "said", s.text), 0.15));
  },
  end(root, s, ctx) {
    root.append(rise(el("div", "kicker", s.kicker)));
    const title = rise(el("div", "mega wrap", s.title), 0.1);
    title.style.setProperty("--fs", "54px");
    root.append(title, rise(el("div", "line small", s.line), 0.3));
    const row = rise(el("div", "row2 noshot"), 0.5);
    if (s.invite) {
      const link = el("a", "go");
      link.href = s.invite;
      link.target = "_blank";
      link.rel = "noopener";
      link.innerHTML = "Make yours with Blob" + ARROW;
      link.addEventListener("click", (event) => event.stopPropagation());
      row.append(link);
    } else {
      const send = el("button", "go");
      send.type = "button";
      send.innerHTML = `Send it to ${s.to}` + ARROW;
      send.addEventListener("click", (event) => { event.stopPropagation(); ask(s.ask); });
      const back = el("button", "go ghost", "Back to my Wrapped");
      back.type = "button";
      back.addEventListener("click", (event) => { event.stopPropagation(); ctx.closeBlend(); });
      row.append(send, back);
    }
    root.append(row);
  },
};
