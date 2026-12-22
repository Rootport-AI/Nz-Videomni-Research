"""壊し方の候補を機械で全部挙げる（製品コードは書き換えない）。

使い方: python mutate.py <写しのフォルダ> <対象の一覧> <出力 candidates.json>
1 件 = ファイル・バイト位置・差し替える文字列。壊した版は「元のバイト列の [s:e] を new に替えたもの」。
"""
import ast, json, os, re, sys

ROOT, TARGETS, OUT = sys.argv[1:4]
IDENT = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_./>\-]*$")
WIRING = {"click", "change", "then", "load", "select", "tick", "input", "release", "upload",
          "submit", "success", "clear", "blur", "on"}
UI_KW = {"value", "visible", "interactive", "minimum", "maximum", "step", "choices", "inputs",
         "outputs", "fn", "active", "multiselect", "allow_custom_value", "type", "file_types",
         "trigger_mode", "show_progress", "queue", "concurrency_limit", "cancels", "open"}
LOGGERS = {"logger", "log", "_logger", "LOGGER"}
CMP = {ast.Lt: ("<", "<="), ast.LtE: ("<=", "<"), ast.Gt: (">", ">="), ast.GtE: (">=", ">"),
       ast.Eq: ("==", "!="), ast.NotEq: ("!=", "=="), ast.Is: ("is", "is not"),
       ast.IsNot: ("is not", "is"), ast.In: ("in", "not in"), ast.NotIn: ("not in", "in")}


