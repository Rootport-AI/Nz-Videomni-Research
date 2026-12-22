"""書き換えの前は落ちて、書き換えた後の 9 本では誰も落ちない壊し方を挙げる。
使い方: python lost9.py <cut> [番号の一覧の出力先]"""
import csv, json, sys, collections
C = sys.argv[1]
R = {r["番号"]: r for r in csv.DictReader(open(C + "/mutants.tsv", encoding="utf-8-sig"), delimiter="\t")}
N = {}
for l in open(C + "/out/results9.jsonl", encoding="utf-8"):
    x = json.loads(l); N[x["id"]] = x
lost = [i for i, r in R.items() if not r["分類"].startswith("う") and i in N and not N[i]["failed"]]
new = [i for i, r in R.items() if r["分類"].startswith("う") and i in N and N[i]["failed"]]
print("流した", len(N), "失われた", len(lost), collections.Counter(R[i]["分類"] for i in lost), "新しく落ちる", len(new))
for i in lost:
    r = R[i]
    if r["分類"] == "あ":
        print(i, r["ファイル"], r["行"], r["関数"], "|", r["壊し方"][:60], "| n", N[i]["n"], "| 前:", r["落ちた残す・まとめるの試験"][:110])
if len(sys.argv) > 2:
    open(sys.argv[2], "w").write("\n".join(lost) + "\n")
