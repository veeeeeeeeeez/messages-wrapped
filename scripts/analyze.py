"""Messages Wrapped: everything the card writer needs, from data/messages_<year>.jsonl -> data/analysis_<year>.json.

Local only. Usage: python3 -I analyze.py <workdir> <year> "<owner first name>" [--progress CMD]
Family threads (Mom, Dad, ...) are counted in totals and left out of every other section on purpose.
"""
import collections, datetime, itertools, json, math, os, re, statistics, sqlite3, sys

WORK, YEAR, FIRST = sys.argv[1], int(sys.argv[2]), sys.argv[3]
C, DD = collections.Counter, collections.defaultdict
rows = [json.loads(l) for l in open(f"{WORK}/data/messages_{YEAR}.jsonl")]
msgs = [r for r in rows if not r["tap"] and (r["text"] or r["att"])]
dt = lambda r: datetime.datetime.fromtimestamp(r["ts"])
when = lambda r: dt(r).strftime("%a %b %-d, %-I:%M %p")
low = lambda r: r["text"].lower().replace("’", "'")
FAMILY = re.compile(r"\b(mom|mum|mama|mother|dad|papa|father|grandma|grandpa|granny|nana|aunt|auntie|uncle|sister|brother|sis|bro|wife|husband|parents|family)\b", re.I)
FLAG = re.compile(r"\bretard|\bn[i1]gg|igger\b|\bfag|\brape|\bkill (my|your)self|\bsuicid|\bslut|\bwhore", re.I)
is_family = lambda name: bool(FAMILY.search(name or ""))
is_code = lambda name: bool(re.fullmatch(r"\+?\d{3,7}", name or ""))  # short codes: banks, 2FA
ok = lambda r: not is_family(r["chat_name"]) and not is_code(r["chat_name"])
clean = lambda t: not FLAG.search(t) and not t.startswith("http")
mine = [r for r in msgs if r["me"]]
txt = [r for r in mine if r["text"]]
th = DD(list)
for r in msgs: th[r["chat"]].append(r)
A = {"year": YEAR, "owner": FIRST}

# ---- totals
days = C(dt(r).date() for r in mine)
span = (max(days) - min(days)).days + 1 if days else 0
A["totals"] = dict(sent=len(mine), received=len(msgs) - len(mine), people=len({r["chat_name"] for r in mine if not r["group"]}),
                   words=sum(len(r["text"].split()) for r in txt), days_in_period=span, days_with_no_text=span - len(days),
                   first=str(min(days)) if days else None, last=str(max(days)) if days else None,
                   by_month=sorted(C(dt(r).strftime("%m") for r in mine).items()))

# ---- people (1:1, no family, no short codes)
by = DD(lambda: dict(sent=0, recv=0))
for r in msgs:
    if r["group"] or not ok(r): continue
    by[r["chat_name"]]["sent" if r["me"] else "recv"] += 1
people = sorted(by, key=lambda n: -by[n]["sent"])
top = people[:14]
A["top_people"] = [dict(name=n, sent=by[n]["sent"], received=by[n]["recv"], share_of_all_sent=round(by[n]["sent"] / max(len(mine), 1), 3)) for n in top]

# ---- what they call me: any token starting like the first name, by sender
stem = FIRST.lower()[:3]
calls = DD(C)
for r in msgs:
    if r["me"] or not r["text"] or not ok(r): continue
    for m in set(re.findall(r"\b(" + re.escape(stem) + r"[a-z]{0,9})\b", low(r))):
        calls[m][r["sender"]] += 1
A["what_they_call_me"] = [dict(name=k, times=sum(v.values()), top=v.most_common(4)) for k, v in sorted(calls.items(), key=lambda kv: -sum(kv[1].values())) if sum(v.values()) >= 2][:12]

