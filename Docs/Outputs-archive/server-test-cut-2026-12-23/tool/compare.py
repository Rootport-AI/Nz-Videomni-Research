"""同じ壊し方で、前の試験と新しい試験を比べる。
使い方: python compare.py <前の results.jsonl> <新しい results.jsonl> <mutants*.json ...>
  前は落ちて、新しい側では誰も落ちない壊し方を「見逃しになった」として挙げる。逆も挙げる。"""
import json, sys


def load(p):
    return {r["id"]: r for r in map(json.loads, open(p, encoding="utf-8"))}


A, B = load(sys.argv[1]), load(sys.argv[2])
M = {}
for p in sys.argv[3:]:
    for m in json.load(open(p, encoding="utf-8")):
        M[m["id"]] = m
both = [i for i in A if i in B and M[i]["file"]]
lost = [i for i in both if A[i]["failed"] and not B[i]["failed"]]
won = [i for i in both if not A[i]["failed"] and B[i]["failed"]]
print(f"比べた {len(both)} / 前で見つけた {sum(bool(A[i]['failed']) for i in both)} / 新しい側で見つけた {sum(bool(B[i]['failed']) for i in both)}")
print("見逃しになった", len(lost), "/ 新しく見つかる", len(won), "/ 新しい側でまだ流していない", len([i for i in A if i not in B]))
for i in lost:
    m = M[i]
    print(i, m["file"], m["line"], m["func"], "|", m["desc"], "|", " ".join(m["old"][:70].split()), "->", " ".join(m["new"][:50].split()))
    print("    前に落ちた:", "; ".join(t.split("::")[-1] for t in A[i]["failed"][:4]), len(A[i]["failed"]))
