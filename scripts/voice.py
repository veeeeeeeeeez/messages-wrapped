"""Messages Wrapped: run the lines you wrote in copy.json through the voice gate, which catches phrasing that reads as AI writing.
Usage: python3 -I voice.py <workdir>. Prints each line it flags and why; prints nothing when they all pass. Quoted texts are skipped."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "gate"))
from voice_gate_v5 import voice_gate_v5

QUOTES = {"standout", "quote", "quotes", "text", "names", "words", "wrong"}  # real texts and picks, not lines you wrote
def lines(node, key=""):
    if isinstance(node, str): return [node] if key not in QUOTES and len(node) > 30 else []
    if isinstance(node, dict): return [s for k, v in node.items() if k not in QUOTES for s in lines(v, k)]
    if isinstance(node, list): return [s for v in node for s in lines(v, key)]
    return []
flagged = 0
for line in lines(json.load(open(f"{sys.argv[1]}/copy.json"))):
    _, why = voice_gate_v5(line, line)
    why = [w for w in why if not w.startswith("invented_") and w != "too_short"]
    if why: flagged += 1; print(", ".join(why), "|", line)
print(f"{flagged} to rewrite" if flagged else "every line passes")
