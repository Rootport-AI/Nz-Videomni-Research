"""書き換えの前と後を 1 つの表にまとめる。
使い方: python after9.py <cut>   → <cut>/mutants_after.tsv と、区域ごとの数の表（標準出力）"""
import collections, csv, glob, json, os, sys
C = sys.argv[1]
R = {r["番号"]: r for r in csv.DictReader(open(C + "/mutants.tsv", encoding="utf-8-sig"), delimiter="\t")}
T = [l.strip() for l in open(C + "/tool/targets.txt") if l.strip()]


def load(*names):
    d = {}
    for n in names:
        p = f"{C}/out/{n}.jsonl"
        if os.path.exists(p):
            for l in open(p, encoding="utf-8"):
                x = json.loads(l)
                if x["id"] not in d or x["failed"]:
                    d[x["id"]] = x
    return d


now = load("results9", "results9_all")
out = load("results9_out", "results9_out2", "results9_out3", "results9_out4")
old = load("results", "results_only5")


def area(i, f):
    if i.startswith("H"): return "手で作ったもの"
    if int(i[1:]) >= 1841: return "対応表の行と型"
    if f not in T: return "12 ファイルの外の製品コード"
    if f.startswith("mcp"): return "C MCP"
    if f in ("gradio_ui/ui.py", "gradio_ui/batch.py"): return "B 画面とバッチ"
    if f.startswith("gradio"): return "A 画面の処理"
    return "D LTX のアダプター" if "engines/ltx" in f else "E API と MiniMax H3"


rows, tab = [], collections.defaultdict(collections.Counter)
for i, r in R.items():
    a = area(i, r["ファイル"])
    was, n, o = bool(old[i]["failed"]), now.get(i), out.get(i)
    harmless = r["分類"] == "い-見逃し" and not r["判断"].startswith("実害あり:")
    if n is None: k = "まだ流していない"
    elif was and n["failed"]: k = "今も落ちる"
    elif was and o and o["failed"]: k = "外の試験が守る"
    elif was and harmless: k = "消したままでよい（前の判断）"
    elif was: k = "残った"
    elif n["failed"]: k = "新しく落ちる"
    else: k = "前も今も落ちない"
    tab[a][k] += 1; tab[a]["前に落ちた" if was else "前に落ちない"] += 1; tab[a]["計"] += 1
    rows.append([i, r["ファイル"], r["行"], r["関数"], r["壊し方"], a, r["分類"], k, (old[i]["failed"] or [""])[0],
                 (n or {}).get("failed", [""])[0] if n and n["failed"] else "", o["failed"][0] if o and o["failed"] else "", r["判断"]])
with open(C + "/mutants_after.tsv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n")
    w.writerow(["番号", "ファイル", "行", "関数", "壊し方", "区域", "前の分類", "今の判定", "前に落ちた試験の 1 件（元の 11 本）",
                "今落ちた試験の 1 件（9 本）", "今落ちた外の試験の 1 件", "前の判断"])
    w.writerows([[str(c).replace("\t", " ").replace("\n", " ") for c in x] for x in rows])
K = ["計", "前に落ちた", "今も落ちる", "外の試験が守る", "消したままでよい（前の判断）", "残った", "前に落ちない", "新しく落ちる", "前も今も落ちない", "まだ流していない"]
print("| 区域 | " + " | ".join(K) + " |")
tot = collections.Counter()
for a in ("A 画面の処理", "B 画面とバッチ", "C MCP", "D LTX のアダプター", "E API と MiniMax H3", "12 ファイルの外の製品コード", "対応表の行と型", "手で作ったもの"):
    print(f"| {a} | " + " | ".join(str(tab[a][k]) for k in K) + " |"); tot += tab[a]
print("| 合計 | " + " | ".join(str(tot[k]) for k in K) + " |")
for x in rows:
    if x[7] == "残った": print("残った", x)
