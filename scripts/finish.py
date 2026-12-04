"""Messages Wrapped: check the cards you wrote and turn them into the app's data.json.

Usage: python3 -I finish.py <workdir> <year> <appdir>
Reads <workdir>/cards.json (see CARDS.md), verifies every quoted text against the real messages,
adds colours, phone handles for buttons, the thread around each quote, and the facts the Ask box uses.
Exits 1 and prints what to fix if a quote isn't a real text or breaks a rule; fix cards.json and run again.
"""
import collections, datetime, json, os, re, sqlite3, sys

WORK, YEAR, APP = sys.argv[1], sys.argv[2], sys.argv[3]
spec = json.load(open(f"{WORK}/cards.json"))
A = json.load(open(f"{WORK}/data/analysis_{YEAR}.json"))
rows = [json.loads(l) for l in open(f"{WORK}/data/messages_{YEAR}.jsonl")]
msgs = [r for r in rows if not r["tap"] and r["text"]]
norm = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"')).strip().lower()
FAMILY = re.compile(r"\b(mom|mum|mama|mother|dad|papa|father|grandma|grandpa|granny|nana|aunt|auntie|uncle|parents)\b", re.I)
FLAG = re.compile(r"\bretard|\bn[i1]gg|igger\b|\bfag|\brape|\bslut|\bwhore|\bsuicid", re.I)
SLOP = re.compile(r"—|\bnot just\b|it's not .{3,40}, it's|\bdelve\b|#\w+", re.I)
people = spec.get("people", {})  # short name on the cards -> contact name in Messages
full = lambda short: people.get(short, short)
errors, warnings = [], []

th = collections.defaultdict(list)
for r in msgs: th[r["chat"]].append(r)
index = collections.defaultdict(list)
for c, ms in th.items():
    for i, r in enumerate(ms): index[norm(r["text"])].append((c, i))

# ---- every quoted text must be a real text
def quotes_of(card):
    for q in card.get("quotes", []):
        if not (len(q) > 2 and q[2] == "fact"): yield q[0], "quote"  # ["...", "caption", "fact"] is a fact shown in a bubble, not a text
    for b in card.get("bars", []):
        if len(b) > 2 and b[2]: yield b[2], "quote"
    if card.get("said"): yield card["said"][1], "quote"
    for b in card.get("bubbles", []):
        if b[0] != "cap": yield b[1], "bubble"
    for a in card.get("actions", []): yield None, None
PALETTES = [["#0e0e10", "#f4ede0", "#ff4b1f", "#2b4bff"], ["#ff7ac6", "#0e0e10", "#ff4b1f", "#ffd23f"], ["#00c2a8", "#0e0e10", "#c6f432", "#2b4bff"],
            ["#2b4bff", "#f4ede0", "#6b2bd9", "#00c2a8"], ["#ffd23f", "#0e0e10", "#ff4b1f", "#00c2a8"], ["#f4ede0", "#0e0e10", "#ff7ac6", "#c6f432"],
            ["#6b2bd9", "#f4ede0", "#2b4bff", "#ff7ac6"], ["#c6f432", "#0e0e10", "#00c2a8", "#ff7ac6"], ["#ff4b1f", "#0e0e10", "#ffd23f", "#ff7ac6"]]
cards = spec.get("cards", [])
context = {}
unroll = set()
for n, card in enumerate(cards):
    label = f'card {n + 1} "{card.get("kicker", "?")}"'
    if not card.get("kicker"): errors.append(f"{label}: needs a kicker")
    card.setdefault("c", PALETTES[n % len(PALETTES)])
    text = json.dumps(card, ensure_ascii=False)
    # Family is checked in what you wrote (headings, lines, captions, row labels), not inside quoted texts.
    yours = [card.get(k, "") for k in ("kicker", "line", "foot", "sub")] + [q[1] for q in card.get("quotes", []) if len(q) > 1]
    yours += [str(x) for row in card.get("rows", []) for x in row] + [str(card.get("big", ""))]
    if FAMILY.search(" | ".join(map(str, yours))): errors.append(f"{label}: mentions family. Leave family out of the cards.")
    if FLAG.search(text): errors.append(f"{label}: has a slur or a line that should never be on a card.")
    for field in ("line", "foot", "sub"):
        if card.get(field) and SLOP.search(card[field]): errors.append(f"{label}: {field} reads as AI writing (em dash, 'not just', hashtag). Rewrite it plainly.")
    if card.get("line") and len(card["line"]) > 150: warnings.append(f"{label}: line is long ({len(card['line'])} characters); aim under 120.")
    for q, kind in quotes_of(card):
        if q is None: continue
        if norm(q) not in index: errors.append(f"{label}: \"{q[:60]}\" is not a text in the messages. Quote texts exactly as written.")
        elif kind == "quote": unroll.add(q)
    for a in card.get("actions", []):
        for name in a[1]:
            if FAMILY.search(full(name)): errors.append(f"{label}: no action buttons to family.")
    if card.get("guess") and not (card.get("said") and card.get("big")): errors.append(f"{label}: a quiz needs said, guess and big (the answer).")
