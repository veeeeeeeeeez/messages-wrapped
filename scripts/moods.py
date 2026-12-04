"""Messages Wrapped: the mood of a sample of sent texts, with Blob's decision model -> data/moods_<year>.json.
Usage: python3 -I moods.py <workdir> <year>. Sends about 2,400 of the person's own sent texts to the decision model."""
import collections, json, random, re, subprocess, sys
WORK, YEAR = sys.argv[1], sys.argv[2]
FAMILY = re.compile(r"\b(mom|mum|mama|mother|dad|papa|father|grandma|grandpa|aunt|uncle|sister|brother|parents)\b", re.I)
rows = [json.loads(l) for l in open(f"{WORK}/data/messages_{YEAR}.jsonl")]
txt = [r for r in rows if r["me"] and not r["tap"] and r["text"] and 3 < len(r["text"]) < 400 and not r["text"].startswith("http") and not FAMILY.search(r["chat_name"])]
random.seed(7)
MOODS = {
 "sweet": "Loving, affectionate, caring, missing someone, or a sincere compliment.",
 "hyped": "Excited, celebrating, pumped up, or enthusiastic praise.",
 "joking": "A joke, a bit, or being silly.",
 "gossip": "Talking about another person who is not in the conversation.",
 "scheming": "Pitching an idea, a plan to build or start something, or a big ambition.",
 "deep": "A big take or a reflection about life, people, the world, or the future.",
 "bragging": "Showing off or being proud of something the sender did or has.",
 "roasting": "Friendly teasing or trash talk aimed at the person being texted.",
 "upset": "Angry, arguing, complaining, sad, or apologizing.",
 "plain": "Neutral: logistics, a simple answer, a question, a plain update, or anything with no strong mood.",
}
sample = random.sample(txt, min(2400, len(txt)))
ans = {}
for i in range(0, len(sample), 400):
    items = {str(i + k): r["text"] for k, r in enumerate(sample[i:i + 400])}
    p = subprocess.run(["blob", "platform", "decide", "--json", json.dumps({"items": items, "questions": {"m": {"type": "choice",
        "instructions": "This item is one text message someone sent to a friend or partner. Pick the one mood that fits it best.", "criteria": MOODS}}})], capture_output=True, text=True)
    if p.returncode: print(p.stderr[:300], file=sys.stderr); continue
    ans.update(json.loads(p.stdout)["answers"])
c = collections.Counter(); ex = collections.defaultdict(list)
for i, a in ans.items():
    m = a["m"]["choice"]; c[m] += 1; r = sample[int(i)]
    if a["m"]["confidence"] > 0.7 and 10 < len(r["text"]) < 80: ex[m].append([r["chat_name"], r["text"]])
n = max(sum(c.values()), 1)
# "upset" is counted so the percentages are honest, and never shown: no examples kept for it.
out = {"labelled": n, "pct": {m: round(100 * v / n, 1) for m, v in c.most_common()}, "examples": {m: v[:14] for m, v in ex.items() if m not in ("upset", "plain")}}
json.dump(out, open(f"{WORK}/data/moods_{YEAR}.json", "w"), ensure_ascii=False, indent=1)
print(out["pct"])