class Gen:
    def __init__(self, rel):
        self.rel = rel
        self.src = open(os.path.join(ROOT, rel), "rb").read()
        self.nl = b"\r\n" if b"\r\n" in self.src else b"\n"
        self.starts = [0]
        for m in re.finditer(b"\n", self.src):
            self.starts.append(m.end())
        self.tree = ast.parse(self.src)
        self.out, self.seen = [], set()
        self.ui = rel == "gradio_ui/ui.py"
        for p in ast.walk(self.tree):
            for c in ast.iter_child_nodes(p):
                c.parent = p

    def pos(self, line, col):
        return self.starts[line - 1] + col

    def span(self, n):
        return self.pos(n.lineno, n.col_offset), self.pos(n.end_lineno, n.end_col_offset)

    def text(self, n):
        s, e = self.span(n)
        return self.src[s:e].decode("utf-8")

    def stmt(self, n):
        while not isinstance(n, ast.stmt):
            n = n.parent
        return n

    def header(self, st):
        """文の先頭の部分（複合文なら本体の手前まで）の行の範囲"""
        end = st.end_lineno
        body = getattr(st, "body", None)
        if isinstance(body, list) and body and isinstance(body[0], ast.AST):
            end = max(st.lineno, body[0].lineno - 1)
        return [st.lineno, end]

    def add(self, op, node, s, e, new, desc, cover=None):
        old = self.src[s:e]
        newb = new.encode("utf-8")
        if old == newb or (s, e, newb) in self.seen:
            return
        self.seen.add((s, e, newb))
        # どの深さにあるか
        fn, n, default = [], node, False
        prev = None
        cls = False
        while n is not None:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if isinstance(prev, ast.arguments):
                    default = True      # 既定値の式。評価は外側の関数で行われる
                    fn.append(n)
                elif prev in n.decorator_list or prev is n.returns:
                    pass
                else:
                    fn.append(n)
            elif isinstance(n, ast.Lambda):
                fn.append(n) if not isinstance(prev, ast.arguments) else None
            elif isinstance(n, ast.ClassDef):
                cls = True
                fn.append(n)
            prev, n = n, getattr(n, "parent", None)
        inner = next((f for f in fn if not isinstance(f, ast.ClassDef)), None)
        if default:
            level = "default"
        elif inner is not None:
            level = "func"
        else:
            level = "class" if cls else "module"
        qual = ".".join(getattr(f, "name", "<lambda>") for f in reversed(fn)) or "<module>"
        st = self.stmt(node)
        self.out.append(dict(
            file=self.rel, op=op, line=node.lineno, end_line=node.end_lineno, s=s, e=e, new=new,
            old=old.decode("utf-8")[:300], desc=desc, level=level, func=qual,
            func_lines=[inner.lineno, inner.end_lineno] if inner is not None else None,
            cover=cover or [node.lineno, node.end_lineno], stmt_cover=self.header(st)))

    # -- 小さな判定 ------------------------------------------------------- #
    def skip_zone(self, n):
        """記録（logger）・例外の文・注釈・書式文字列の中は壊さない"""
        while n is not None and not isinstance(n, ast.stmt):
            if isinstance(n, (ast.JoinedStr,)):
                return True
            if isinstance(n, ast.Call):
                f = n.func
                if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name) and f.value.id in LOGGERS:
                    return True
                if isinstance(f, ast.Name) and f.id in ("L", "Annotated", "TypeVar"):
                    return True
            p = n.parent
            if isinstance(p, ast.arg) or isinstance(p, ast.AnnAssign) and p.annotation is n:
                return True
            if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                    p.returns is n or n in p.decorator_list):
                return True
            n = p
        if isinstance(n, ast.Raise):
            return True
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.Global, ast.Nonlocal)):
            return True
        return False

    def ui_ok(self, n):
        """ui.py は「結線と dispatch」に絞る: build_ui の中では内側の関数・結線の呼び出し・値を持つ引数だけ"""
        if not self.ui:
            return True
        p, fns = n, []
        kw = None
        wiring = False
        while p is not None:
            if isinstance(p, (ast.FunctionDef, ast.Lambda)):
                fns.append(getattr(p, "name", "<lambda>"))
            if isinstance(p, ast.keyword) and kw is None:
                kw = p.arg
            if isinstance(p, ast.Call) and isinstance(p.func, ast.Attribute) and p.func.attr in WIRING and not fns:
                wiring = True
            p = getattr(p, "parent", None)
        if fns != ["build_ui"]:
            return True
        if wiring:
            return True
        if kw is not None:
            return kw in UI_KW
        st = self.stmt(n)
        return isinstance(st, (ast.Assign, ast.If, ast.For)) and not (
            isinstance(st, ast.Assign) and isinstance(st.value, ast.Call) and isinstance(n, ast.Constant))

    # -- 本体 -------------------------------------------------------------- #
    def run(self):
        for n in ast.walk(self.tree):
            if isinstance(n, ast.stmt):
                self.on_stmt(n)
            elif isinstance(n, ast.expr) and hasattr(n, "parent"):
                if self.skip_zone(n) or not self.ui_ok(n):
                    continue
                self.on_expr(n)
            elif isinstance(n, ast.comprehension):
                for c in n.ifs:
                    if self.ui_ok(c):
                        s, e = self.span(c)
                        self.add("IF_NEGATE", c, s, e, f"(not ({self.text(c)}))", "内包表記の条件を逆にする")
        return self.out      # 組み立てられるかは pick.py が選んだ後に確かめる

    def on_stmt(self, n):
        if isinstance(n, ast.If) or isinstance(n, ast.IfExp):
            self.cond(n.test)
        infunc = self.in_func(n)
        if isinstance(n, (ast.Return, ast.Raise)) and infunc and self.ui_ok(n):
            s, e = self.span(n)
            k = "RETURN_DROP" if isinstance(n, ast.Return) else "RAISE_DROP"
            self.add(k, n, s, e, "pass", "return の行を消す" if k[2] == "T" else "raise の行を消す")
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and infunc and not self.skip_zone(n.value):
            f = n.value.func
            wiring = isinstance(f, ast.Attribute) and f.attr in WIRING
            if self.ui and self.func_name(n) == "build_ui" and not wiring:
                return
            s, e = self.span(n)
            self.add("CALL_DROP", n, s, e, "pass", f"呼び出し {ast.unparse(f)}(...) の行を消す")
        if isinstance(n, (ast.Assign, ast.AugAssign)) and infunc:
            t = n.targets[0] if isinstance(n, ast.Assign) else n.target
            if isinstance(t, (ast.Subscript, ast.Attribute)) or isinstance(n, ast.AugAssign):
                s, e = self.span(n)
                self.add("ASSIGN_DROP", n, s, e, "pass", f"代入 {ast.unparse(t)} = ... の行を消す")
            if isinstance(t, ast.Subscript) and isinstance(t.slice, ast.Constant) and isinstance(t.slice.value, str):
                s, e = self.span(t.slice)
                self.add("KEY_RENAME", t.slice, s, e, repr(t.slice.value + "_x"), f"代入の鍵 {t.slice.value} の名前を変える",
                         cover=[n.lineno, n.end_lineno])

    def in_func(self, n):
        return self.func_name(n) is not None

    def func_name(self, n):
        n = n.parent
        while n is not None:
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                return n.name
            n = getattr(n, "parent", None)
        return None

    def cond(self, t):
        if not self.ui_ok(t) or not self.in_func(t):
            return
        s, e = self.span(t)
        x = self.text(t)
        self.add("IF_NEGATE", t, s, e, f"(not ({x}))", "if の条件を逆にする")
        self.add("IF_TRUE", t, s, e, f"(({x}) or True)", "if の条件を常に真にする")

    def swap(self, a, b, op, desc):
        if ast.dump(a) == ast.dump(b) or isinstance(a, ast.Starred) or isinstance(b, ast.Starred):
            return
        s1, e1 = self.span(a)
        s2, e2 = self.span(b)
        if not e1 <= s2:
            return
        mid = self.src[e1:s2].decode("utf-8")
        self.add(op, a, s1, e2, self.text(b) + mid + self.text(a), desc,
                 cover=[a.lineno, b.end_lineno])

    def on_expr(self, n):
        p = n.parent
        if isinstance(n, ast.IfExp):
            self.cond(n.test) if self.in_func(n) else None
        if isinstance(n, ast.Dict):
            items = [(k, v) for k, v in zip(n.keys, n.values)]
            for i, (k, v) in enumerate(items):
                if k is None:
                    continue
                ks, _ = self.span(k)
                _, ve = self.span(v)
                name = ast.unparse(k)
                # 値を囲む括弧があるときは括弧の外まで含める必要がある。コンパイルできない版は後で捨てる
                self.add("DICT_DROP", k, ks, ve, "**{}", f"辞書の項目 {name} を消す", cover=[k.lineno, v.end_lineno])
                if isinstance(k, ast.Constant) and isinstance(k.value, str):
                    s, e = self.span(k)
                    self.add("KEY_RENAME", k, s, e, repr(k.value + "_x"), f"辞書の鍵 {name} の名前を変える",
                             cover=[k.lineno, v.end_lineno])
                if i + 1 < len(items) and items[i + 1][0] is not None:
                    self.swap(v, items[i + 1][1], "VALUE_SWAP",
                              f"辞書の {name} と {ast.unparse(items[i + 1][0])} の値を取り違える")
        if isinstance(n, ast.Call):
            kws = [k for k in n.keywords if k.arg]
            if self.ui and self.func_name(n) == "build_ui":
                kws = [k for k in kws if k.arg in UI_KW]
            for i, k in enumerate(kws):
                s, e = self.pos(k.lineno, k.col_offset), self.pos(k.end_lineno, k.end_col_offset)
                self.add("KWARG_DROP", k.value, s, e, "**{}", f"{ast.unparse(n.func)[:60]} の引数 {k.arg}= を落とす",
                         cover=[k.lineno, k.end_lineno])
                if i + 1 < len(kws):
                    self.swap(k.value, kws[i + 1].value, "VALUE_SWAP",
                              f"{ast.unparse(n.func)[:60]} の引数 {k.arg}= と {kws[i + 1].arg}= の値を取り違える")
            for a, b in zip(n.args, n.args[1:]):
                if not isinstance(a, ast.Constant) and not isinstance(b, ast.Constant):
                    self.swap(a, b, "VALUE_SWAP", f"{ast.unparse(n.func)[:60]} の隣り合う引数を取り違える")
            f = n.func
            if isinstance(f, ast.Attribute) and f.attr in ("get", "pop", "setdefault") and n.args and \
                    isinstance(n.args[0], ast.Constant) and isinstance(n.args[0].value, str):
                s, e = self.span(n.args[0])
                self.add("KEY_RENAME", n.args[0], s, e, repr(n.args[0].value + "_x"),
                         f"読む鍵 {n.args[0].value} の名前を変える")
        if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load) and isinstance(n.slice, ast.Constant) \
                and isinstance(n.slice.value, str):
            s, e = self.span(n.slice)
            self.add("KEY_RENAME", n.slice, s, e, repr(n.slice.value + "_x"), f"読む鍵 {n.slice.value} の名前を変える")
        if isinstance(n, (ast.List, ast.Tuple, ast.Set)) and isinstance(getattr(n, "ctx", ast.Load()), ast.Load):
            if isinstance(p, ast.Subscript):
                return
            big = len(n.elts)
            for i, x in enumerate(n.elts):
                if isinstance(x, ast.Starred):
                    continue
                s, e = self.span(x)
                if big >= 2 or isinstance(n, ast.List):
                    self.add("LIST_DROP", x, s, e, "*()", f"並びの {i + 1} 番目 {ast.unparse(x)[:50]} を消す")
                if i + 1 < big:
                    self.swap(x, n.elts[i + 1], "VALUE_SWAP", f"並びの {i + 1} 番目と {i + 2} 番目を取り違える")
        if isinstance(n, ast.Compare) and len(n.ops) == 1:
            a, b = CMP[type(n.ops[0])]
            whole = isinstance(p, (ast.If, ast.IfExp)) and p.test is n
            if not (whole and a not in ("<", "<=", ">", ">=")):
                _, s = self.span(n.left)
                e, _ = self.span(n.comparators[0])
                mid = self.src[s:e].decode("utf-8")
                pat = r"\s+".join(map(re.escape, a.split())) if a[0].isalpha() else re.escape(a)
                if "#" not in mid and len(re.findall(pat, mid)) == 1:
                    self.add("CMP", n, s, e, re.sub(pat, b, mid), f"比べる記号 {a} を {b} に変える")
        if isinstance(n, ast.Compare) and len(n.ops) == 2:       # 範囲の検査 a <= x <= b
            for i, o in enumerate(n.ops):
                a, b = CMP[type(o)]
                left = n.left if i == 0 else n.comparators[0]
                _, s = self.span(left)
                e, _ = self.span(n.comparators[i])
                mid = self.src[s:e].decode("utf-8")
                if "#" not in mid and mid.count(a) == 1:
                    self.add("CMP", n, s, e, mid.replace(a, b), f"範囲の {i + 1} つ目の記号 {a} を {b} に変える")
        if isinstance(n, ast.BoolOp):
            a, b = ("and", "or") if isinstance(n.op, ast.And) else ("or", "and")
            for x, y in zip(n.values, n.values[1:]):
                _, s = self.span(x)
                e, _ = self.span(y)
                mid = self.src[s:e].decode("utf-8")
                if "#" not in mid and len(re.findall(rf"\b{a}\b", mid)) == 1:
                    self.add("BOOLOP", x, s, e, re.sub(rf"\b{a}\b", b, mid), f"{a} を {b} に変える",
                             cover=[x.lineno, y.end_lineno])
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.Not):
            s, e = self.span(n)
            self.add("IF_NEGATE", n, s, e, f"bool({self.text(n.operand)})", "not を消す")
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv)):
            a = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "//"}[type(n.op)]
            b = {"+": "-", "-": "+", "*": "/", "/": "*", "//": "*"}[a]
            _, s = self.span(n.left)
            e, _ = self.span(n.right)
            mid = self.src[s:e].decode("utf-8")
            if "#" not in mid and mid.count(a) == 1 and not isinstance(n.left, (ast.Constant, ast.JoinedStr)) or \
                    ("#" not in mid and mid.count(a) == 1 and isinstance(getattr(n.left, "value", None), (int, float))):
                self.add("ARITH", n, s, e, mid.replace(a, b), f"計算の記号 {a} を {b} に変える")
        if isinstance(n, ast.Constant):
            self.const(n)

    def const(self, n):
        v = n.value
        p = n.parent
        if isinstance(p, ast.Expr) or v is None or v is Ellipsis:
            return
        s, e = self.span(n)
        in_field = isinstance(p, ast.keyword) and isinstance(p.parent, ast.Call) and \
            isinstance(p.parent.func, ast.Name) and p.parent.func.id == "Field"
        what = f"{p.arg}=" if isinstance(p, ast.keyword) else ""
        if v is True or v is False:
            self.add("CONST", n, s, e, repr(not v), f"定数 {what}{v} を逆にする")
        elif isinstance(v, int):
            self.add("CONST", n, s, e, repr(v + 1), f"定数 {what}{v} を {v + 1} に変える")
            if in_field and p.arg in ("ge", "gt", "min_length") and v > 0:
                self.add("CONST", n, s, e, repr(v - 1), f"定数 {what}{v} を {v - 1} に変える")
        elif isinstance(v, float):
            w = round(v * 1.5 + 0.01, 4)
            self.add("CONST", n, s, e, repr(w), f"定数 {what}{v} を {w} に変える")
        elif isinstance(v, str) and IDENT.match(v):
            if isinstance(p, ast.Dict) and n in p.keys:
                return
            if isinstance(p, ast.Subscript):
                return
            if isinstance(p, ast.Call) and isinstance(p.func, ast.Attribute) and \
                    p.func.attr in ("get", "pop", "setdefault") and p.args and p.args[0] is n:
                return
            if isinstance(p, (ast.List, ast.Tuple, ast.Set)) and not self.in_func(n):
                return
            self.add("CONST", n, s, e, repr(v + "_x"), f"文字の定数 {what}{v!r} を変える")


def main():
    allm = []
    for rel in open(TARGETS, encoding="utf-8").read().split():
        ms = Gen(rel).run()
        allm += ms
    for i, m in enumerate(allm):
        m["cid"] = i
    json.dump(allm, open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
    import collections
    c = collections.Counter((m["file"], m["level"]) for m in allm)
    for k, v in sorted(c.items()):
        print(*k, v)
    print(len(allm), collections.Counter(m["op"] for m in allm))


main()
