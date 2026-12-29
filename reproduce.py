"""Run the paper's tests, compare regenerated tables and rebuild its PDF.

Usage: python reproduce.py [test|check|paper|all]
All generated files stay in build/. Distributed source and data stay untouched.
"""

from pathlib import Path
import sys
import argparse
import csv
import math
import subprocess
from itertools import zip_longest
import shutil

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
NAME = "nested-rational-approximation"
CHECKS = ["poles_check.py", "greedy_check.py"]
FLOATS = set([])


def run(args, wd):
    subprocess.run(args, cwd=wd, check=True)


def python(args, wd):
    run([sys.executable, "-B", *args], wd)


def test():
    python(["-m", "unittest", "discover", "-s", "tests", "-v"], ROOT)


def same(field, expected, actual):
    if expected == actual:
        return True
    if field not in FLOATS or not expected or not actual:
        return False
    zero = 0 if field.startswith("sigma_min_") or field == "singular_value" else 5e-9
    return math.isclose(float(expected), float(actual), rel_tol=5e-9, abs_tol=zero)


def check_tables():
    out = BUILD / "data"
    out.mkdir(exist_ok=True, parents=True)
    with (out / "replay.log").open("w", encoding="utf-8") as log:
        for filename in CHECKS:
            print("Running", filename, flush=True)
            subprocess.run(
                [sys.executable, "-B", ROOT / "experiments" / filename],
                cwd=out,
                stdout=log,
                check=True,
            )
    for ref in sorted((ROOT / "data").glob("*.csv")):
        with ref.open(newline="") as f, (out / ref.name).open(newline="") as g:
            r, t = csv.reader(f), csv.reader(g)
            fields = next(r)
            if fields != next(t):
                raise ValueError(f"Header mismatch in {ref.name}")
            count = 0
            for count, (u, v) in enumerate(zip_longest(r, t), 1):
                if (
                    u is None
                    or v is None
                    or len(u) != len(fields)
                    or len(v) != len(fields)
                ):
                    raise ValueError(f"Shape mismatch in {ref.name} at row {count}")
                for key, a, b in zip(fields, u, v):
                    if not same(key, a, b):
                        raise ValueError(
                            f"{ref.name} row {count}, {key}: expected {a}, observed {b}"
                        )
            print(f"Verified {ref.name} ({count} rows)")
    python([ROOT / "experiments/figures.py"], out)
    for img in (ROOT / "paper").glob("*.pdf"):
        if not (out / img.name).is_file():
            raise FileNotFoundError(img.name)


def compile_paper(replot=False):
    src = ROOT / "paper"
    folder = BUILD / "paper"
    folder.mkdir(exist_ok=True, parents=True)
    for f in src.iterdir():
        if f.suffix == ".tex" or f.suffix == ".pdf":
            source = BUILD / "data" / f.name if replot and f.suffix == ".pdf" else f
            shutil.copyfile(source, folder / f.name)
    for i in range(2):
        with (folder / f"pass{i+1}.log").open("wb") as log:
            result = subprocess.run(
                [
                    "pdflatex",
                    "-halt-on-error",
                    "-file-line-error",
                    "-interaction=nonstopmode",
                    "main.tex",
                ],
                stdout=log,
                cwd=folder,
            )
        if result.returncode:
            print(
                (folder / f"pass{i+1}.log").read_text(errors="replace")[-2500:],
                file=sys.stderr,
            )
            result.check_returncode()
    log = (folder / "main.log").read_text(errors="replace")
    if (
        "undefined references" in log
        or "undefined citations" in log
        or "multiply defined" in log
        or "Overfull " in log
    ):
        raise RuntimeError(
            "Review build/paper/main.log for unresolved references or layout errors."
        )
    dest = BUILD / (NAME + ".pdf")
    shutil.copyfile(folder / "main.pdf", dest)
    print("Built", dest.relative_to(ROOT))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions.")
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "stage", nargs="?", choices=["test", "check", "paper", "all"], default="all"
    )
    stage = p.parse_args().stage
    if stage in ("test", "check", "all"):
        test()
    if stage in ("check", "all"):
        check_tables()
    if stage in ("paper", "all"):
        compile_paper(stage == "all")
