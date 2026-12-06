"""Messages Wrapped: every number the nine slides and the Blends need, from data/messages_<year>.jsonl -> data/analysis_<year>.json.

Local only. Usage: python3 -I analyze.py <workdir> <year> "<owner first name>"
Family threads (Mom, Dad, ...) are counted in totals and left out of every other section on purpose.
The sections follow the deck: opener, top_people, what_they_call_me, quiz, words_only_i_say, curses, personality, group, blends.
"""
import collections, datetime, json, math, re, statistics, sys

WORK, YEAR, FIRST = sys.argv[1], int(sys.argv[2]), sys.argv[3]
C, DD = collections.Counter, collections.defaultdict
rows = [json.loads(l) for l in open(f"{WORK}/data/messages_{YEAR}.jsonl")]
msgs = [r for r in rows if not r["tap"] and (r["text"] or r["att"])]
taps = [r for r in rows if 2000 <= r["tap"] <= 2007]
dt = lambda r: datetime.datetime.fromtimestamp(r["ts"])
when = lambda r: dt(r).strftime("%b %-d")
low = lambda r: r["text"].lower().replace("’", "'")
FAMILY = re.compile(r"\b(mom|mum|mama|mother|dad|papa|father|grandma|grandpa|granny|nana|aunt|auntie|uncle|sister|brother|sis|bro|wife|husband|parents|family)\b", re.I)
FLAG = re.compile(r"\bretard|\bn[i1]gg|igger\b|\bfag|\brape|\bkill (my|your)self|\bsuicid|\bslut|\bwhore", re.I)
AGENTS = re.compile(r"^(blob|instinct|dots?|poke|chatgpt|claude|r2-?d2)$", re.I)
is_family = lambda name: bool(FAMILY.search(name or ""))
is_code = lambda name: bool(re.fullmatch(r"\+?\d{3,7}", name or ""))  # short codes: banks, 2FA
# Nothing with a link, a long number, or a long unbroken string (a key, a token, a code) is ever a candidate.
clean = lambda t: bool(t) and not FLAG.search(t) and not re.search(r"http|www\.|\w\.(com|co|org|net|io|ai|edu)\b|\d{4,}|\S{26,}", t)
median = lambda xs: statistics.median(xs) if xs else None
tok = lambda s: re.findall(r"[a-z']{3,}", s.lower().replace("’", "'"))
spread = lambda xs, n: xs[:: max(1, len(xs) // n)][:n]
STOP = set("the and you that for with this was are have but not just what when all your can get got out about like its it's i'm don't one would there they them then than will from had has how did yeah yes okay too now going gonna want know think really also still good been were she him her his our who why where here some much more very well back even right over only into need make time see lol lmao haha because cause i'll i've that's can't didn't doesn't you're we're let's lets should could might though tho wait sure maybe actually pretty kinda thing things today tomorrow tonight tmrw tho ima imma wanna yea yep nah bro dude man omg idk lowkey".split())

# ---- threads; an automated sender (an assistant, a bot) writes long and often, and isn't a friend
th = DD(list)
for r in msgs: th[r["chat"]].append(r)
mine = [r for r in msgs if r["me"]]
txt = [r for r in mine if r["text"]]
one = DD(list)  # contact name -> their 1:1 texts with me, in order
for r in msgs:
    if not r["group"]: one[r["chat_name"]].append(r)
def is_bot(name):
    if AGENTS.match(name.strip()): return True
    theirs = [len(r["text"]) for r in one[name] if not r["me"] and r["text"]]
    yours = [len(r["text"]) for r in one[name] if r["me"] and r["text"]]
    return len(theirs) >= 50 and median(theirs) >= 120 and median(theirs) >= 3 * (median(yours) or 0)
bots = {n for n in one if is_bot(n)}
ok_name = lambda n: not is_family(n) and not is_code(n) and n not in bots
ok = lambda r: ok_name(r["chat_name"])

# ---- how a contact is shown: first name, unless that word is a prefix many contacts share ("Pledge Ilan" -> Ilan)
everyone = set(one) | {r["sender"] for r in msgs if r["sender"] != "me"}
firsts = C(n.split()[0] for n in everyone if " " in n and not n.startswith("+"))
def short(name):
    parts = name.split()
    if not parts or name.startswith("+") or "@" in name: return name
    if len(parts) > 1 and firsts[parts[0]] >= 6: return parts[1]
    return parts[0]

A = {"year": YEAR, "owner": FIRST}

# ---- totals
days = C(dt(r).date() for r in mine)
span = (max(days) - min(days)).days + 1 if days else 0
A["totals"] = dict(texts=len(msgs), sent=len(mine), received=len(msgs) - len(mine),
                   people=len({r["chat_name"] for r in mine if not r["group"] and not is_code(r["chat_name"])}),
                   words=sum(len(r["text"].split()) for r in txt), days_in_period=span, days_with_no_text=span - len(days),
                   first=str(min(days)) if days else None, last=str(max(days)) if days else None)

# ---- 1. opener: one wild text only this person would send, and what their texts are about that nobody else's are
content = [r for r in txt if ok(r) and clean(r["text"])]
others = [r for r in msgs if not r["me"] and r["text"] and ok(r) and clean(r["text"])]
names_low = {w for n in everyone for w in tok(n)}
mw, tw = C(w for r in content for w in tok(r["text"])), C(w for r in others for w in tok(r["text"]))
n_mw, n_tw = max(sum(mw.values()), 1), max(sum(tw.values()), 1)
odds = lambda w: math.log((mw[w] + 5) / n_mw) - math.log((tw[w] + 5) / n_tw)  # how much more this person says a word than their friends do
allw = mw + tw; n_all = max(sum(allw.values()), 1)
by_guid = {r["guid"]: r for r in msgs}
landed = C()  # reactions friends gave to a text of mine: a haha counts double
for t in taps:
    if not t["me"] and t["tap"] in (2000, 2003, 2004, 2005) and t["tap_of"] in by_guid and by_guid[t["tap_of"]]["me"]: landed[t["tap_of"]] += 2 if t["tap"] == 2003 else 1
def wildness(r):
    """A one-off text made of words almost nobody texts, more so when it got a reaction. Everyday texts score low on purpose."""
    words = set(tok(r["text"]))
    if len(words) < 5: return -1
    rarest = sorted((-math.log((allw[w] + 1) / n_all) for w in words), reverse=True)[:4]
    return sum(rarest) / 4 + 1.2 * min(landed[r["guid"]], 4)
wild = sorted((r for r in content if 35 <= len(r["text"]) <= 150 and not re.search(r"\bsorry\b|\bapolog", low(r))), key=wildness, reverse=True)[:80]
A["opener"] = dict(
    wild=[dict(text=r["text"], to=("the " + r["chat_name"] + " chat") if r["group"] else short(r["chat_name"]), when=when(r), reactions=landed[r["guid"]]) for r in wild],
    note="standout is one of wild: a single unhinged, very-them text, the kind a friend would screenshot. Not their most common text and not a generic one; longer is fine. Skip any that names a third person unkindly or touches health, money, or work that isn't public.")
uni = [w for w in mw if mw[w] >= 15 and len(w) > 3 and w not in STOP and w not in names_low and not FLAG.search(w)]
pm = C(" ".join(p) for r in content for t in [tok(r["text"])] for p in zip(t, t[1:]) if not (set(p) & names_low))
pt = C(" ".join(p) for r in others for t in [tok(r["text"])] for p in zip(t, t[1:]))
n_pm, n_pt = max(sum(pm.values()), 1), max(sum(pt.values()), 1)
podds = lambda p: math.log((pm[p] + 3) / n_pm) - math.log((pt[p] + 3) / n_pt)
A["opener"]["topics"] = dict(
    words=[[w, mw[w], tw[w]] for w in sorted(uni, key=odds, reverse=True)[:70]],
    phrases=[[p, pm[p], pt[p]] for p in sorted((p for p in pm if pm[p] >= 8 and not all(w in STOP for w in p.split())), key=podds, reverse=True)[:60]],
    note="Each is [it, times you said it, times friends said it], most unusual first. about is one sentence naming four or five specific things this person's texts are about that other people's aren't: a campaign, a place, a project, a running bit, each with what they were doing about it. Never what everyone texts about (food, plans, sleep, class).")

# ---- 2. top people (1:1, no family, no short codes, no bots), by texts sent
by = {n: dict(sent=sum(1 for r in ms if r["me"]), recv=sum(1 for r in ms if not r["me"])) for n, ms in one.items() if ok_name(n)}
people = sorted((n for n in by if by[n]["sent"]), key=lambda n: -by[n]["sent"])
top = people[:14]
sent_11 = sum(by[n]["sent"] for n in people)
allc = C(w for r in txt if not r["group"] and ok(r) for w in tok(r["text"])); N = max(sum(allc.values()), 1)
def hints(n):
    mt = [r["text"] for r in one[n] if r["me"] and r["text"]]
    c = C(w for s in mt for w in tok(s)); k = max(sum(c.values()), 1)
    words = sorted((w for w in c if c[w] >= 6), key=lambda w: -(math.log((c[w] + 1) / k) - math.log((allc[w] - c[w] + 3) / (N - k + 1))))[:8]
    good = [s for s in mt if 12 < len(s) < 80 and clean(s)]
    return dict(words=[[w, c[w]] for w in words], sample=spread(good, 22))
A["top_people"] = dict(
    people=[dict(name=n, short=short(n), sent=by[n]["sent"], received=by[n]["recv"], **(hints(n) if i < 5 else {})) for i, n in enumerate(top)],
    got_a_text=A["totals"]["people"], top5_share=round(100 * sum(by[n]["sent"] for n in top[:5]) / max(len(mine), 1)),
    note="The slide shows the first five. words are what you say to them far more than to anyone else; sample is your texts to them across the year.")

# ---- 3. what they call me: any token starting like the first name, by sender
stem = FIRST.lower()[:3]
calls = DD(C)
for r in msgs:
    if r["me"] or not r["text"] or not ok(r) or is_family(r["sender"]) or r["sender"].startswith("+") or "@" in r["sender"]: continue
    for m in set(re.findall(r"\b(" + re.escape(stem) + r"[a-z]{0,9})\b", low(r))):
        calls[m][short(r["sender"])] += 1
A["what_they_call_me"] = [dict(name=k, times=sum(v.values()), top=v.most_common(4)) for k, v in sorted(calls.items(), key=lambda kv: -sum(kv[1].values())) if sum(v.values()) >= 2][:14]

# ---- 4. quiz: texts I reacted "haha" to, from friends
gid = {r["guid"]: r for r in msgs}
laughed = [gid[r["tap_of"]] for r in rows if r["me"] and r["tap"] == 2003 and r["tap_of"] in gid and not gid[r["tap_of"]]["me"]]
laughed = [r for r in laughed if ok(r) and not is_family(r["sender"]) and not r["sender"].startswith("+")]
A["quiz"] = dict(hahas_given=len(laughed), by=C(short(r["sender"]) for r in laughed).most_common(6),
                 texts=[dict(sender=r["sender"], short=short(r["sender"]), text=r["text"], when=when(r), group=r["group"]) for r in laughed if 18 < len(r["text"]) < 110 and clean(r["text"])][:70],
                 friends=[short(n) for n in top[:12]],
                 note="Pick one text that is funny out of context and could plausibly be from several friends. wrong answers are three other friends from this list.")

# ---- 5. words only I say (sent vs received, 1:1) and who gets them
recv = [r for r in msgs if not r["me"] and r["text"] and ok(r)]
wm = C(w for r in txt if not r["group"] for w in tok(r["text"])); wt = C(w for r in recv if not r["group"] for w in tok(r["text"]))
nm, nt = max(sum(wm.values()), 1), max(sum(wt.values()), 1)
lo = lambda w: math.log((wm[w] + 5) / nm) - math.log((wt[w] + 5) / nt)
sig = []
for w in sorted((w for w in wm if wm[w] >= 25 and w not in names_low), key=lo, reverse=True)[:40]:
    hits = [r for r in txt if re.search(r"\b" + re.escape(w) + r"\b", low(r)) and ok(r)]
    ex = [r for r in hits if 8 < len(r["text"]) < 70 and clean(r["text"])]
    sig.append(dict(word=w, sent=wm[w], received=wt[w], to=C(short(r["chat_name"]) for r in hits).most_common(3), examples=[r["text"] for r in spread(ex, 4)]))
A["words_only_i_say"] = sig

# ---- 6. curse words: how often, to whom, and the words that follow them
CURSES = {"fuck": r"\bf+u+c*k+\w*|\bwtf\b", "shit": r"\b\w*shit\w*\b", "hell": r"\bhell\b", "damn": r"\b(god)?damn\w*", "ass": r"\b(dumb|bad|kick|smart)?ass(hole)?\b", "bitch": r"\bbitch\w*", "bastard": r"\bbastard\w*", "crap": r"\bcrap\w*"}
curses = []
for w, p in CURSES.items():
    hits = [r for r in txt if re.search(p, low(r))]
    okh = [r for r in hits if ok(r)]
    ex = [r for r in okh if 10 < len(r["text"]) < 70 and clean(r["text"])]
    after = C()
    for r in okh:
        for m in re.finditer(p, low(r)):
            nxt = [x for x in tok(low(r)[m.end():])[:3] if x not in STOP and x not in names_low and not FLAG.search(x)]
            if nxt: after[nxt[0]] += 1
    to = C(r["chat_name"] for r in okh).most_common(4)
    said_to = {short(n): [r["text"] for r in spread([r for r in ex if r["chat_name"] == n], 8)] for n, _ in to[:3]}
    curses.append(dict(word=w, times=len(hits), to=[[short(n), k] for n, k in to], after=after.most_common(10), said_to=said_to, examples=[r["text"] for r in spread(ex, 10)]))
anyc = sum(1 for r in txt if any(re.search(p, low(r)) for p in CURSES.values()))
A["curses"] = dict(words=[c for c in sorted(curses, key=lambda c: -c["times"]) if c["times"]], texts_with_a_curse=anyc, texts=len(txt),
                   note="'on' for each word mixes what it was about with who heard it, from said_to: the thing and the person, such as 'the kiln with Sam, parking tickets with Jo'.")

# ---- 7. texting personality: who answers whom, how fast, and when
QUIET, ANSWERED, GAP = 3600, 24 * 3600, 6 * 3600
end_ts = max((r["ts"] for r in rows), default=0)
tap_by_chat = DD(list)
for r in taps: tap_by_chat[r["chat"]].append(r)
def replies(name):
    """Cold opens (a text after an hour of quiet) and whether the other side answered within a day, a tapback counting as an answer."""
    ms = sorted(one[name] + [t for c in {r["chat"] for r in one[name]} for t in tap_by_chat[c]], key=lambda r: r["ts"])
    out = dict(my_waits=[], their_waits=[], my_opens=0, my_open_answered=0, their_opens=0, their_open_answered=0, starts_me=0, starts_them=0)
    open_, prev = None, None
    for x in ms:
        if open_ and x["ts"] - open_["ts"] > ANSWERED: open_ = None
        if open_ and open_["me"] != x["me"]:
            out["my_open_answered" if open_["me"] else "their_open_answered"] += 1
            if not x["tap"]: out["my_waits" if x["me"] else "their_waits"].append(x["ts"] - open_["ts"])
            open_ = None
        elif not open_ and not x["tap"] and (not prev or x["ts"] - prev["ts"] >= QUIET) and end_ts - x["ts"] > ANSWERED:
            open_ = x; out["my_opens" if x["me"] else "their_opens"] += 1
        if not x["tap"]:
            if not prev or x["ts"] - prev["ts"] > GAP: out["starts_me" if x["me"] else "starts_them"] += 1
            prev = x
    return out
real = [n for n in people if by[n]["sent"] >= 3 and by[n]["recv"] >= 3]
R = {n: replies(n) for n in real}
tot = lambda k: sum(R[n][k] for n in real)
my_waits = [w for n in real for w in R[n]["my_waits"]]
their_waits = [w for n in real for w in R[n]["their_waits"]]
hours = [0] * 24
for r in mine: hours[dt(r).hour] += 1
emoji = C(e for r in txt if ok(r) for e in re.findall(r"[\U0001F300-\U0001FAFF☀-➿]", r["text"]))
lens = [len(r["text"].split()) for r in txt]
A["personality"] = dict(
    you_reply_pct=round(100 * tot("their_open_answered") / max(tot("their_opens"), 1)), they_reply_pct=round(100 * tot("my_open_answered") / max(tot("my_opens"), 1)),
    their_opens=tot("their_opens"), my_opens=tot("my_opens"),
    reply_median_s=median(my_waits), their_reply_median_s=median(their_waits), within_5_min_pct=round(100 * sum(1 for w in my_waits if w <= 300) / max(len(my_waits), 1)),
    starts_pct=round(100 * tot("starts_me") / max(tot("starts_me") + tot("starts_them"), 1)),
    hours=hours, peak_hour=hours.index(max(hours)) if mine else None, after_midnight=sum(hours[:5]),
    style=dict(median_words=median(lens), one_word_pct=round(100 * sum(1 for n in lens if n == 1) / max(len(lens), 1)), lowercase_pct=round(100 * sum(1 for r in txt if r["text"] == r["text"].lower()) / max(len(txt), 1)),
               question_pct=round(100 * sum(1 for r in txt if "?" in r["text"]) / max(len(txt), 1)), top_emoji=emoji.most_common(5),
               follow_up_pct=round(100 * sum(1 for ms in one.values() for a, b in zip(ms, ms[1:]) if a["me"] and b["me"] and b["ts"] - a["ts"] < 60) / max(len(mine), 1))),
    voice_sample=[r["text"] for r in spread([r for r in content if 14 < len(r["text"]) < 120], 90)],
    note="name, types and mood come from reading voice_sample (and the samples under top_people): how they type and what it feels like, never a count. style is only a hint. A cold open is a text after an hour of quiet; answered means a reply or tapback within a day. you_reply_pct is theirs you answered, they_reply_pct is yours they answered. follow_up_pct is your texts sent within a minute of your own last one.")

# ---- 8. group chats: one chat can be several threads with the same name (SMS and iMessage), so they're merged by name
named = {}
for r in rows:
    if r["group"]: named.setdefault(r["chat"], r["chat_name"])
group_of = {c: "group:" + n for c, n in named.items()}
G = DD(list)
for r in msgs:
    if r["group"] and ok(r): G[group_of[r["chat"]]].append(r)
for ms in G.values(): ms.sort(key=lambda r: r["ts"])
gtaps = DD(list)
for r in taps:
    if r["chat"] in group_of: gtaps[group_of[r["chat"]]].append(r)
who = lambda r: "me" if r["me"] else r["sender"]
shown_name = lambda w: FIRST if w == "me" else short(w)
ASKS = re.compile(r"^(wait|what|huh|who|when|where|which|how|is it|are we|do we|did we)\b|\?\s*$", re.I)
BOSSY = re.compile(r"\b(everyone|everybody|y'?all|need to|needs to|have to|be there|be ready|mandatory|required|rsvp|venmo|pay me|sign up|fill out|do not|don't be|make sure|listen|reminder|by (tonight|tmrw|tomorrow|eod|noon|\d))\b|^[A-Z0-9 !?.']{12,}$")
HATES = re.compile(r"\b(hate|trash|mid|worst|terrible|sucks?|stupid|dumb|lame|boo+|cringe|annoying|overrated|hell no|no shot|ridiculous|embarrassing|disgusting|gross|fraud|washed|clown)\b", re.I)
def group_stats(key, deep):
    ms, tp = G[key], gtaps[key]
    byid = {r["guid"]: r for r in ms}
    senders = C(who(r) for r in ms)
    members = [w for w, _ in senders.most_common() if w == "me" or not (w.startswith("+") or "@" in w or w == "?")]
    got, gave = DD(C), DD(C)
    fans, laughs_on = C(), C()
    for t in tp:
        target = byid.get(t["tap_of"])
        if not target or who(target) == who(t): continue
        got[who(target)][t["tap"]] += 1; gave[who(t)][t["tap"]] += 1; fans[(who(t), who(target))] += 1
        if t["tap"] == 2003: laughs_on[target["guid"]] += 1
    pairs, revives, months = C(), C(), [0] * 12
    for prev, r in zip([None] + ms, ms):
        months[dt(r).month - 1] += 1
        if prev and r["ts"] - prev["ts"] > GAP: revives[who(r)] += 1
        if prev and who(prev) != who(r) and r["ts"] - prev["ts"] <= 300: pairs[tuple(sorted((who(prev), who(r))))] += 1
    mentions, laughed_about = C(), C()
    first_of = {m: shown_name(m).lower() for m in members}
    for r in ms:
        if not r["text"]: continue
        words = set(tok(r["text"]))
        for m, f in first_of.items():
            if m != who(r) and f in words: mentions[m] += 1; laughed_about[m] += laughs_on[r["guid"]]
    def member(m):
        mine_ = [r for r in ms if who(r) == m and r["text"]]
        base = dict(name=shown_name(m), texts=senders[m], share=round(senders[m] / max(len(ms), 1), 3), hahas_got=got[m][2003], revives=revives[m])
        if not deep: return base
        good = [r for r in mine_ if 12 < len(r["text"]) < 110 and clean(r["text"])]
        loved = sorted(good, key=lambda r: -laughs_on[r["guid"]])[:5]
        about = [r for r in ms if r["text"] and who(r) != m and first_of[m] in set(tok(r["text"])) and 12 < len(r["text"]) < 110 and clean(r["text"])]
        return dict(base, reactions_got=dict(love=got[m][2000], like=got[m][2001], dislike=got[m][2002], haha=got[m][2003], emphasis=got[m][2004], question=got[m][2005]),
                    reactions_given=dict(love=gave[m][2000], like=gave[m][2001], dislike=gave[m][2002], haha=gave[m][2003], emphasis=gave[m][2004], question=gave[m][2005]),
                    asks=sum(1 for r in mine_ if ASKS.search(r["text"].strip())), bossy=sum(1 for r in mine_ if BOSSY.search(r["text"])), hates=sum(1 for r in mine_ if HATES.search(r["text"])),
                    named_by_others=mentions[m], laughs_when_named=laughed_about[m],
                    sample=[r["text"] for r in loved] + [r["text"] for r in spread([r for r in good if r not in loved], 12)],
                    said_about_them=[shown_name(who(r)) + ": " + r["text"] for r in spread(about, 6)])
    ranked = [member(m) for m in members]
    out = dict(key=key, name=key[6:], texts=len(ms), mine=senders["me"], my_share=round(senders["me"] / max(len(ms), 1), 3), people=len(members), members=ranked, months=months)
    funny = max((m for m in ranked if m["hahas_got"] >= 3), key=lambda m: m["hahas_got"], default=None)
    duo = [x for x in pairs.most_common(1) if x[1] >= 10]
    reviver = [x for x in revives.most_common(1) if x[1] >= 5 and (x[0] == "me" or x[0] in members)]
    out["stats_awards"] = dict(main=ranked[0]["name"] if ranked else None, funniest=funny and [funny["name"], funny["hahas_got"]],
                               duo=duo and [[shown_name(x) for x in duo[0][0]], duo[0][1]], ghost=ranked[-1]["name"] if len(ranked) > 2 else None,
                               reviver=reviver and [shown_name(reviver[0][0]), reviver[0][1]])
    here = C(w for r in ms if clean(r["text"]) for w in tok(r["text"]))
    out["only_here"] = [[w, n] for w, n in sorted(here.items(), key=lambda kv: -kv[1]) if n >= 8 and n >= 0.7 * everyword[w] and w not in STOP and w not in names_low][:6]
    quiz = [r for r in ms if laughs_on[r["guid"]] >= 1 and r["text"] and 18 < len(r["text"]) < 110 and clean(r["text"]) and who(r) in members]
    out["quiz"] = [dict(text=r["text"], answer=shown_name(who(r)), hahas=laughs_on[r["guid"]]) for r in sorted(quiz, key=lambda r: -laughs_on[r["guid"]])[:10]]
    fan = fans.most_common(1)
    out["biggest_fan"] = fan and [shown_name(fan[0][0][0]), shown_name(fan[0][0][1]), fan[0][1]]
    return out
everyword = C(w for r in msgs if r["text"] for w in tok(r["text"]))
ranked_groups = sorted((k for k in G if sum(1 for r in G[k] if r["me"]) >= 10), key=lambda k: -len(G[k]))
A["group_chats"] = dict(count=len(G), in_groups_sent=sum(1 for r in mine if r["group"]), list=[dict(key=k, name=k[6:], texts=len(G[k]), mine=sum(1 for r in G[k] if r["me"])) for k in ranked_groups[:12]])
A["group"] = dict(group_stats(ranked_groups[0], True),
                  awards=["funniest", "clueless", "punching_bag", "dictator", "hater"],
                  note="Give min(5, people) awards, each to a different person, from the samples first and the counts second. With fewer than five people, keep the awards that fit best. A member with the owner's first name is the owner.") if ranked_groups else None

# ---- 9. blends: the group chat of the year, then the people and chats texted most; and who else could get one
def person_stats(n):
    ms = [r for r in one[n]]
    r_ = R.get(n) or replies(n)
    dayc = C(dt(r).date() for r in ms)
    streak = best = 0; prev = None
    for d in sorted(dayc):
        streak = streak + 1 if prev and (d - prev).days == 1 else 1
        best, prev = max(best, streak), d
    months = [0] * 12
    for r in ms: months[dt(r).month - 1] += 1
    bigday = dayc.most_common(1)[0] if dayc else (None, 0)
    starts = r_["starts_me"] + r_["starts_them"]
    return dict(key=n, name=short(n), texts=len(ms), sent=by[n]["sent"], received=by[n]["recv"],
                they_start_pct=round(100 * r_["starts_them"] / starts) if starts >= 10 else None,
                my_reply_s=median(r_["my_waits"]) if len(r_["my_waits"]) >= 10 else None, their_reply_s=median(r_["their_waits"]) if len(r_["their_waits"]) >= 10 else None,
                after_midnight=sum(1 for r in ms if dt(r).hour < 5), big_day=[bigday[0].strftime("%b %-d") if bigday[0] else None, bigday[1]], streak=best, months=months)
by_total = sorted((n for n in people if by[n]["recv"] >= 20), key=lambda n: -(by[n]["sent"] + by[n]["recv"]))
cand = [(by[n]["sent"] + by[n]["recv"], n) for n in by_total[:12]] + [(len(G[k]) * 1.5, k) for k in ranked_groups[1:4]]
featured, extra_groups = ([ranked_groups[0]] if ranked_groups else []), 0
for _, k in sorted(cand, reverse=True):
    if len(featured) >= 5: break
    if k.startswith("group:"):
        if extra_groups: continue
        extra_groups += 1
    featured.append(k)
blends = {}
for k in featured + [n for n in by_total[:12] if n not in featured]:
    if k.startswith("group:"): blends[k] = group_stats(k, False) if k != (ranked_groups[0] if ranked_groups else None) else dict(key=k, same_as="group")
    else: blends[k] = dict(person_stats(k), **({"words": hints(k)["words"], "sample": hints(k)["sample"][:14]} if k in featured and k not in top[:5] else {}))
A["blends"] = dict(featured=featured, stats=blends, who_else=[dict(key=n, name=short(n), texts=by[n]["sent"] + by[n]["recv"]) for n in by_total if n not in featured][:8],
                   note="Each featured key needs a word (a person: your relationship in one word) or a tagline (a group: 'a group of x that does y'). People in top_people have their words and sample there.")

json.dump(A, open(f"{WORK}/data/analysis_{YEAR}.json", "w"), ensure_ascii=False, indent=1, default=str)
print("analysis written:", {k: (len(v) if hasattr(v, "__len__") else v) for k, v in A.items()})
