"""判定が DELETE の試験を取り除いた試験のファイルを作る（写しの中だけ）。
使い方: python strip.py <写し> <merged.json> <出力フォルダ>   → <出力>/tests/*.py（runner.py の --overlay に渡す）"""
import ast, os, sys
from common import *
base, merged, out = sys.argv[1:4]
V = verdicts(merged)
os.makedirs(out + "/tests", exist_ok=True)
tot = 0
for f in sorted({k[0] for k in V}):
    b = open(f"{base}/{f}", encoding="utf-8-sig").read()
    src = b.split("\n")
    drop = {n for (ff, n), v in V.items() if ff == f and v["verdict"] == "DELETE"}
    seen = set()
    for n in ast.walk(ast.parse(b)):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in drop:
            s = min([n.lineno] + [d.lineno for d in n.decorator_list])
            for i in range(s - 1, n.end_lineno):
                src[i] = None
            seen.add(n.name)
    assert seen == drop, (f, drop - seen)
    tot += len(seen)
    open(f"{out}/{f}", "w", encoding="utf-8", newline="\n").write("\n".join(x for x in src if x is not None))
print("取り除いた", tot)
