"""3 系統のアダプターの表（断る・守る・無視する欄の表）の行を 1 つずつ全部消す版と、api/models.py の型の注釈をゆるめる版を選ぶ。
使い方: python pick_tables.py <cut> <表の出力> <型の出力> <除く mutants...>"""
import ast, json, re, sys
from common import *
cut, o1, o2 = sys.argv[1:4]
used = [m for p in sys.argv[4:] for m in json.load(open(p, encoding="utf-8"))]
have = {(m["file"], m["s"], m["e"], m["new"]) for m in used if m["file"]}
n = max(int(m["id"][1:]) for m in used if m["id"][0] == "M")
P = []
for m in json.load(open(cut + "/out/candidates.json", encoding="utf-8")):
    if m["file"].startswith("services/engines/") and m["level"] == "module" and m["op"] in ("LIST_DROP", "DICT_DROP") \
            and (m["file"], m["s"], m["e"], m["new"]) not in have:
        b = open(f"{cut}/base/{m['file']}", "rb").read()
        if b[b.rfind(b"\n", 0, m["s"]) + 1:m["s"]].strip():
            continue            # 行の中の 1 要素ではなく、行ごと消すものだけ
        P.append(m)
def comp(m):
    b = open(f"{cut}/base/{m['file']}", "rb").read()
    try:
        compile(b[:m["s"]] + m["new"].encode() + b[m["e"]:], "x", "exec"); return True
    except (SyntaxError, ValueError):
        return False
P = [m for m in P if comp(m)]
for i, m in enumerate(P):
    n += 1; m.update(id=f"M{n:04d}", cls="some", nk=0, nd=0)
Q = []
f = "api/models.py"; b = open(f"{cut}/base/{f}", "rb").read()
st = [0] + [x.end() for x in re.finditer(b"\n", b)]
for c in ast.parse(b).body:
    if isinstance(c, ast.ClassDef) and c.name in ("GenerateRequest", "GenerateChainRequest"):
        for a in c.body:
            if isinstance(a, ast.AnnAssign):
                t = ast.unparse(a.annotation)
                new = "str" if t.startswith("Literal") else "object" if a.target.id == "block_swap_prefetch" else None
                if new:
                    s, e = st[a.annotation.lineno - 1] + a.annotation.col_offset, st[a.annotation.end_lineno - 1] + a.annotation.end_col_offset
                    n += 1
                    Q.append(dict(id=f"M{n:04d}", file=f, op="TYPE", line=a.lineno, end_line=a.end_lineno, s=s, e=e, new=new, old=b[s:e].decode()[:300],
                                  desc=f"{c.name}.{a.target.id} の型をゆるめる", level="class", func=c.name, func_lines=None, cover=[a.lineno] * 2, stmt_cover=[a.lineno] * 2, cls="some", nk=0, nd=0, cid=-1))
for p, x in ((o1, P), (o2, Q)):
    json.dump(x, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=0); print(p[-20:], len(x))
