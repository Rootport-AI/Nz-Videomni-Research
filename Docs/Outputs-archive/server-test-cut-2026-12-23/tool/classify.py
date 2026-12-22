"""結果を分類する。
使い方: python classify.py <cut> [--ids-i out.txt] [--ids-u out.txt] [--tsv mutants.tsv]
  (あ) 残す・まとめるの試験が落ちた  (い) 消す試験だけが落ちた  (う) 誰も落ちない
  外の試験の結果（results_out.jsonl）があれば、(い) を「外で守られている／本当の見逃し」に分ける。"""
import argparse, collections, glob, json, os
from common import *

ap = argparse.ArgumentParser()
ap.add_argument("cut"); ap.add_argument("--ids-i"); ap.add_argument("--ids-u"); ap.add_argument("--tsv")
ap.add_argument("--verbose", action="store_true")
a = ap.parse_args()
V = verdicts(a.cut + "/../merged.json")
M = {}
for p in sorted(glob.glob(a.cut + "/out/mutants*.json")):
    for m in json.load(open(p, encoding="utf-8")):
        M.setdefault(m["id"], m)


def load(p):
    d = {}
    if os.path.exists(p):
        for l in open(p, encoding="utf-8"):
            r = json.loads(l); d[r["id"]] = r
    return d


R = load(a.cut + "/out/results.jsonl"); RO = load(a.cut + "/out/results_out.jsonl")
base_bad = set(json.load(open(a.cut + "/out/base_out.json", encoding="utf-8"))["failed"]) if os.path.exists(a.cut + "/out/base_out.json") else set()
note = {}
if os.path.exists(a.cut + "/out/judge.json"):
    note = json.load(open(a.cut + "/out/judge.json", encoding="utf-8"))


def whole(r):
    return any(t.startswith("<") for t in r["failed"])


out = []
for i, m in M.items():
    r = R.get(i)
    if r is None:
        continue
    f = [t for t in r["failed"] if not t.startswith("<")]
    kd = collections.Counter(V[split(t)]["verdict"] for t in f)
    k = kd["KEEP"] + kd["MERGE"]; d = kd["DELETE"]
    if whole(r) or k:
        c = "あ"
    elif d:
        c = "い"
    else:
        c = "う"
    o = RO.get(i); of = None
    if o is not None and not (o.get("n") == 0):
        of = ["<読み込みの失敗>"] if whole(o) else [t for t in o["failed"] if t not in base_bad]
    elif o is not None:
        of = []
    if c == "い" and of is not None:
        c = "い-外で守る" if of else "い-見逃し"
    if c == "う" and of is not None:
        c = "う-外で守る" if of else "う-誰も"
    out.append((i, m, r, c, f, kd, of))

if a.ids_i:
    open(a.ids_i, "w").write("\n".join(x[0] for x in out if x[3] == "い" and x[1]["file"]))
if a.ids_u:
    open(a.ids_u, "w").write("\n".join(x[0] for x in out if x[3] == "う" and x[1]["file"]))
noop = [x for x in out if not x[1]["file"]]
print("何も壊さない版", len(noop), "落ちた試験", [x[4] for x in noop if x[4]])
real = [x for x in out if x[1]["file"]]
print("流した", len(real), "/", sum(1 for m in M.values() if m["file"]))
t = collections.defaultdict(collections.Counter)
for x in real:
    for key in (("ファイル", x[1]["file"]), ("行の種類", x[1]["cls"]), ("壊し方", x[1]["op"]), ("合計", "")):
        t[key][x[3]] += 1
for k, c in sorted(t.items()):
    print(*k, dict(sorted(c.items())))
if a.tsv:
    with open(a.tsv, "w", encoding="utf-8", newline="\n") as w:
        w.write("番号\tファイル\t行\t関数\t壊し方の種類\t壊し方\t元の文字列\t替えた文字列\t行の種類\t通る試験の数\t分類\t落ちた残す・まとめる\t落ちた消す\t落ちた残す・まとめるの試験\t落ちた消すの試験\t落ちた外の試験\t判断\n")
        cl = lambda s: " ".join(str(s).split())
        for i, m, r, c, f, kd, of in real:
            ks = [t for t in f if V[split(t)]["verdict"] != "DELETE"]; ds = [t for t in f if V[split(t)]["verdict"] == "DELETE"]
            if whole(r):
                ks = [t for t in r["failed"] if t.startswith("<")] + ks
            w.write("\t".join(map(cl, [i, m["file"], m["line"], m["func"], m["op"], m["desc"], m["old"][:120], m["new"][:120],
                    {"only": "消すだけ", "many": "消すが多い", "some": "消すが 2 割以上", "few": "消すが少し", "keep": "残すだけ"}[m["cls"]] + ("（表）" if m["level"] in ("module", "class") else ""),
                    r["n"], c, len(ks), len(ds), "; ".join(ks), "; ".join(ds), "; ".join(of) if of is not None else "（流していない）", note.get(i, "")])) + "\n")
if a.verbose:
    for i, m, r, c, f, kd, of in real:
        if c.startswith("い"):
            print("\n", i, c, m["file"], m["line"], m["func"], "|", m["desc"], "|", " ".join(m["old"][:80].split()), "->", " ".join(m["new"][:60].split()))
            print("     消す:", [t.split("::")[1] for t in f][:6], len(f))
            if of: print("     外:", of[:4], len(of))