pairs = spec.get("pairs", [])
for p in pairs:
    for q in p.get("said", []):
        if norm(q) not in index: errors.append(f'pair {" & ".join(p["names"])}: "{q[:60]}" is not a real text.')
        else: unroll.add(q)
keeps = [c for c in cards if c.get("keep")]
groups = {c.get("g") for c in cards if c.get("g")}
if not any(c.get("end") for c in cards): cards.append({"keep": True, "end": True, "c": PALETTES[6], "kicker": "That's this cut"})
if len(groups) < 12: warnings.append(f"only {len(groups)} groups of cards besides the kept ones; aim for 16 or more so Generate new has something new.")
if errors:
    print("FIX THESE, then run finish.py again:\n- " + "\n- ".join(errors)); sys.exit(1)

# ---- the thread around each quote
BAD = re.compile(FLAG.pattern + r"|^https?://|" + FAMILY.pattern, re.I)
short_of = {v: k for k, v in people.items()}
for q in unroll:
    c, i = index[norm(q)][0]; ms = th[c]; r = ms[i]
    win = [x for x in ms[max(0, i - 3):i + 4] if abs(x["ts"] - r["ts"]) < 6 * 3600]; k = win.index(r)
    who = lambda x: "me" if x["me"] else short_of.get(x["sender"], x["sender"]).split()[0]
    entry = {"chat": "group chat" if r["group"] else short_of.get(r["chat_name"], r["chat_name"]), "when": datetime.datetime.fromtimestamp(r["ts"]).strftime("%b %-d, %-I:%M %p"), "before": [], "after": []}
    cut = 0
    for key, part in (("before", win[:k]), ("after", win[k + 1:])):
        for x in part:
            if BAD.search(x["text"]): cut += 1
            else: entry[key].append([who(x), x["text"][:220]])
    if cut: entry["cut"] = cut
    if entry["before"] or entry["after"]: context[q] = entry

# ---- where each button's draft goes
handles = {}
wanted = {name for c in cards for a in c.get("actions", []) for name in a[1]} | {name for c in cards if c.get("share") for name in c["share"][0]} | {name for p in pairs for name in p["names"]}
try:
    db = sqlite3.connect("file:" + os.path.expanduser("~/Library/Messages/chat.db") + "?mode=ro", uri=True)
    ident = {r[0]: r[1] for r in db.execute("select rowid,chat_identifier from chat")}
    for name in wanted:
        chats = collections.Counter(r["chat"] for r in msgs if r["chat_name"] == full(name) and not r["group"])
        if chats: handles[name] = ident.get(chats.most_common(1)[0][0])
        else: warnings.append(f"no 1:1 thread found for {name}; its button will say no number saved.")
except Exception as e:
    warnings.append(f"couldn't read handles: {e}")

# ---- what the Ask box may know: counts only, no family, nothing about who is neglected
facts = {"period": f'{A["totals"]["first"]} to {A["totals"]["last"]}', "totals": {k: v for k, v in A["totals"].items() if k != "by_month"},
         "top_people": [{"name": short_of.get(p["name"], p["name"]), "sent": p["sent"], "received": p["received"]} for p in A["top_people"][:10]],
         "what_they_call_me": [[c["name"], c["times"]] for c in A["what_they_call_me"]], "words_only_i_say": [[w["word"], w["sent"], w["received"]] for w in A["words_only_i_say"][:15]],
         "curses": [[c["word"], c["times"]] for c in A["curses"]["words"]], "coming": {k: A["coming"][k] for k in ("times_said", "median_minutes", "within_5_min")},
         "group_chats": A["group_chats"][:8], "themes": {k: {"times": v["times"], "to": v["to"][:3]} for k, v in A["themes"].items()}, "moods_pct": spec.get("moods", {})}

out = {"status": "ready", "owner": spec.get("owner", A["owner"]), "year": int(YEAR), "cards": cards, "pairs": pairs, "facts": facts, "handles": handles, "context": context}
os.makedirs(APP, exist_ok=True)
json.dump(out, open(f"{APP}/data.json", "w"), ensure_ascii=False)
print(f"data.json written: {len(cards)} cards ({len(keeps)} kept, {len(groups)} groups), {len(pairs)} pairs, {len(context)} threads, {len(handles)} handles")
if warnings: print("Worth a look:\n- " + "\n- ".join(warnings))
