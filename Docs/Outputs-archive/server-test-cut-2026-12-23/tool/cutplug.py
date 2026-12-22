"""pytest の差し込み。試験ごとに通った製品コードの行を記録し、試験の結果を JSON に書く。

環境変数:
  CUT_ROOT       写しのフォルダ（製品コードの置き場）。ここに無いモジュールが読まれたら止める
  CUT_TARGETS    行を記録する製品ファイル（CUT_ROOT からの相対、改行区切り）。空なら記録しない
  CUT_COVER_OUT  行の記録の出力先（JSON）
  CUT_RESULT_OUT 結果の出力先（JSON）
  CUT_SELECT     流す試験の節番号（nodeid）の一覧ファイル（1 行 1 件）。空なら全部
  CUT_TEST_TIMEOUT  1 件あたりの上限の秒（超えたら全体を止める）
"""
import collections, faulthandler, json, os, sys, threading, time

ROOT = os.path.normcase(os.path.abspath(os.environ["CUT_ROOT"]))
TARGETS = [t for t in os.environ.get("CUT_TARGETS", "").split("\n") if t]
COVER_OUT = os.environ.get("CUT_COVER_OUT")
RESULT_OUT = os.environ.get("CUT_RESULT_OUT")
SELECT = os.environ.get("CUT_SELECT")
TIMEOUT = float(os.environ.get("CUT_TEST_TIMEOUT", "0") or 0)

_cur = set()
_cover = {}          # nodeid -> [[file index, line], ...]
_import_lines = set()
_index = {}
_fail, _ran, _dur = {}, [], {}
_collect_errors = []
_started = {"id": None, "t": 0.0}

if COVER_OUT and TARGETS:
    for i, t in enumerate(TARGETS):
        _index[os.path.normcase(os.path.abspath(os.path.join(ROOT, t)))] = i
    _mon = sys.monitoring
    _TOOL = 3
    _mon.use_tool_id(_TOOL, "cut")
    _codes = {}

    def _on_line(code, line):
        k = _codes.get(code.co_filename)
        if k is None:
            k = _index.get(os.path.normcase(os.path.abspath(code.co_filename)), -1)
            _codes[code.co_filename] = k
        if k < 0:
            return _mon.DISABLE
        _cur.add((k, line))

    _mon.register_callback(_TOOL, _mon.events.LINE, _on_line)
    _mon.set_events(_TOOL, _mon.events.LINE)


def _watch():
    while True:
        time.sleep(1)
        if _started["id"] and time.time() - _started["t"] > TIMEOUT:
            _fail.setdefault(_started["id"], []).append("timeout")
            _write(aborted=_started["id"])
            os._exit(99)


def pytest_configure(config):
    if TIMEOUT:
        threading.Thread(target=_watch, daemon=True).start()


def pytest_collectreport(report):
    if report.failed:
        _collect_errors.append([report.nodeid, str(report.longrepr)[-1500:]])


def pytest_collection_modifyitems(config, items):
    global _cur
    if SELECT:
        want = set(open(SELECT, encoding="utf-8").read().split("\n"))
        keep = [i for i in items if i.nodeid in want]
        config.hook.pytest_deselected(items=[i for i in items if i.nodeid not in want])
        items[:] = keep
    _import_lines.update(_cur)
    _cur.clear()


def pytest_runtest_logstart(nodeid, location):
    _cur.clear()
    _started.update(id=nodeid, t=time.time())


def pytest_runtest_logreport(report):
    _dur[report.nodeid] = _dur.get(report.nodeid, 0.0) + report.duration
    if report.failed:
        _fail.setdefault(report.nodeid, []).append(
            report.when + ": " + str(getattr(report, "longreprtext", ""))[-300:])
    if report.when == "call" and report.skipped:
        _fail.setdefault("__skipped__", []).append(report.nodeid)
    if report.when == "setup" and report.skipped:
        _fail.setdefault("__skipped__", []).append(report.nodeid)


def pytest_runtest_logfinish(nodeid, location):
    _ran.append(nodeid)
    _started["id"] = None
    if COVER_OUT:
        _cover[nodeid] = sorted(_cur)
        _cur.clear()


def _modules():
    out = {}
    for m in ("main", "api.models", "api.generate", "api.generate_chain", "gradio_ui.handlers",
              "gradio_ui.ui", "gradio_ui.batch", "gradio_ui.api_client", "gradio_ui.generation_shared",
              "mcp_server.tools.generate", "services.engines.ltx.adapter",
              "services.engines.ltx25.adapter", "services.engines.h3.adapter"):
        mod = sys.modules.get(m)
        if mod is not None:
            out[m] = mod.__file__
    return out


def _write(aborted=None):
    if RESULT_OUT:
        skipped = _fail.pop("__skipped__", [])
        json.dump({"ran": len(_ran), "failed": _fail, "skipped": skipped, "aborted": aborted,
                   "collect_errors": _collect_errors, "dur": _dur, "modules": _modules(),
                   "wrong_modules": [f for f in _modules().values()
                                     if not os.path.normcase(os.path.abspath(f)).startswith(ROOT + os.sep)]},
                  open(RESULT_OUT, "w", encoding="utf-8"), ensure_ascii=False)
    if COVER_OUT:
        json.dump({"targets": TARGETS, "import": sorted(_import_lines), "tests": _cover},
                  open(COVER_OUT, "w", encoding="utf-8"))


def pytest_sessionfinish(session, exitstatus):
    _write()
