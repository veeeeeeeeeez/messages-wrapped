// Actions (open a drafted text in Messages), sharing a card as an image, and asking about a card.
import { D } from "./store.js";

const el = (tag, cls, text) => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
};

let toastTimer;
export function toast(text) {
  const node = document.getElementById("toast");
  node.textContent = text;
  node.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => node.classList.remove("on"), 3200);
}

// Opens Messages with the people and the draft filled in. Nothing is sent: the person presses send.
function openMessages(names, body) {
  const addresses = names.map((name) => D.handles[name]).filter(Boolean);
  if (addresses.length !== names.length) return false;
  const link = document.createElement("a");
  link.href = `sms://open?addresses=${addresses.map(encodeURIComponent).join(",")}&body=${encodeURIComponent(body)}`;
  link.target = "_top";
  link.rel = "noopener";
  document.body.append(link);
  link.click();
  link.remove();
  return true;
}
function compose(names, body) {
  navigator.clipboard?.writeText(body).catch(() => {});
  if (!openMessages(names, body)) return toast("No number saved");
  toast("Draft copied");
}

/** The buttons under a card: each is [label, [names], draft]. */
export function actions(list) {
  const wrap = el("div", "acts noshot");
  list.forEach(([label, names, body]) => {
    const act = el("div", "act");
    const button = el("button", "", label);
    button.type = "button";
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      compose(names, body);
    });
    const draft = el("div", "act-draft");
    draft.append(el("small", "", "Draft to " + names.join(" and ")), el("p", "", body));
    act.append(draft, button);
    wrap.append(act);
  });
  return wrap;
}

// The page's font as CSS with its files inlined, so the picture is drawn in it.
let fontCss;
async function embeddedFont() {
  if (fontCss !== undefined) return fontCss;
  try {
    const bytes = new Uint8Array(await (await fetch("./bricolage.woff2")).arrayBuffer());
    let binary = "";
    for (let i = 0; i < bytes.length; i += 0x8000) binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
    fontCss = `@font-face { font-family: "Bricolage Grotesque"; src: url(data:font/woff2;base64,${btoa(binary)}) format("woff2"); font-weight: 200 800; font-stretch: 75% 100%; }`;
  } catch {
    fontCss = null;
  }
  return fontCss;
}

// Share: the card as a picture, straight into the share sheet (Messages is in it).
// Where there's no share sheet, the picture is copied, and failing that, downloaded.
async function picture(phone) {
  const { toBlob } = await import("https://esm.sh/html-to-image@1.11.11");
  const box = phone.getBoundingClientRect();
  const font = await embeddedFont();
  const made = await toBlob(phone, {
    ...(font ? { fontEmbedCSS: font } : {}),
    pixelRatio: 2,
    width: Math.round(box.width),
    height: Math.round(box.height),
    filter: (node) => !node.classList?.contains("noshot"),
    style: { borderRadius: "0", width: box.width + "px", height: box.height + "px", margin: "0" },
  });
  if (!made) throw new Error("no picture");
  return made;
}

async function share(phone, title) {
  toast("Copying");
  try {
    const made = await picture(phone);
    const file = new File([made], "messages-wrapped.png", { type: "image/png" });
    if (navigator.canShare?.({ files: [file] })) {
      await navigator.share({ files: [file], title });
      return toast("Shared");
    }
    try {
      await navigator.clipboard.write([new ClipboardItem({ "image/png": made })]);
      return toast("Copied to clipboard");
    } catch {
      const link = document.createElement("a");
      link.href = URL.createObjectURL(made);
      link.download = "messages-wrapped.png";
      link.click();
      return toast("Saved to Downloads");
    }
  } catch (error) {
    if (error?.name !== "AbortError") toast("Couldn't copy");
  }
}

/** "Share with Oscar": the card's picture goes on the clipboard and Messages opens to them with a
 *  line typed, so it's paste and send. Nothing is sent from here. */
export function shareWith(names, body) {
  const wrap = el("div", "acts noshot");
  const button = el("button", "sharewith", "Share with " + names.join(" and "));
  button.type = "button";
  button.addEventListener("click", (event) => {
    event.stopPropagation();
    const phone = document.getElementById("phone");
    const made = picture(phone);
    let copied = navigator.clipboard?.write
      ? navigator.clipboard.write([new ClipboardItem({ "image/png": made })]).then(() => true, () => false)
      : Promise.resolve(false);
    toast("Copying");
    made.then(async () => {
      const ok = await copied;
      openMessages(names, body);
      toast(ok ? "Copied. Paste it in Messages" : "Opened Messages");
    }, () => toast("Couldn't copy"));
  });
  wrap.append(button);
  return wrap;
}

const system = () => `You answer questions about ${D.owner || "the user"}'s texting stats inside their Messages Wrapped.
Answer only from FACTS and CARD below. If they don't cover the question, say so in one line and tell them to tap "Ask Blob in chat", which can read the texts themselves.
Hard rule: never bring up or imply a strained, faded, or bad relationship with anyone, never say anything unflattering about family, and don't rank who they neglect. Keep it about friends and what's funny.
Voice: talk to them as "you", short, casual, dry, a little bit of a roast. No em dashes, no "not X, it's Y", no hashtags, no lists unless asked. Under 70 words.`;

