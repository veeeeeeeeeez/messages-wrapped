"""Messages Wrapped: check the words you wrote and build the app's data.json: always the same nine slides, and the Blends.

Usage: python3 -I finish.py <workdir> <year> <appdir>                  the Wrapped
       python3 -I finish.py <workdir> <year> <appdir> --blend "<key>"   one Blend on its own, to share: nothing else is in its data
Reads <workdir>/copy.json (see CARDS.md) and data/analysis_<year>.json. Every number comes from the analysis; copy.json only
holds words. Each quoted text is checked against the real messages. Exits 1 and prints what to fix; fix copy.json and run again.
"""
import collections, datetime, hashlib, json, os, re, subprocess, sys

WORK, YEAR, APP = sys.argv[1], sys.argv[2], sys.argv[3]
ONLY = sys.argv[sys.argv.index("--blend") + 1] if "--blend" in sys.argv else None
spec = json.load(open(f"{WORK}/copy.json"))
A = json.load(open(f"{WORK}/data/analysis_{YEAR}.json"))
rows = [json.loads(l) for l in open(f"{WORK}/data/messages_{YEAR}.jsonl")]
msgs = [r for r in rows if not r["tap"] and r["text"]]
norm = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("“", '"').replace("”", '"')).strip().lower()
FAMILY = re.compile(r"\b(mom|mum|mama|mother|dad|papa|father|grandma|grandpa|granny|nana|aunt|auntie|uncle|parents)\b", re.I)
FLAG = re.compile(r"\bretard|\bn[i1]gg|igger\b|\bfag|\brape|\bslut|\bwhore|\bsuicid", re.I)
SLOP = re.compile(r"—|\bnot just\b|it's not .{3,40}, it's|\bdelve\b|#\w+|!", re.I)
OWNER = spec.get("owner") or A["owner"]
errors, warnings = [], []
err = errors.append

th = collections.defaultdict(list)
for r in msgs: th[r["chat"]].append(r)
index = collections.defaultdict(list)
for c, ms in th.items():
    for i, r in enumerate(ms): index[norm(r["text"])].append((c, i))
unroll = set()
def real(text, where, mine=None, peek=True):
    """A quoted text has to be in the messages word for word; mine=True means sent by the owner, False means received.
    peek=False keeps it from opening its thread when tapped, for a text shown without names."""
    hits = index.get(norm(text or ""))
    if not hits: err(f'{where}: "{(text or "")[:60]}" is not a text in the messages. Quote texts exactly as written.'); return False
    if mine is not None and not any(th[c][i]["me"] == mine for c, i in hits): err(f'{where}: "{text[:60]}" was not {"sent" if mine else "received"} by {OWNER}.'); return False
    if FLAG.search(text): err(f"{where}: that text should never be on a slide."); return False
    if peek: unroll.add(text)
    return True
def words(text, where, limit, family_ok=False):
    """A line you wrote: plain, short, kind, and not about family (the potty mouth roast may name who would be shocked)."""
    if not text or not str(text).strip(): err(f"{where}: missing."); return ""
    text = str(text).strip()
    if len(text) > limit: err(f"{where}: {len(text)} characters; keep it under {limit}.")
    if SLOP.search(text): err(f"{where}: reads as AI writing (em dash, 'not just', hashtag, exclamation mark). Rewrite it plainly.")
    if where.startswith("personality") and re.search(r"\d", text): err(f"{where}: no numbers. Say how they type and what it feels like; the slide shows the numbers itself.")
    if FLAG.search(text): err(f"{where}: has a word that should never be on a slide.")
    if not family_ok and FAMILY.search(text): err(f"{where}: mentions family. Leave family out.")
    return text
names = spec.get("names", {})
short_of = {p["name"]: p["short"] for p in A["top_people"]["people"]}
for k, v in A["blends"]["stats"].items():
    if v.get("name") and not k.startswith("group:"): short_of[k] = v["name"]
show = lambda full: names.get(full) or short_of.get(full) or full.split()[0]
rename = lambda shown: next((v for k, v in names.items() if short_of.get(k) == shown), shown)  # a member shown by first name in the analysis
num = lambda n: f"{n:,}"
def secs(s):
    if s is None: return None
    return f"{max(1, round(s))} sec" if s < 90 else f"{round(s / 60)} min" if s < 5400 else f"{round(s / 3600)} hr"
def shuffled(options, seed):
    return sorted(options, key=lambda o: hashlib.sha256((seed + o).encode()).hexdigest())

