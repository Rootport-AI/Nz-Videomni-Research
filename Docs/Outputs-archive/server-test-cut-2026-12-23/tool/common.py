import json, os, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import runner


def verdicts(merged):
    v = {}
    for r in json.load(open(merged, encoding="utf-8")):
        v[(r[0], r[1])] = dict(area=r[2], verdict=r[3], code=r[4], why=r[5])
    return v


def split(nodeid):
    f, n = nodeid.split("::", 1)
    return f, n.split("[")[0].split("::")[-1]
