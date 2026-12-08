"""Replay the released calculations against their saved reference results."""
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def compare(actual, expected, location="result"):
    if isinstance(expected, bool) or expected is None or isinstance(expected, str):
        equal = type(actual) is type(expected) and actual == expected
    elif isinstance(expected, (int, float)):
        equal = type(actual) in (float, int) and math.isclose(actual, expected, rel_tol=1e-9, abs_tol=1e-12)
    elif isinstance(expected, list):
        equal = isinstance(actual, list) and len(actual) == len(expected)
        if equal:
            for index, value in enumerate(expected):
                compare(actual[index], value, f"{location}[{index}]")
    elif isinstance(expected, dict):
        equal = isinstance(actual, dict) and actual.keys() == expected.keys()
        if equal:
            for key, value in expected.items():
                compare(actual[key], value, f"{location}.{key}")
    else:
        raise TypeError(type(expected).__name__)
    if not equal:
        raise ValueError(f"{location}: observed {str(actual)[:100]}, expected {str(expected)[:100]}")


def main():
    root = Path(__file__).resolve().parent
    jobs = json.loads((root / "replay.json").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(root / "checks", work / "checks")
        (work / "checks/out").mkdir()
        for name in ("conventions.json", "paper_values.json"):
            if (root / name).is_file():
                shutil.copyfile(root / name, work / name)
        env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")
        for job in jobs:
            subprocess.run([sys.executable, str(work / "checks" / job["script"])], cwd=work, env=env, check=True, timeout=110)
            name = job["output"]
            actual = json.loads((work / "checks/out" / name).read_text())
            expected = json.loads((root / "reference" / name).read_text())
            compare(actual, expected, name)
            print("Matched", name)


if __name__ == "__main__":
    main()