# ---- the Blends: numbers from the analysis; a person's also takes one word from copy.json
AWARDS = {"funniest": "Funniest", "clueless": "Hasn't got a clue", "punching_bag": "Punching bag", "dictator": "The dictator", "hater": "Biggest hater"}
def group_awards():
    g, given = A["group"], (spec.get("group") or {}).get("awards") or {}
    members = {rename(m["name"]) for m in g["members"]} | {m["name"] for m in g["members"]}
    need = min(5, g["people"])
    out = []
    for key, label in AWARDS.items():
        if key not in given: continue
        pick = given[key]
        if not (isinstance(pick, list) and len(pick) == 2): err(f'group award {key}: write ["Name", "why"].'); continue
        if pick[0] not in members: err(f"group award {key}: {pick[0]} isn't in {g['name']}. Members: {', '.join(sorted(members))}.")
        out.append(dict(label=label, name=pick[0], why=words(pick[1], f"group award {key}", 70)))
    extra = set(given) - set(AWARDS)
    if extra: err(f"group awards: unknown {sorted(extra)}. The five are {list(AWARDS)}.")
    if len(out) != need: err(f"group awards: {g['name']} has {g['people']} people, so give exactly {need} of the five awards; you gave {len(out)}.")
    if len({a["name"] for a in out}) != len(out): err("group awards: one person can't win two. Give each award to someone different.")
    return out
def stats_awards(g):
    s, share = g["stats_awards"], {m["name"]: m for m in g["members"]}
    pct = lambda m: f"{num(m['texts'])} texts, {max(1, round(100 * m['share']))}% of the chat"
    out = []
    if s.get("main"): out.append(dict(label="Main character", name=s["main"], why=pct(share[s["main"]])))
    if s.get("funniest"): out.append(dict(label="Funniest", name=s["funniest"][0], why=f"{num(s['funniest'][1])} hahas on their texts"))
    if s.get("duo"): out.append(dict(label="The duo", name=" & ".join(s["duo"][0]), why=f"{num(s['duo'][1])} back-and-forths within 5 minutes"))
    if s.get("reviver"): out.append(dict(label="Brings it back to life", name=s["reviver"][0], why=f"revived the chat {num(s['reviver'][1])} times after 6 hours of quiet"))
    return out
def blend(key):
    stats, given = A["blends"]["stats"].get(key), (spec.get("blends") or {}).get(key) or {}
    if not stats: err(f"blend {key}: not in the analysis. Keys: {list(A['blends']['stats'])}."); return None
    where = f"blend {key}"
    if key.startswith("group:"):
        top = stats.get("same_as") == "group"
        g = A["group"] if top else stats
        ranked = sorted(g["members"], key=lambda m: -m["texts"])
        pie = [[m["name"], m["texts"]] for m in ranked[:5]]  # who sent the chat's texts: the five who sent most, then everyone else as one slice
        if len(ranked) > 5: pie.append([f"{len(ranked) - 5} others" if len(ranked) > 6 else ranked[5]["name"], sum(m["texts"] for m in ranked[5:])])
        quiz = next((q for q in g.get("quiz", []) if len({m["name"] for m in g["members"]} - {q["answer"]}) >= 2), None)
        if quiz:
            others = shuffled(sorted({m["name"] for m in g["members"][:8]} - {quiz["answer"]}), quiz["text"])[:2]
            options = shuffled([quiz["answer"]] + others, "o" + quiz["text"])
            quiz = dict(text=quiz["text"], options=options, answer=options.index(quiz["answer"]))
        months = g["months"]
        return dict(type="group", key=key, name=g["name"], pie=pie, texts=g["texts"], people=g["people"], stat=f"{num(g['texts'])} texts, {g['people']} people",
                    awards=group_awards() if top else stats_awards(g), months=months, only_here=g.get("only_here", [])[:5], quiz=quiz,
                    reviver=g["stats_awards"].get("reviver"), line=words(given["line"], f"{where} line", 110) if given.get("line") else None)
    word = words(given.get("word"), f"{where} word", 16)
    if word and len(word.split()) > 1: err(f"{where}: one word, not {len(word.split())}.")
    out = {k: v for k, v in stats.items() if k not in ("words", "sample")}
    out.update(type="person", name=show(key), word=word, stat=f"{num(stats['texts'])} texts this year",
               my_reply=secs(stats["my_reply_s"]), their_reply=secs(stats["their_reply_s"]), line=words(given["line"], f"{where} line", 110) if given.get("line") else None)
    return out

