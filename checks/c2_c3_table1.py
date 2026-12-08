"""C2 (central values, worked examples) and C3 (error readings) for Table 1 (PROTOCOL section 3)."""
import itertools
import json
import os
import numpy as np
import sympy as sp
from model import E_models, derived_set, printed_set, params, write_out, w, ROOT

PV = json.load(open(os.path.join(ROOT, "paper_values.json")))
NAMES = ("q0", "j0", "s0")
rng = np.random.default_rng(20261130)
N = 10 ** 6
c1 = json.load(open(os.path.join(os.path.dirname(__file__), "out", "c1_algebra.json")))


def forms(model, which):
    f = printed_set(model) if which == "printed" else derived_set(E_models()[model])
    if model == "LCDM":
        f = tuple(sp.sympify(x).subs(w, -1) for x in f)
    ps = params(model)
    return [(sp.lambdify(ps, fi, "numpy"), [sp.lambdify(ps, sp.diff(fi, p), "numpy") for p in ps]) for fi in f]


def inputs(row):
    if row["model"] == "LCDM":
        return [(row["Om"][0], row["Om"][1], row["Om"][1])]
    xs = [(row["Om"][0], row["Om"][1], row["Om"][1]), (row["w0"][0], row["w0"][1], row["w0"][1])]
    if row["model"] == "CPL":
        xs.append((row["wa"]["v"], row["wa"]["up"], row["wa"]["down"]))
    return xs


def box_range(fn, xs):
    grids = [np.linspace(x[0] - 0.5e-3, x[0] + 0.5e-3, 5) for x in xs]
    vals = [fn(*p) for p in itertools.product(*grids)]
    return float(min(vals)), float(max(vals))


def split_normal(c, up, dn, n):
    u = rng.standard_normal(n)
    return np.where(u >= 0, c + up * u, c + dn * u)


def printed_err(e):
    return (e["sym"], e["sym"]) if "sym" in e else (e["up"], e["down"])


def match(a, p):
    return abs(a - p) <= max(0.0015, 0.10 * p)


out = {"rows": [], "worked_examples": []}
which_list = ["printed"] + (["derived"] if any(v != "reproduced" for v in c1["C1_outcome"].values()) else [])
for row in PV["table1"]:
    xs = inputs(row)
    draws = [split_normal(c, up, dn, N) for c, up, dn in xs]
    for which in which_list:
        F = forms(row["model"], which)
        for name, (fn, grads) in zip(NAMES, F):
            pv = row[name]["v"]
            pup, pdn = printed_err(row[name])
            c = [x[0] for x in xs]
            m1 = float(np.broadcast_to(fn(*c), ()))
            lo, hi = box_range(fn, xs)
            hu = 0.0005 if not (name == "j0" and row["model"] == "LCDM") else 0.0  # Table 1 prints 3 decimals
            central_ok = (pv + hu >= lo - 1e-12) and (pv - hu <= hi + 1e-12)
            g = [float(np.broadcast_to(gr(*c), ())) for gr in grads]
            sym = [0.5 * (up + dn) for _, up, dn in xs]
            a = [abs(gi) * si for gi, si in zip(g, sym)]
            r1 = float(np.sqrt(sum(ai ** 2 for ai in a)))
            r1s_up = float(np.sqrt(sum((gi * (x[1] if gi > 0 else x[2])) ** 2 for gi, x in zip(g, xs))))
            r1s_dn = float(np.sqrt(sum((gi * (x[2] if gi > 0 else x[1])) ** 2 for gi, x in zip(g, xs))))
            r2 = float(sum(a))
            env = (max(0.0, max(a) - (sum(a) - max(a))), r2)
            v = np.broadcast_to(fn(*draws), (N,))
            p16, p50, p84 = (float(t) for t in np.percentile(v, [16, 50, 84]))
            r4 = (p84 - p50, p50 - p16)
            readings = {"R1": (r1, r1), "R1s": (r1s_up, r1s_dn), "R2": (r2, r2), "R4": r4}
            matched = [k for k, (u, d) in readings.items() if match(u, pup) and match(d, pdn)]
            in_env = all(env[0] - max(0.0015, 0.10 * pe) <= pe <= env[1] + max(0.0015, 0.10 * pe) for pe in (pup, pdn))
            exact = (pup == 0 and pdn == 0)
            if exact:
                c3 = "reproduced (exact, no error)" if r2 == 0 else "printed zero error, inputs give nonzero"
            elif matched:
                c3 = "reproduced (" + ",".join(matched) + ")"
            elif in_env:
                c3 = "inside any-correlation envelope only"
            else:
                c3 = "outside envelope"
            out["rows"].append({
                "model": row["model"], "bounds": row["bounds"], "forms": which, "coef": name,
                "printed": [pv, pup, pdn], "M1": m1, "box": [lo, hi], "M2_median": p50,
                "M2_ok": abs(p50 - pv) <= hu + 1e-12 if hu else abs(p50 - pv) < 1e-12,
                "C2": "reproduced" if central_ok else "not reproduced",
                "grad": g, "R1": r1, "R1s": [r1s_up, r1s_dn], "R2": r2, "R4": list(r4), "envelope": list(env),
                "C3": c3})
for ex in PV["worked_examples"]:
    m = ex["model"]
    F = forms(m, "printed")
    c = [ex["Om"]] + ([ex["w0"]] if m != "LCDM" else []) + ([ex["wa"]] if m == "CPL" else [])
    for name, (fn, _) in zip(NAMES, F):
        val = float(np.broadcast_to(fn(*c), ()))
        tol = 0.5 * 10 ** -ex["digits"]
        out["worked_examples"].append({"eq": ex["eq"], "coef": name, "printed": ex[name], "value": val,
                                       "C2": "reproduced" if abs(val - ex[name]) <= tol + 1e-12 else "not reproduced"})
out["summary"] = {
    "C2_table_not_reproduced": [(r["model"], r["bounds"], r["forms"], r["coef"]) for r in out["rows"] if r["C2"] != "reproduced"],
    "C2_examples_not_reproduced": [(e["eq"], e["coef"]) for e in out["worked_examples"] if e["C2"] != "reproduced"],
    "C3_counts": {k: sum(1 for r in out["rows"] if r["C3"].startswith(k)) for k in
                  ("reproduced", "inside any-correlation", "outside envelope", "printed zero")},
}
write_out("c2_c3_table1.json", out, __file__)
print(json.dumps(out["summary"]))
