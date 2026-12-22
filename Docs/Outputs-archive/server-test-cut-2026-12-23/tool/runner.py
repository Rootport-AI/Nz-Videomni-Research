"""壊した版ごとに、その行を通る試験だけを流して、落ちた試験を全部記録する。

例（11 本の試験）:
  python runner.py run --base <写し> --work <作業場所> --mutants mutants.json --cover cover.json \
      --tests tests11.txt --out results.jsonl --workers 10
  --tests      試験のファイルの一覧（1 行 1 本）。別の組を渡せば、同じ壊し方で比べられる
  --overlay    差し替える試験のフォルダ（中の tests/ 以下を写しに重ねる）。まとめた後の試験を測るときに使う
  --cover      cover 命令で作った「試験ごとに通った行」。--tests と同じ組で作ったものを渡す
行の記録を作る（分けて並列に流し、1 つにまとめる）:
  python runner.py cover --base <写し> --work <作業場所> --tests tests11.txt --targets targets.txt \
      --out cover.json --result base.json --workers 4
"""
import argparse, json, os, shutil, subprocess, sys, threading, time, queue, collections

HERE = os.path.dirname(os.path.abspath(__file__))


def lines(p):
    return [x.strip() for x in open(p, encoding="utf-8") if x.strip()]


def make_tree(base, dst, overlay):
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(base, dst, ignore=shutil.ignore_patterns("images", "work", ".pytest_cache", "ui-mock"))
    if overlay:
        shutil.copytree(overlay, dst, dirs_exist_ok=True)


def run_pytest(tree, files, select, result, tmp, cover=None, targets=None, timeout=1500, per_test=120, extra=()):
    env = dict(os.environ)
    env.update(CUT_ROOT=tree, CUT_RESULT_OUT=result, PYTHONPATH=HERE, CUDA_VISIBLE_DEVICES="",
               PYTHONUTF8="1", CUT_TEST_TIMEOUT=str(per_test), GRADIO_ANALYTICS_ENABLED="False",
               PYTHONNOUSERSITE="1")
    env.pop("CUT_SELECT", None), env.pop("CUT_COVER_OUT", None), env.pop("CUT_TARGETS", None)
    if select is not None:
        sel = result + ".sel"
        open(sel, "w", encoding="utf-8").write("\n".join(select))
        env["CUT_SELECT"] = sel
    if cover:
        env["CUT_COVER_OUT"] = cover
        env["CUT_TARGETS"] = "\n".join(targets)
    else:
        env["PYTHONDONTWRITEBYTECODE"] = "1"
    if os.path.exists(result):
        os.remove(result)
    cmd = [sys.executable, "-m", "pytest", "-p", "cutplug", "-p", "no:cacheprovider", "-W", "ignore",
           "--tb=line", "-q", "--basetemp", tmp, *extra, *files]
    t = time.time()
    p = subprocess.Popen(cmd, cwd=tree, env=env, stdout=open(result + ".txt", "w", encoding="utf-8"),
                         stderr=subprocess.STDOUT, creationflags=0x00004000)   # 優先度を下げる
    try:
        code = p.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
        code = "timeout"
    r = json.load(open(result, encoding="utf-8")) if os.path.exists(result) else None
    return code, r, time.time() - t


def cmd_cover(a):
    files = lines(a.tests)
    targets = lines(a.targets)
    groups = [files[i::a.workers] for i in range(a.workers)]
    outs = [None] * len(groups)
    tree = os.path.abspath(a.base)
    if a.overlay:
        tree = os.path.abspath(os.path.join(a.work, "covtree")); make_tree(a.base, tree, a.overlay)

    def job(i):
        out = os.path.join(a.work, f"cov{i}_{os.path.basename(a.out)}")
        outs[i] = (out, run_pytest(tree, groups[i], None, out + ".result",
                                   os.path.join(a.work, f"tmpcov{i}_{os.path.basename(a.out)}"), out, targets, 3000, 600))
    th = [threading.Thread(target=job, args=(i,)) for i in range(len(groups)) if groups[i]]
    [t.start() for t in th]; [t.join() for t in th]
    cov = {"targets": targets, "import": set(), "tests": {}}
    res = {"ran": 0, "failed": {}, "skipped": [], "dur": {}, "collect_errors": [], "wrong_modules": []}
    for o in outs:
        if not o:
            continue
        c = json.load(open(o[0], encoding="utf-8"))
        cov["import"] |= {tuple(x) for x in c["import"]}
        cov["tests"].update(c["tests"])
        r = o[1][1]
        res["ran"] += r["ran"]; res["failed"].update(r["failed"]); res["skipped"] += r["skipped"]
        res["dur"].update(r["dur"]); res["collect_errors"] += r["collect_errors"]; res["wrong_modules"] += r["wrong_modules"]
        print(o[1][0], r["ran"], round(o[1][2]))
    cov["import"] = sorted(cov["import"])
    json.dump(cov, open(a.out, "w", encoding="utf-8")); json.dump(res, open(a.result, "w", encoding="utf-8"), ensure_ascii=False)
    print("ran", res["ran"], "failed", len(res["failed"]), "skipped", len(res["skipped"]),
          "collect_errors", len(res["collect_errors"]), "wrong", res["wrong_modules"])


