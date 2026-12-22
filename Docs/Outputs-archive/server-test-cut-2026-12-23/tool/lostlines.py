"""消すと誰も通らなくなる行を全部挙げる（壊し方の抜き取りとは別の、行の側からの確認）"""
import json, sys, collections
from common import *
cut = sys.argv[1]; sfx = sys.argv[2] if len(sys.argv) > 2 else ""
V = verdicts(cut + "/../merged.json")
A = json.load(open(cut + "/out/cover11" + sfx + ".json")); B = json.load(open(cut + "/out/cover_out" + sfx + ".json"))
by = collections.defaultdict(lambda: [set(), set(), 0])
for t, l in A["tests"].items():
    d = V[split(t)]["verdict"] == "DELETE"
    for k, n in l:
        by[(k, n)][0 if d else 1].add(split(t)[1])
for t, l in B["tests"].items():
    for k, n in l:
        by[(k, n)][2] += 1
tot = collections.Counter()
rows = collections.defaultdict(list)
for (k, n), (d, kk, o) in by.items():
    if d and not kk:
        tot["消す試験だけが通る（11 本の中で）"] += 1
        if not o:
            tot["うち 11 本の外も通らない"] += 1
            rows[k].append((n, d))
    if d or kk:
        tot["11 本が通る行"] += 1
print(dict(tot))
for k, r in sorted(rows.items()):
    f = A["targets"][k]
    src = open(f"{cut}/base/{f}", encoding="utf-8-sig").read().split("\n")
    print("==", f, len(r))
    for n, d in sorted(r):
        print(f"  {n}: {src[n-1].strip()[:110]}   <- {', '.join(sorted(d)[:2])}{' ほか' + str(len(d)-2) if len(d) > 2 else ''}")