def context_for(quotes):
    """The few texts around each quote, for the sheet that opens when it's tapped."""
    BAD = re.compile(FLAG.pattern + r"|^https?://|" + FAMILY.pattern, re.I)
    out = {}
    for q in quotes:
        c, i = index[norm(q)][0]; ms = th[c]; r = ms[i]
        win = [x for x in ms[max(0, i - 3):i + 4] if abs(x["ts"] - r["ts"]) < 6 * 3600]; k = win.index(r)
        who = lambda x: "me" if x["me"] else show(x["sender"])
        entry = {"chat": "group chat" if r["group"] else show(r["chat_name"]), "when": datetime.datetime.fromtimestamp(r["ts"]).strftime("%b %-d, %-I:%M %p"), "before": [], "after": []}
        cut = 0
        for part_key, part in (("before", win[:k]), ("after", win[k + 1:])):
            for x in part:
                if BAD.search(x["text"]): cut += 1
                else: entry[part_key].append([who(x), x["text"][:220]])
        if cut: entry["cut"] = cut
        if entry["before"] or entry["after"]: out[q] = entry
    return out
def write(data):
    os.makedirs(APP, exist_ok=True)
    json.dump(data, open(f"{APP}/data.json", "w"), ensure_ascii=False)

if ONLY:
    b = blend(ONLY)
    if errors: print("FIX THESE, then run finish.py again:\n- " + "\n- ".join(errors)); sys.exit(1)
    invite = None
    try: invite = (json.loads(subprocess.run(["blob", "platform", "getYourInviteLink"], capture_output=True, text=True, timeout=20).stdout).get("link") or {}).get("link")
    except Exception: pass
    write({"status": "ready", "owner": OWNER, "year": int(YEAR), "only": ONLY, "blends": {ONLY: b}, "invite": invite or "https://blob.cloud", "slides": [], "context": {}, "facts": {}})
    print(f"data.json written: the {b['name']} Blend alone. Nothing else of {OWNER}'s is in it.")
    sys.exit(0)

# ---- 1. opener: the total, sent and received, and a two-bubble thread with no names on it
o = spec.get("open") or {}
def wild(slot, pool, mine):
    found = {norm(x["text"]): x for x in A["opener"][pool]}.get(norm(o.get(slot) or ""))
    if not found: err(f"open {slot}: pick one of opener.{pool}, exactly as written: one wild text, not a common or generic one."); return ""
    return found["text"] if real(found["text"], f"open {slot}", mine=mine, peek=False) else ""
T = A["totals"]
slides = [dict(kind="open", kicker=f"Your {YEAR} in texts", texts=T["texts"], sent=T["sent"], received=T["received"], got=wild("received", "wild_received", False), gave=wild("standout", "wild", True))]

# ---- 2. top five
top5 = A["top_people"]["people"][:5]
given = spec.get("top") or {}
rows5 = []
for p in top5:
    g = given.get(p["name"]) or given.get(p["short"]) or {}
    row = dict(name=show(p["name"]), texts=p["sent"], label=words(g.get("label"), f"top label for {p['short']}", 30))
    if g.get("quote") and real(g["quote"], f"top quote for {p['short']}", mine=True): row["quote"] = g["quote"]
    rows5.append(row)
slides.append(dict(kind="top", kicker="Your top 5", people=rows5, got_a_text=A["top_people"]["got_a_text"], share=A["top_people"]["top5_share"]))

# ---- 3. what they call you
c = spec.get("called") or {}
known = {x["name"]: x for x in A["what_they_call_me"]}
picked = []
for n in (c.get("names") or [])[:5]:
    x = known.get(n.lower())
    if not x: err(f'called: "{n}" isn\'t in what_they_call_me.'); continue
    (first, k), rest = x["top"][0], x["top"][1:]
    first = rename(first)
    who = f"only {first}" if k == x["times"] else f"mostly {first}" if k * 2 > x["times"] else f"{first}, {rename(rest[0][0])} and more" if rest else first
    picked.append(dict(name=n.lower(), times=x["times"], who=who))
if len(A["what_they_call_me"]) >= 3 and len(picked) < 3: err("called: pick three to five names.")
slides.append(dict(kind="called", kicker="They call you", names=sorted(picked, key=lambda x: -x["times"]), fact=words(c.get("fact"), "called fact", 120)))

# ---- 4. intermission: who texted you this?
q = spec.get("quiz") or {}
cand = {norm(x["text"]): x for x in A["quiz"]["texts"]}
hit = cand.get(norm(q.get("text") or ""))
if not hit: err("quiz: text has to be one of quiz.texts, exactly as written.")
else:
    real(hit["text"], "quiz text", mine=False)
    answer = show(hit["sender"])
    wrong = [w for w in dict.fromkeys(q.get("wrong") or []) if w != answer]
    if len(wrong) != 3: err(f"quiz: three wrong answers, all different, none of them {answer}.")
    options = shuffled([answer] + wrong, hit["text"])
    slides.append(dict(kind="quiz", kicker="Who texted you this?", said=hit["text"], options=options, answer=options.index(answer), name=answer,
                       line=words(q.get("line"), "quiz line", 110)))

