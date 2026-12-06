// A Blend: a short Wrapped of just the owner and one friend or one group chat, said by the owner to them.
// The slides are the ones Blob's own Messages Wrapped makes for a Blend, drawn in this app's style.
import { BLEND_ORDER } from "./slides.js";

const num = (n) => n.toLocaleString("en-US");
const chatOf = (name) => (/\bchat$/i.test(name) ? `the ${name.replace(/^the\s+/i, "")}` : `the ${name.replace(/^the\s+/i, "")} chat`);

/** The slides of one Blend. D is the app's data; offset moves where its colours start, so each Blend looks its own. */
export function blendDeck(b, D, offset = 0) {
  const group = b.type === "group";
  const slides = [{ kind: "cover", kicker: `${D.owner}'s blend with`, name: b.name, word: b.word, tagline: b.tagline, stat: b.stat }];
  if (group) {
    if (b.awards?.length) slides.push({ kind: "awards", kicker: `The ${b.name.replace(/^the\s+/i, "")} awards`, awards: b.awards });
    if (b.months?.some((n) => n > 0)) slides.push({ kind: "months", kicker: `${b.name}, month by month`, months: b.months, loudest: "was the loudest", reviver: b.reviver });
    if (b.only_here?.length >= 3) slides.push({ kind: "wordlist", kicker: `Only in ${chatOf(b.name)}`, words: b.only_here });
    if (b.quiz) slides.push({ kind: "quiz", kicker: "Who sent this?", said: b.quiz.text, options: b.quiz.options, answer: b.quiz.answer });
  } else {
    slides.push({ kind: "stat", kicker: "This year, between us", big: b.texts, unit: "texts", split: [b.received, b.sent, "you sent", "i sent"] });
    if (b.they_start_pct != null) slides.push({ kind: "stat", kicker: "Who texts first?", big: b.they_start_pct, suffix: "%", line: `that's you. i start the other ${100 - b.they_start_pct}%` });
    if (b.their_reply) slides.push({ kind: "stat", kicker: "When i text you out of nowhere, you answer in", big: b.their_reply, line: b.my_reply ? `when you do, i answer in ${b.my_reply}` : "" });
    if (b.after_midnight > 0) slides.push({ kind: "stat", kicker: "After midnight", big: b.after_midnight, unit: "texts between us between 12 and 5 AM" });
    if (b.big_day?.[0] && b.big_day[1] >= 20) slides.push({ kind: "stat", kicker: "Our biggest day", big: b.big_day[0], line: `${num(b.big_day[1])} texts in one day. what happened` });
    if (b.streak >= 3) slides.push({ kind: "stat", kicker: "Longest streak", big: b.streak, unit: "days in a row, texting every day" });
    if (b.months?.some((n) => n > 0)) slides.push({ kind: "months", kicker: "Our year", months: b.months, loudest: "was our month" });
    if (b.line) slides.push({ kind: "say", kicker: `${D.owner} on you`, text: b.line });
  }
  slides.push(D.only
    ? { kind: "end", kicker: "Your turn", title: "Get your own Messages Wrapped", line: "your own Blob reads your texts on your Mac and makes yours", invite: D.invite || "https://blob.cloud" }
    : { kind: "end", kicker: "That's the blend", title: `Send it to ${group ? chatOf(b.name) : b.name}?`, line: `it shows only what's ${group ? "in that chat" : "between you two"}. Blob makes the link and drafts the text, and you send it`,
        to: group ? "the chat" : b.name, ask: group ? `Hey Blob, make me a blended Messages Wrapped for ${chatOf(b.name)}` : `Hey Blob, make me a blended Messages Wrapped between me and ${b.name}` });
  return slides.map((slide, i) => ({ ...slide, p: BLEND_ORDER[(offset + i) % BLEND_ORDER.length] }));
}
