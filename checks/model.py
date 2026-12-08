"""Shared definitions for arXiv:2404.07070 checks (PROTOCOL section 1). sympy only."""
import hashlib
import json
import os
import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
z, Om, w, w0, wa = sp.symbols("z Omega_m w w0 wa", real=True)
R = sp.Rational


def E_models():
    return {
        "LCDM": sp.sqrt(Om * (1 + z) ** 3 + 1 - Om),
        "wCDM": sp.sqrt(Om * (1 + z) ** 3 + (1 - Om) * (1 + z) ** (3 * (1 + w))),
        "CPL": sp.sqrt(Om * (1 + z) ** 3 + (1 - Om) * (1 + z) ** (3 * (1 + w0 + wa))
                       * sp.exp(-3 * wa * z / (1 + z))),
    }


def derived_set(E):
    """q0, j0, s0 from E(z), H0 = 1: D_1 = H, D_{n+1} = dD_n/dt + D_n H, d/dt = -(1+z) H d/dz."""
    ddt = lambda F: -(1 + z) * E * sp.diff(F, z)
    D = [None, E]
    for n in range(1, 4):
        D.append(ddt(D[n]) + D[n] * E)
    vals = (-D[2] / E ** 2, D[3] / E ** 3, D[4] / E ** 4)
    return tuple(sp.expand(sp.simplify(v.subs(z, 0))) for v in vals)


def printed_set(model):
    """Eqs. (6a-c), (8a-c), (11a-c) exactly as printed."""
    if model == "LCDM":
        return (R(3, 2) * Om - 1, sp.Integer(1), 1 - R(9, 2) * Om)
    if model == "wCDM":
        return (R(1, 2) * (1 - 3 * w * (Om - 1)),
                R(1, 2) * (2 - 9 * w * (Om - 1) * (1 + w)),
                -R(7, 2) + R(9, 4) * (Om - 1) * w * (9 + w * (16 + 9 * w - 3 * Om * (1 + w))))
    if model == "CPL":
        return (R(1, 2) * (1 - 3 * w0 * (Om - 1)),
                R(1, 2) * (2 - 9 * w0 * (Om - 1) * (1 + w0) + 3 * wa - 3 * Om * wa),
                R(1, 4) * (-14 - 9 * (-1 + Om) * w0 * (-9 + w0 * (-16 - 9 * w0 + 3 * Om * (1 + w0)))
                           - 33 * wa + 33 * Om * wa - 9 * (-7 + Om) * (-1 + Om) * w0 * wa))
    raise KeyError(model)


def params(model):
    return {"LCDM": (Om,), "wCDM": (Om, w), "CPL": (Om, w0, wa)}[model]


def file_sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def write_out(name, obj, script):
    obj["_script_sha256"] = file_sha(script)
    obj["_model_sha256"] = file_sha(os.path.join(HERE, "model.py"))
    with open(os.path.join(HERE, "out", name), "w") as f:
        json.dump(obj, f, indent=1, default=str)