# ---- words only I say (sent vs received, 1:1) and who gets them
tok = lambda s: re.findall(r"[a-z']{3,}", s.lower().replace("’", "'"))
recv = [r for r in msgs if not r["me"] and r["text"] and ok(r)]
wm = C(w for r in txt if not r["group"] for w in tok(r["text"])); wt = C(w for r in recv if not r["group"] for w in tok(r["text"]))
nm, nt = max(sum(wm.values()), 1), max(sum(wt.values()), 1)
lo = lambda w: math.log((wm[w] + 5) / nm) - math.log((wt[w] + 5) / nt)
sig = []
for w in sorted((w for w in wm if wm[w] >= 25), key=lo, reverse=True)[:40]:
    hits = [r for r in txt if re.search(r"\b" + re.escape(w) + r"\b", low(r)) and ok(r)]
    ex = [r for r in hits if 8 < len(r["text"]) < 70 and clean(r["text"])]
    sig.append(dict(word=w, sent=wm[w], received=wt[w], to=C(r["chat_name"] for r in hits).most_common(3), examples=[[r["chat_name"], r["text"]] for r in ex[:: max(1, len(ex) // 4)][:4]]))
A["words_only_i_say"] = sig

# ---- one word per friend: what I say to each top friend far more than to anyone else
allc = C(w for r in txt if not r["group"] and ok(r) for w in tok(r["text"])); N = max(sum(allc.values()), 1)
per = {}
for n in top:
    mt = [r["text"] for r in txt if r["chat_name"] == n and not r["group"]]
    if len(mt) < 150: continue
    c = C(w for s in mt for w in tok(s)); k = max(sum(c.values()), 1)
    words = sorted((w for w in c if c[w] >= 6), key=lambda w: -(math.log((c[w] + 1) / k) - math.log((allc[w] - c[w] + 3) / (N - k + 1))))[:8]
    per[n] = [dict(word=w, to_them=c[w], to_everyone=allc[w], examples=[s for s in mt if re.search(r"\b" + re.escape(w) + r"\b", s.lower()) and 8 < len(s) < 70 and clean(s)][:3]) for w in words]
A["one_word_per_friend"] = per

# ---- curse words
CURSES = {"fuck": r"\bf+u+c*k+\w*|\bwtf\b", "shit": r"\b\w*shit\w*\b", "hell": r"\bhell\b", "damn": r"\b(god)?damn\w*", "ass": r"\b(dumb|bad|kick|smart)?ass(hole)?\b", "bitch": r"\bbitch\w*", "bastard": r"\bbastard\w*", "crap": r"\bcrap\w*"}
curses, anyc = [], 0
for w, p in CURSES.items():
    hits = [r for r in txt if re.search(p, low(r))]
    okh = [r for r in hits if ok(r)]
    ex = [r for r in okh if 10 < len(r["text"]) < 60 and clean(r["text"])]
    curses.append(dict(word=w, times=len(hits), to=C(r["chat_name"] for r in okh).most_common(4), examples=[[r["chat_name"], r["text"]] for r in ex[:: max(1, len(ex) // 6)][:6]]))
anyc = sum(1 for r in txt if any(re.search(p, low(r)) for p in CURSES.values()))
A["curses"] = dict(words=sorted(curses, key=lambda c: -c["times"]), texts_with_a_curse=anyc, texts=len(txt))

# ---- "coming" -> "here"
COME, HERE = r"^(coming|omw|on my way|otw|otw!|omw!)\b[!. ]*$", r"^(here|outside|i'm here|im here|downstairs|i'm outside|im outside|out front)[!. ]*$"
pairs_c, said = [], 0
for ms in th.values():
    if not ok(ms[0]): continue
    last = None
    for i, r in enumerate(ms):
        if not r["me"] or not r["text"]: continue
        if re.match(COME, low(r).strip()):
            said += 1
            if last is None or r["ts"] - ms[last]["ts"] > 4 * 3600: last = i
        elif re.match(HERE, low(r).strip()) and last is not None and r["ts"] - ms[last]["ts"] < 4 * 3600:
            pairs_c.append((round((r["ts"] - ms[last]["ts"]) / 60), ms[0]["chat_name"], when(ms[last]),
                            [("ME" if x["me"] else x["sender"].split()[0]) + ": " + x["text"][:110] for x in ms[last:i + 1] if x["text"]][:45])); last = None
pairs_c.sort(reverse=True)
mins = [p[0] for p in pairs_c]
A["coming"] = dict(times_said=said, matched=len(mins), median_minutes=statistics.median(mins) if mins else None,
                   within_5_min=sum(1 for m in mins if m <= 5), longest=[dict(minutes=p[0], who=p[1], when=p[2], thread=p[3]) for p in pairs_c[:3]],
                   note="Read each longest thread: a long gap is only a story if the same errand runs through it.")

# ---- remember when: the busiest hour in each month (no family), with an excerpt
bursts = []
best = {}
for c, ms in th.items():
    if not ok(ms[0]): continue
    j = 0
    for i in range(len(ms)):
        while ms[i]["ts"] - ms[j]["ts"] > 3600: j += 1
        n = i - j + 1; me_n = sum(1 for x in ms[j:i + 1] if x["me"]); mo = dt(ms[j]).month
        key = (mo, c)
        if me_n >= 12 and n >= 40 and (key not in best or n > best[key][0]): best[key] = (n, c, j, i)
bymo = DD(list)
for (mo, c), v in best.items(): bymo[mo].append(v)
for mo in sorted(bymo):
    for n, c, j, i in sorted(bymo[mo], reverse=True)[:3]:  # top three threads that month, for variety across people
        ms = [x for x in th[c][j:i + 1] if x["text"]]
        lines = [("ME" if x["me"] else x["sender"].split()[0]) + ": " + x["text"][:120] for x in ms if clean(x["text"]) and len(x["text"]) > 6]
        bursts.append(dict(month=mo, texts_in_hour=n, mine=sum(1 for x in ms if x["me"]), who=th[c][0]["chat_name"], group=th[c][0]["group"],
                           when=when(th[c][j]), excerpt=lines[:: max(1, len(lines) // 30)][:30]))
A["remember_when"] = bursts

# ---- group chats, and a pattern in how contacts are saved
g, gm = C(), C()
for r in msgs:
    if r["group"] and ok(r): g[r["chat_name"]] += 1; gm[r["chat_name"]] += r["me"]
A["group_chats"] = [dict(name=n, texts=c, mine=gm[n], share=round(gm[n] / c, 2)) for n, c in g.most_common(30) if not re.match(r"^(\+|[A-Z][\w.'-]*( [A-Z][\w.'-]*)*,)", n)][:14]
names = {r["chat_name"] for r in msgs if not r["group"]} | {r["sender"] for r in msgs if r["sender"] != "me"}
firsts = C(n.split()[0] for n in names if " " in n and not n.startswith("+"))
A["contact_prefixes"] = [dict(prefix=p, contacts=sorted(n for n in names if n.startswith(p + " "))[:25], count=c) for p, c in firsts.most_common(4) if c >= 6]

# ---- texts I reacted "haha" to (quiz material), and who gets my hahas
gid = {r["guid"]: r for r in msgs}
laughed = [gid[r["tap_of"]] for r in rows if r["me"] and r["tap"] == 2003 and r["tap_of"] in gid and not gid[r["tap_of"]]["me"]]
laughed = [r for r in laughed if ok(r) and not is_family(r["sender"])]
A["hahas_given"] = dict(total=len(laughed), by=C(r["sender"] for r in laughed).most_common(6),
                        texts=[[r["sender"], r["text"], when(r), r["group"]] for r in laughed if 18 < len(r["text"]) < 110 and clean(r["text"])][:60])

# ---- pairs: people I text about the same things who share no group chat with me
P = [n for n in people[:40] if by[n]["sent"] >= 120]
grams = lambda s: (lambda t: t + [a + " " + b for a, b in zip(t, t[1:])])(tok(s))
firstnames = {n.split()[0].lower() for n in people[:80]}
texts_to = {n: [r["text"] for r in txt if r["chat_name"] == n and not r["group"] and clean(r["text"])] for n in P}
tf = {n: C(x for s in texts_to[n] for x in grams(s) if not (set(x.split()) & firstnames)) for n in P}
df = C(x for n in P for x in tf[n])
def vec(n):
    k = max(sum(tf[n].values()), 1)
    return {x: (c / k) * math.log(len(P) / df[x]) for x, c in tf[n].items() if c >= 3 and df[x] < len(P) * 0.5}
V = {n: vec(n) for n in P}
cos = lambda a, b: sum(a[x] * b[x] for x in set(a) & set(b)) / math.sqrt(sum(v * v for v in a.values()) * sum(v * v for v in b.values()) + 1e-12)
members = DD(set)
for r in rows:
    if r["group"]: members[r["chat"]].add(r["sender"])
together = lambda a, b: any(a in m and b in m for m in members.values())
out = []
for s, a, b in sorted(((cos(V[a], V[b]), a, b) for a, b in itertools.combinations(P, 2)), reverse=True)[:60]:
    keys = sorted(set(V[a]) & set(V[b]), key=lambda x: -(V[a][x] * V[b][x]))[:8]
    ex = lambda n: [t for k in keys for t in texts_to[n] if 14 < len(t) < 85 and re.search(r"\b" + re.escape(k) + r"\b", t.lower())][:5]
    out.append(dict(a=a, b=b, score=round(s, 3), share_a_group_chat=together(a, b), shared_topics=keys, to_a=ex(a), to_b=ex(b)))
A["pairs"] = [p for p in out if not p["share_a_group_chat"]][:12]
A["same_way"] = out[:6]

# ---- double-text record, first text, themes, new people
runs = []
for ms in th.values():
    if ms[0]["group"] or not ok(ms[0]): continue
    run = []
    for r in ms:
        if r["me"]: run.append(r)
        else:
            if len(run) >= 8: runs.append((len(run), ms[0]["chat_name"], when(run[0]), [x["text"][:110] for x in run[:5] if x["text"]], r["text"][:110]))
            run = []
runs.sort(reverse=True)
A["double_text_record"] = [dict(texts=n, to=who, when=w, first=f, reply=rep) for n, who, w, f, rep in runs[:3]]
THEMES = {"beer": r"\bbeers?\b|\bbrewsk|\bpint\b", "coffee": r"\bcoffee\b|\bmatcha\b|\blatte\b", "gym": r"\bgym\b|\blift(ing)?\b", "food": r"\b(dinner|lunch|brunch|hungry|starving)\b",
          "we should": r"\bwe should\b", "sleep": r"\b(nap|tired|sleepy|exhausted)\b", "ski": r"\bski(ing)?\b", "lowkey": r"\blowkey\b", "bet": r"^bet\b", "question mark only": r"^\?+$"}
A["themes"] = {}
for k, p in THEMES.items():
    hits = [r for r in txt if re.search(p, low(r)) and ok(r)]
    ex = [r for r in hits if 10 < len(r["text"]) < 80 and clean(r["text"])]
    A["themes"][k] = dict(times=len(hits), to=C(r["chat_name"] for r in hits).most_common(4), first=[when(hits[0]), hits[0]["chat_name"], hits[0]["text"][:100]] if hits else None,
                          examples=[[r["chat_name"], r["text"]] for r in ex[:: max(1, len(ex) // 5)][:5]])
try:
    db = sqlite3.connect("file:" + os.path.expanduser("~/Library/Messages/chat.db") + "?mode=ro", uri=True)
    cut = (int(datetime.datetime(YEAR, 1, 1).timestamp()) - 978307200) * 10**9
    old = {c for (c,) in db.execute("select distinct j.chat_id from chat_message_join j join message m on m.rowid=j.message_id where m.date<?", (cut,))}
    old_names = {ms[0]["chat_name"] for c, ms in th.items() if c in old}
    new = []
    for c, ms in th.items():
        n = ms[0]["chat_name"]
        if ms[0]["group"] or n in old_names or not ok(ms[0]): continue
        sent = sum(1 for r in ms if r["me"]); f = next((r for r in ms if r["text"]), None)
        if sent >= 30 and f: new.append(dict(name=n, sent=sent, first_text=[("me" if f["me"] else "them"), f["text"][:120], dt(f).strftime("%b %-d")]))
    A["new_this_year"] = sorted(new, key=lambda x: -x["sent"])[:8]
except Exception as e:
    A["new_this_year"] = []; A["new_this_year_error"] = str(e)

json.dump(A, open(f"{WORK}/data/analysis_{YEAR}.json", "w"), ensure_ascii=False, indent=1, default=str)
print("analysis written:", {k: (len(v) if hasattr(v, "__len__") else v) for k, v in A.items()})