# ---- 5. words only you say
w = spec.get("words") or {}
have = {x["word"]: x for x in A["words_only_i_say"]}
wl = []
for word in (w.get("words") or [])[:5]:
    x = have.get(word.lower())
    if not x: err(f'words: "{word}" isn\'t in words_only_i_say.'); continue
    quote = (w.get("quotes") or {}).get(word) or next((e for e in x["examples"] if len(e) < 60), None)
    row = dict(word=x["word"], sent=x["sent"], received=x["received"])
    if quote and real(quote, f"words quote for {word}", mine=True): row["quote"] = quote
    wl.append(row)
if len(wl) != 5 and len(A["words_only_i_say"]) >= 5: err("words: pick exactly five.")
slides.append(dict(kind="words", kicker="Words only you say", words=wl, line=words(w.get("line"), "words line", 110)))

# ---- 6. potty mouth
p = spec.get("potty") or {}
cw = A["curses"]["words"][:4]
slides.append(dict(kind="potty", kicker="Potty mouth", texts=A["curses"]["texts_with_a_curse"], one_in=max(1, round(A["curses"]["texts"] / max(A["curses"]["texts_with_a_curse"], 1))),
                   words=[dict(word=x["word"], times=x["times"], on=words((p.get("on") or {}).get(x["word"]), f"potty on for {x['word']}", 48)) for x in cw],
                   roast=words(p.get("roast"), "potty roast", 110, family_ok=True)))

# ---- 7. texting personality
P = A["personality"]
me = spec.get("personality") or {}
name = words(me.get("name"), "personality name", 28)
if name and len(name.split()) > 4: err("personality name: two to four words.")
slides.append(dict(kind="personality", kicker="Your texting personality", name=name, types=words(me.get("types"), "personality types", 72), mood=words(me.get("mood"), "personality mood", 72),
                   you_reply=P["you_reply_pct"], they_reply=P["they_reply_pct"], reply=secs(P["reply_median_s"]), hours=P["hours"], peak_hour=P["peak_hour"]))

# ---- 8. group chat of the year
g = A.get("group")
if g: slides.append(dict(kind="group", kicker="Group chat of the year", name=g["name"], texts=g["texts"], people=g["people"], awards=group_awards()))
else: slides.append(dict(kind="group", kicker="Group chat of the year", name="None", texts=0, people=0, awards=[], line="you kept it one on one all year"))

# ---- 9. your blends are ready: the group chat first, then the rest, then who else could get one
blends = {k: blend(k) for k in A["blends"]["featured"]}
cards = [dict(key=k, type=b["type"], name=b["name"], word=b.get("word"), pie=b.get("pie"), stat=b["stat"]) for k, b in blends.items() if b]
slides.append(dict(kind="blends", kicker="Your blends are ready", cards=cards, more=[dict(name=show(x["key"]), texts=x["texts"]) for x in A["blends"]["who_else"][:6]]))

if len(slides) != 9: err(f"the deck is always nine slides; {len(slides)} could be built. Fix the errors above.")
if errors: print("FIX THESE, then run finish.py again:\n- " + "\n- ".join(errors)); sys.exit(1)

# ---- what the Ask box may know: counts only, no family
facts = {"period": f'{T["first"]} to {T["last"]}', "totals": T,
         "top_people": [{"name": show(x["name"]), "sent": x["sent"], "received": x["received"]} for x in A["top_people"]["people"][:10]],
         "what_they_call_me": [[x["name"], x["times"]] for x in A["what_they_call_me"]], "words_only_i_say": [[x["word"], x["sent"], x["received"]] for x in A["words_only_i_say"][:15]],
         "curses": [[x["word"], x["times"]] for x in A["curses"]["words"]], "personality": {k: v for k, v in P.items() if k not in ("note", "hours")},
         "group_chats": A["group_chats"]["list"][:8]}
write({"status": "ready", "owner": OWNER, "year": int(YEAR), "slides": slides, "blends": blends, "facts": facts, "context": context_for(unroll)})
print(f"data.json written: {len(slides)} slides, {len(blends)} blends, {len(unroll)} quotes with their threads")
if warnings: print("Worth a look:\n- " + "\n- ".join(warnings))