def cmd_run(a):
    muts = json.load(open(a.mutants, encoding="utf-8"))
    if a.only:
        want = set(lines(a.only)); muts = [m for m in muts if m["id"] in want]
    done = set()
    if os.path.exists(a.out):
        done = {json.loads(l)["id"] for l in open(a.out, encoding="utf-8")}
    files = lines(a.tests)
    cov = json.load(open(a.cover, encoding="utf-8"))
    tests_by = pick_tests(cov, files)
    dur = json.load(open(a.dur, encoding="utf-8"))["dur"] if a.dur else {}
    pick = json.load(open(a.pick, encoding="utf-8")) if a.pick else None
    q = queue.PriorityQueue()
    n = 0; tot = 0
    for m in muts:
        if m["id"] in done:
            continue
        sel = tests_by(dict(m, file="")) if a.all_tests else pick[m["id"]] if a.pick else tests_by(m)
        cost = sum(dur.get(t, .05) for t in sel)
        q.put((a.order.index(m['cls']) if m['cls'] in a.order else 0, -cost, n, m, sel)); n += 1; tot += cost
    print("todo", n, "done", len(done), "sum of test seconds", round(tot), flush=True)
    lock = threading.Lock(); t0 = time.time(); cnt = [0]
    trees = [os.path.join(a.work, f"{a.prefix}w{i}") for i in range(a.workers)]

    def job(i):
        tree = os.path.abspath(trees[i])
        if not a.reuse or not os.path.isdir(tree):
            make_tree(a.base, tree, a.overlay)
        for t in cov["targets"]:                     # 前の回が途中で止まって壊れたまま残っていれば戻す
            b, w = os.path.join(a.base, t), os.path.join(tree, t)
            if open(b, "rb").read() != open(w, "rb").read():
                shutil.copy2(b, w); print("戻した", w, flush=True)
        if a.warm:
            run_pytest(tree, files, [], os.path.join(a.work, f"{a.prefix}warm{i}.json"), os.path.join(a.work, f"{a.prefix}tmp{i}"),
                       os.path.join(a.work, f"{a.prefix}warmcov{i}.json"), ["main.py"])      # .pyc を作っておく
        while time.time() - t0 < a.limit and not os.path.exists(os.path.join(a.work, a.prefix + "stop")):
            try:
                _, _, _, m, sel = q.get_nowait()
            except queue.Empty:
                return
            path = os.path.join(tree, m["file"]) if m["file"] else None
            if not sel:
                rec = dict(id=m["id"], n=0, failed=[], code=None, sec=0)
            else:
                orig = None
                if path:
                    orig = open(path, "rb").read(); st = os.stat(path)
                    assert orig[m["s"]:m["e"]].decode("utf-8")[:300] == m["old"], m["id"]
                    open(path, "wb").write(orig[:m["s"]] + m["new"].encode("utf-8") + orig[m["e"]:])
                try:
                    fs = sorted({t.split("::")[0] for t in sel}, key=files.index)
                    if a.first_fail:                # 1 件落ちれば足りるとき。1 件あたりが速いファイルから流す
                        sec_of = {x: [dur.get(t, .05) for t in sel if t.startswith(x + "::")] for x in fs}
                        fs.sort(key=lambda x: sum(sec_of[x]) / len(sec_of[x]))
                    code, r, sec = run_pytest(tree, fs, sel, os.path.join(a.work, f"{a.prefix}r{i}.json"),
                                              os.path.join(a.work, f"{a.prefix}tmp{i}"), timeout=a.timeout,
                                              extra=["-x"] if a.first_fail else [])
                finally:
                    if path:
                        open(path, "wb").write(orig); os.utime(path, ns=(st.st_atime_ns, st.st_mtime_ns))
                rec = dict(id=m["id"], n=len(sel), code=code, sec=round(sec, 1))
                if r is None:
                    rec.update(failed=["<全滅>"], note=open(os.path.join(a.work, f"{a.prefix}r{i}.json.txt"), encoding="utf-8", errors="replace").read()[-600:])
                else:
                    if r["wrong_modules"]:
                        raise SystemExit("写しの外のモジュールが読まれた: " + str(r["wrong_modules"]))
                    rec.update(ran=r["ran"], failed=sorted(r["failed"]), skipped=len(r["skipped"]), aborted=r["aborted"],
                               why={k: v[0][-200:] for k, v in list(r["failed"].items())[:6]})
                    if r["collect_errors"]:
                        rec["failed"] = rec["failed"] + ["<読み込みの失敗> " + e[0] for e in r["collect_errors"]]
                        rec["note"] = r["collect_errors"][0][1][-300:]
            with lock:
                cnt[0] += 1
                open(a.out, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
                if cnt[0] % 25 == 0:
                    print(cnt[0], "/", n, round(time.time() - t0), "s", flush=True)
    th = [threading.Thread(target=job, args=(i,)) for i in range(a.workers)]
    [t.start() for t in th]; [t.join() for t in th]
    print("finished", cnt[0], "/", n, round(time.time() - t0), "s", flush=True)


def pick_tests(cov, files):
    """壊した行を通る試験を返す関数。関数の外の行は、その製品ファイルの関数を 1 行でも通る試験の全部"""
    idx = {t: i for i, t in enumerate(cov["targets"])}
    by = collections.defaultdict(set)
    fset = set(files)
    alltests = [t for t in cov["tests"] if t.split("::")[0] in fset]
    imp = {tuple(x) for x in cov["import"]}
    for t in alltests:
        for k, l in cov["tests"][t]:
            by[(k, l)].add(t)
    touch = collections.defaultdict(set)
    for (k, l), s in by.items():
        touch[k] |= s
    group = {t: ("mcp" if "test_mcp" in t.split("::")[0] else "gradio" if "test_gradio" in t.split("::")[0] else "server")
             for t in alltests}

    def f(m):
        if not m["file"]:
            return sorted(alltests)
        k = idx[m["file"]]
        def rng(r):
            s = set()
            for l in range(r[0], r[1] + 1):
                s |= by.get((k, l), set())
            return s
        if m["level"] == "func":
            return sorted(rng(m["cover"]) or rng(m["stmt_cover"]))
        if m["level"] == "default":
            return sorted(rng(m["func_lines"]))
        # 関数の外（表・定数・既定値・モデルの項目）
        s = set(touch[k])
        if m["file"] == "api/models.py":
            return sorted(alltests)
        if m["file"].startswith("services/"):
            s |= {t for t in alltests if group[t] == "server"}
        if m["file"].startswith("gradio_ui/"):
            s |= {t for t in alltests if group[t] == "gradio"}
        if m["file"].startswith("mcp_server/"):
            s |= {t for t in alltests if group[t] == "mcp"}
        return sorted(s)
    return f


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("cover"); r = sp.add_parser("run")
    for x in ("base", "work", "tests", "targets", "out", "result"):
        c.add_argument("--" + x, required=True)
    c.add_argument("--workers", type=int, default=4); c.add_argument("--overlay")
    for x in ("base", "work", "mutants", "cover", "tests", "out"):
        r.add_argument("--" + x, required=True)
    r.add_argument("--overlay"); r.add_argument("--dur"); r.add_argument("--only")
    r.add_argument("--workers", type=int, default=10); r.add_argument("--limit", type=float, default=1e9)
    r.add_argument("--order", nargs="*", default=["only", "many", "few", "keep", "some"])
    r.add_argument("--timeout", type=float, default=900)
    r.add_argument("--prefix", default="")      # 同時に 2 つ走らせるときの作業場所の頭文字
    r.add_argument("--first-fail", action="store_true")
    r.add_argument("--pick")      # {番号: [試験, ...]} の JSON。通った行の記録の代わりに、この試験だけを流す
    r.add_argument("--all-tests", action="store_true")      # 通った行の記録で絞らず、一覧の試験を全部流す
    r.add_argument("--reuse", action="store_true"); r.add_argument("--warm", action="store_true")
    a = ap.parse_args()
    {"cover": cmd_cover, "run": cmd_run}[a.cmd](a)