function sheet(card) {
  const node = document.getElementById("sheet");
  node.replaceChildren();
  const close = () => node.classList.remove("on");
  const head = el("div", "sheet-head");
  const done = el("button", "", "Close");
  done.type = "button";
  done.addEventListener("click", close);
  head.append(el("strong", "", "Ask about: " + card.kicker), done);
  const answer = el("div", "answer", "Ask anything about this card. Who else, why, by month, by person.");
  const form = el("form");
  const input = el("input");
  input.placeholder = "Who else do I say this to?";
  input.setAttribute("aria-label", "Your question");
  const send = el("button", "", "Ask");
  form.append(input, send);
  const chat = el("button", "chat", "Ask Blob in chat instead");
  chat.type = "button";
  chat.addEventListener("click", () => {
    const question = input.value.trim() || "tell me more";
    if (window.blob?.ask) window.blob.ask(`About my Messages Wrapped card "${card.kicker}": ${question}`);
    else toast("Open beside a Blob chat");
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const question = input.value.trim();
    if (!question) return;
    answer.textContent = "Thinking";
    try {
      if (!window.blob?.complete) throw new Error("Asking works when this is open in Blob.");
      const { c, guess, actions: _a, ...shown } = card;
      answer.textContent = await window.blob.complete({
        system: `${system()}\n\nCARD: ${JSON.stringify(shown)}\n\nFACTS: ${JSON.stringify(D.facts)}`,
        messages: [{ role: "user", content: question }],
        maxOutputTokens: 300,
      });
    } catch (error) {
      answer.textContent = error?.message || "Couldn't get an answer.";
    }
  });
  node.append(head, answer, form, chat);
  node.classList.add("on");
  input.focus();
}

/** Wires the Share and Ask buttons; current() gives the card on screen. */
export function tools(phone, current) {
  for (const id of ["tools", "sheet", "toast"]) {
    document.getElementById(id).addEventListener("click", (event) => event.stopPropagation());
  }
  document.getElementById("share").addEventListener("click", () => share(phone, current().kicker));
  document.getElementById("ask").addEventListener("click", () => sheet(current()));
  window.addEventListener("keydown", (event) => {
    if (document.getElementById("sheet").classList.contains("on")) event.stopImmediatePropagation();
  }, true);
}

// "These two should text": one pair at a time, with the draft to edit, a button that opens the
// group chat with it, and "Who else?" for the next pair. Which pairs were sent is remembered.
const SENT_KEY = "mw-pairs-sent";
const sentPairs = () => new Set(JSON.parse(localStorage.getItem(SENT_KEY) || "[]"));
let pairAt = 0;
export function pairsCard(card, data, rerender) {
  const pair = D.pairs[pairAt % D.pairs.length];
  const id = pair.names.join("+");
  const sent = sentPairs();
  card.append(el("div", "kicker", data.kicker));
  card.append(el("div", "big name", pair.names.join(" & ")));
  const quotes = el("div", "quotes");
  pair.said.forEach((text, i) => {
    const quote = el("div", "quote");
    const bubble = el("p", "", text);
    unroll(bubble, text);
    quote.append(bubble, el("span", "", "you, to " + pair.names[i]));
    quotes.append(quote);
  });
  card.append(quotes, el("div", "line small", pair.why + ", and they share no group chat with you"));

  const box = el("div", "draft noshot");
  const text = el("textarea");
  text.value = pair.draft;
  text.rows = 3;
  text.setAttribute("aria-label", "Draft to " + pair.names.join(" and "));
  const row = el("div", "draft-row");
  const send = el("button", "", sent.has(id) ? "Open again" : "Start the group chat");
  send.type = "button";
  send.addEventListener("click", () => {
    compose(pair.names, text.value);
    localStorage.setItem(SENT_KEY, JSON.stringify([...sent.add(id)]));
    send.textContent = "Open again";
  });
  const next = el("button", "ghost", "Who else?");
  next.type = "button";
  next.addEventListener("click", () => {
    pairAt = (pairAt + 1) % D.pairs.length;
    rerender();
  });
  row.append(send, next, el("span", "", `${(pairAt % D.pairs.length) + 1} of ${D.pairs.length}${sent.size ? `, ${sent.size} started` : ""}`));
  box.append(el("label", "", "Draft to both. Edit it, then it opens in Messages for you to send."), text, row);
  box.addEventListener("click", (event) => event.stopPropagation());
  card.append(box);
}

// Unroll a quoted text: the few texts before and after it in its thread, in the bottom sheet.
function thread(quote) {
  const context = D.context[quote];
  const node = document.getElementById("sheet");
  node.replaceChildren();
  const head = el("div", "sheet-head");
  const done = el("button", "", "Close");
  done.type = "button";
  done.addEventListener("click", () => node.classList.remove("on"));
  head.append(el("strong", "", `${context.chat === "group chat" ? "Group chat" : "With " + context.chat}, ${context.when}`), done);
  const list = el("div", "thread");
  const add = ([who, text], here) => {
    const line = el("div", who === "me" ? "t me" : "t");
    if (who !== "me") line.append(el("small", "", who));
    line.append(el("p", here ? "here" : "", text));
    list.append(line);
  };
  context.before.forEach((entry) => add(entry));
  add([document.querySelector(".open")?.dataset.who === "them" ? context.chat : "me", quote], true);
  context.after.forEach((entry) => add(entry));
  node.append(head, list);
  if (context.cut) node.append(el("div", "cut", `${context.cut} ${context.cut === 1 ? "text" : "texts"} left out of this stretch.`));
  node.classList.add("on");
  const here = list.querySelector(".here");
  if (here) list.scrollTop = here.parentElement.offsetTop - list.offsetTop - list.clientHeight / 2 + here.offsetHeight / 2;
}

/** Makes a quoted text open its thread, when there is one. who is "me" or "them". */
export function unroll(node, quote, who = "me") {
  if (!D.context[quote]) return;
  node.classList.add("peek");
  node.dataset.who = who;
  node.title = "See the texts around this";
  node.addEventListener("click", (event) => {
    event.stopPropagation();
    document.querySelectorAll(".open").forEach((other) => other.classList.remove("open"));
    node.classList.add("open");
    thread(quote);
  });
}
