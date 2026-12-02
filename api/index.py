# -*- coding: utf-8 -*-
"""API demo rozmytego sterownika wentylatorów (Vercel Python Function / Flask)."""
import re
import sys
import threading
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fuzzy_loader import load_module  # noqa: E402

M = load_module()
FS = M.FS
LOCK = threading.Lock()
OUTPUTS = ["PWMcpu", "PWMobu"]

INPUTS = {
    "Tcpu": {"label": "Temperatura CPU", "unit": "°C", "terms": M.TcpuTerms, "tris": M.TcpuTris, "range": [25, 100]},
    "Lcpu": {"label": "Obciążenie CPU", "unit": "%", "terms": tuple(f.get_term() for f in M.LcpuFuns), "tris": M.LcpuTris, "range": [0, 100]},
    "Tobu": {"label": "Temperatura obudowy", "unit": "°C", "terms": tuple(f.get_term() for f in M.TobuFuns), "tris": M.TobuTris, "range": [20, 65]},
}
CRISP = {"zero": 0, "small": 25, "medium": 50, "high": 75, "max": 100}

_RULE_RE = re.compile(r"\((\w+) IS (\w+)\)")


def _parse_rule(text):
    pairs = _RULE_RE.findall(text)
    return {"if": {k: v for k, v in pairs[:-1]}, "then": {"var": pairs[-1][0], "term": pairs[-1][1]}}


RULES = [_parse_rule(r) for r in M.rules]


def _membership(name, x):
    out = {}
    for term, (a, b, c) in zip(INPUTS[name]["terms"], INPUTS[name]["tris"]):
        if x == b:
            mu = 1.0
        elif a < x < b:
            mu = (x - a) / (b - a)
        elif b < x < c:
            mu = (c - x) / (c - b)
        else:
            mu = 0.0
        out[term] = round(mu, 4)
    return out


def _clamp(name, value):
    lo, hi = INPUTS[name]["range"]
    return max(lo, min(hi, float(value)))


def infer(values):
    with LOCK:
        for k, v in values.items():
            FS.set_variable(k, v)
        result = FS.Sugeno_inference(OUTPUTS, ignore_warnings=True)
        strengths = FS.get_firing_strengths()
    return {k: float(result.get(k, 0.0)) for k in OUTPUTS}, strengths


app = Flask(__name__)
app.json.sort_keys = False  # zachowaj kolejność wejść: Tcpu, Lcpu, Tobu
PUBLIC = Path(__file__).resolve().parent.parent / "public"


@app.get("/api/model")
def model():
    return jsonify({
        "inputs": {k: {kk: (list(map(list, vv)) if kk == "tris" else list(vv) if isinstance(vv, tuple) else vv)
                       for kk, vv in v.items()} for k, v in INPUTS.items()},
        "outputs": OUTPUTS,
        "crisp": CRISP,
        "rules": RULES,
    })


@app.get("/api/infer")
def api_infer():
    values = {k: _clamp(k, request.args.get(k, sum(INPUTS[k]["range"]) / 2)) for k in INPUTS}
    out, strengths = infer(values)
    fired = [
        {"index": i, "strength": round(s, 4), **RULES[i]}
        for i, s in enumerate(strengths) if s > 0
    ]
    fired.sort(key=lambda r: -r["strength"])
    return jsonify({
        "inputs": values,
        "outputs": out,
        "membership": {k: _membership(k, v) for k, v in values.items()},
        "fired": fired,
    })


@app.get("/api/sweep")
def api_sweep():
    """Przebieg wyjść w funkcji jednej zmiennej przy pozostałych ustalonych."""
    var = request.args.get("var", "Tcpu")
    if var not in INPUTS:
        return jsonify({"error": "unknown variable"}), 400
    base = {k: _clamp(k, request.args.get(k, sum(INPUTS[k]["range"]) / 2)) for k in INPUTS}
    lo, hi = INPUTS[var]["range"]
    steps = 60
    xs, series = [], {k: [] for k in OUTPUTS}
    for i in range(steps + 1):
        x = lo + (hi - lo) * i / steps
        out, _ = infer({**base, var: x})
        xs.append(round(x, 3))
        for k in OUTPUTS:
            series[k].append(round(out[k], 3))
    return jsonify({"var": var, "x": xs, "series": series})


# Lokalnie (python api/index.py) serwujemy też frontend; na Vercelu robi to CDN z /public.
@app.get("/")
def index():
    return send_from_directory(PUBLIC, "index.html")


if __name__ == "__main__":
    app.run(debug=True, port=5000)
