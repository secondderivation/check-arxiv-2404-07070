"""C1 and controls K1, K2 (PROTOCOL sections 2-3)."""
import sympy as sp
from model import E_models, derived_set, printed_set, params, write_out, z, Om, w, w0, wa, R

E = E_models()
res = {"derived": {}, "printed_minus_derived": {}, "pointwise_zero": {}}
D = {m: derived_set(E[m]) for m in E}
names = ("q0", "j0", "s0")
pts = [(R(3, 10), R(-9, 10), R(1, 2)), (R(1, 5), R(-1, 2), R(-3, 2)), (R(1, 3), R(-6, 5), R(1, 7)),
       (R(7, 20), R(-1, 1), R(0)), (R(1, 2), R(-2, 3), R(-1, 1))]
for m in E:
    P = printed_set(m)
    res["derived"][m] = dict(zip(names, map(str, D[m])))
    diffs = [sp.simplify(sp.expand(P[i] - D[m][i])) for i in range(3)]
    res["printed_minus_derived"][m] = dict(zip(names, map(str, diffs)))
    ok = []
    for p in pts:
        sub = dict(zip((Om, w0, wa), p)) if m == "CPL" else dict(zip((Om, w), p[:2]))
        ok.append(all(sp.nsimplify(d.subs(sub)) == 0 for d in diffs))
    res["pointwise_zero"][m] = ok
# K1 limits on the derived sets
k1a = [sp.simplify(D["wCDM"][i].subs(w, -1) - D["LCDM"][i]) for i in range(3)]
k1b = [sp.simplify(D["CPL"][i].subs({w0: w, wa: 0}) - D["wCDM"][i]) for i in range(3)]
# K2 q0 = -1 + E'(0)
k2 = {m: str(sp.simplify(D[m][0] - (-1 + sp.diff(E[m], z).subs(z, 0)))) for m in E}
res["K1"] = {"wCDM_w=-1_minus_LCDM": list(map(str, k1a)), "CPL_wa=0_minus_wCDM": list(map(str, k1b)),
             "passed": all(x == 0 for x in k1a + k1b)}
res["K2"] = {"q0_minus_(-1+E'(0))": k2, "passed": all(v == "0" for v in k2.values())}
res["C1_outcome"] = {m: ("reproduced" if all(v == "0" for v in res["printed_minus_derived"][m].values())
                         and all(res["pointwise_zero"][m]) else "differs")
                     for m in E}
write_out("c1_algebra.json", res, __file__)
print(res["C1_outcome"], res["K1"]["passed"], res["K2"]["passed"])
