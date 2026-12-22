"""消すと誰も通らなくなる行（lostlines）の壊し方を、残らず選ぶ。使い方: python pick_lost.py <cut> <出力> <除く mutants...>"""
import json, sys, collections
from common import *
cut, out = sys.argv[1:3]
used = [m for p in sys.argv[3:] for m in json.load(open(p, encoding="utf-8"))]
have = {(m["file"], m["s"], m["e"], m["new"]) for m in used if m["file"]}
V = verdicts(cut + "/../merged.json")
A = json.load(open(cut + "/out/cover11_all.json")); B = json.load(open(cut + "/out/cover_out_all.json"))
d, o = set(), set()
for t, l in A["tests"].items():
    (d if V[split(t)]["verdict"] == "DELETE" else o).update(map(tuple, l))
for l in B["tests"].values():
    o.update(map(tuple, l))
lost = {(A["targets"][k], n) for k, n in d - o}
P = []
for p in ("candidates.json", "candidates3.json"):
    for m in json.load(open(f"{cut}/out/{p}", encoding="utf-8")):
        if (m["file"], m["line"]) in lost and (m["file"], m["s"], m["e"], m["new"]) not in have:
            b = open(f"{cut}/base/{m['file']}", "rb").read()
            try:
                compile(b[:m["s"]] + m["new"].encode() + b[m["e"]:], "x", "exec")
            except (SyntaxError, ValueError):
                continue
            m.update(cls="only", nk=0, nd=1); P.append(m)
n = max(int(m["id"][1:]) for m in used)
for i, m in enumerate(P):
    m["id"] = f"M{n + i + 1:04d}"
json.dump(P, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(P), collections.Counter((m["file"], m["line"]) for m in P))
