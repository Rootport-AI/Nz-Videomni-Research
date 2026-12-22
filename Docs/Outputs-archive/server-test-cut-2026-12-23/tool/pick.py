"""候補から、流す壊し方を選ぶ（種を固定）。
使い方: python pick.py <cut フォルダ> <出力> [種] [倍率] [除く mutants.json ...]
消す試験だけが通る行・消す試験が多く通る行を優先し、ファイルと関数に偏らないように順番に取る。"""
import json, os, random, sys, collections
from common import *

cut, out = sys.argv[1:3]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 321
mult = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
used = [m for p in sys.argv[5:] for m in json.load(open(p, encoding="utf-8"))]
rnd = random.Random(seed)
QUOTA = {("only", "func"): 230, ("many", "func"): 220, ("some", "func"): 230, ("few", "func"): 50,
         ("keep", "func"): 25, ("some", "table"): 110}
OPW = collections.defaultdict(lambda: 1.0, DICT_DROP=1.3, ASSIGN_DROP=1.3, CMP=1.4, CONST=1.3, VALUE_SWAP=.7,
                              IF_NEGATE=.7, KWARG_DROP=.9, LIST_DROP=.9)
V = verdicts(cut + "/../merged.json")
cov = json.load(open(os.environ.get("CUT_COV", cut + "/out/cover11.json")))
tb = runner.pick_tests(cov, runner.lines(cut + "/tool/tests11.txt"))
DUR = json.load(open(cut + "/out/base11.json", encoding="utf-8"))["dur"]
MAXCOST = float(os.environ.get("CUT_MAXCOST", "1e9"))      # 1 通りあたりの試験の秒の上限（安いものだけを足すとき）
if os.environ.get("CUT_QUOTA"):                            # 例 only=400,many=150,some=150,few=60,keep=0,table=0
    for x in os.environ["CUT_QUOTA"].split(","):
        a_, b_ = x.split("=")
        QUOTA[("some", "table") if a_ == "table" else (a_, "func")] = int(b_)
C = json.load(open(os.environ.get("CUT_CAND", cut + "/out/candidates.json"), encoding="utf-8"))
src = {}
used_c = {m.get("cid") for m in used}
line_n = collections.Counter((m["file"], m["line"]) for m in used if m["file"])


def ok(m):
    b = src.setdefault(m["file"], open(cut + "/base/" + m["file"], "rb").read())
    try:
        compile(b[:m["s"]] + m["new"].encode("utf-8") + b[m["e"]:], m["file"], "exec")
        return True
    except (SyntaxError, ValueError):
        return False


pools = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(list)))
for m in C:
    s = tb(m)
    if not s or m["cid"] in used_c or sum(DUR[t] for t in s) > MAXCOST:
        continue
    d = sum(V[split(t)]["verdict"] == "DELETE" for t in s); k = len(s) - d
    c = "only" if not k else "keep" if not d else "many" if d >= k else "some" if d >= .25 * k else "few"
    lv = "func" if m["level"] in ("func", "default") else "table"
    if lv == "table":
        c = "some"
    m["cls"], m["nk"], m["nd"] = c, k, d
    # 関数の外の表は 20 行ごとを 1 かたまりとみなす
    key = m["func"] if lv == "func" else f"{m['func']}:{m['line'] // 20}"
    pools[(c, lv)][m["file"]][key].append(m)

picked = []
for q, files in sorted(pools.items()):
    want = round(QUOTA.get(q, 0) * mult)
    for f in files.values():
        for k in f:
            f[k].sort(key=lambda m: rnd.random() ** (1 / OPW[m["op"]]), reverse=True)
    order = {f: rnd.sample(sorted(ks), len(ks)) for f, ks in sorted(files.items())}
    # ファイルごとの割り当ては候補の数の平方根に比例させる
    sz = {f: sum(map(len, ks.values())) for f, ks in files.items()}
    tot = sum(v ** .5 for v in sz.values())
    left = {f: min(sz[f], max(2, round(want * sz[f] ** .5 / tot))) for f in sz}
    got = 0
    while got < want:
        prog = False
        for f in sorted(order):
            if left[f] <= 0 or got >= want:
                continue
            for _ in range(len(order[f])):
                k = order[f].pop(0); order[f].append(k)
                hit = None
                while files[f][k]:
                    m = files[f][k].pop(0)
                    if line_n[(m["file"], m["line"])] < (2 if not used or q[0] != "only" else 9) and ok(m):
                        hit = m; break
                if hit:
                    line_n[(hit["file"], hit["line"])] += 1
                    picked.append(hit); left[f] -= 1; got += 1; prog = True
                    break
        if not prog:
            rest = {f: sum(map(len, files[f].values())) for f in files}
            if not any(rest.values()):
                break
            left = {f: 5 if rest[f] else 0 for f in rest}
picked.sort(key=lambda m: (m["file"], m["line"], m["s"]))
p0 = max([int(m["id"][1:]) for m in used if m["id"][0] == "M"] or [0])
for i, m in enumerate(picked):
    m["id"] = f"M{p0 + i + 1:04d}"
if not used:
    picked = [dict(id=f"N{i:02d}", file=None, desc="何も壊さない版（ぐらつきの確認）", cls="noop") for i in range(10)] + picked
json.dump(picked, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
dur = json.load(open(cut + "/out/base11.json", encoding="utf-8"))["dur"]
print(len(picked), collections.Counter((m["cls"], "table" if m.get("level") in ("module", "class") else "func") for m in picked))
print(collections.Counter(m["file"] for m in picked)); print(collections.Counter(m.get("op") for m in picked))
print("試験の秒の合計", round(sum(dur[t] for m in picked for t in tb(m))))
