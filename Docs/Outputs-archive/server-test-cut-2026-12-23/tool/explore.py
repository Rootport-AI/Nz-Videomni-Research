import json, sys, collections
from common import *
cut = sys.argv[1]
V = verdicts(cut + "/../merged.json")
cov = json.load(open(cut + "/out/cover11.json"))
files = runner.lines(cut + "/tool/tests11.txt")
tb = runner.pick_tests(cov, files)
C = json.load(open(cut + "/out/candidates.json", encoding="utf-8"))
dur = json.load(open(cut + "/out/base11.json", encoding="utf-8"))["dur"]
tab = collections.defaultdict(collections.Counter); cost = collections.Counter()
missing = {split(t) for t in cov["tests"]} - set(V)
print("判定に無い試験", missing)
for m in C:
    s = tb(m)
    d = sum(V[split(t)]["verdict"] == "DELETE" for t in s); k = len(s) - d
    if not s: c = "0 通らない"
    elif d and not k: c = "1 消すだけ"
    elif not d: c = "5 残すだけ"
    elif d >= k: c = "2 消すが多い"
    elif d >= .25 * k: c = "3 消すが 2 割以上"
    else: c = "4 消すが少し"
    lv = "func" if m["level"] in ("func", "default") else "table"
    tab[(m["file"], lv)][c] += 1; cost[c] += sum(dur[t] for t in s)
tot = collections.Counter()
for k, c in sorted(tab.items()):
    print(*k, dict(sorted(c.items()))); tot += c
print(dict(tot)); print({k: round(v / tot[k], 1) for k, v in cost.items()})
