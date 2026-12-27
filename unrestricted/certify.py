"""Construct integer linear-combination certificates with Z3.

Only this optional generation step requires z3-solver.
"""
import json
import math
from fractions import Fraction
from pathlib import Path
import sys

import z3
from arithmetic import DIM, cases


def generate(key, rows):
    solver = z3.SolverFor("QF_LRA")
    w = z3.Reals(" ".join(f"u{i}" for i in range(len(rows))))
    solver.add(*[x >= 0 for x in w])
    cols = [z3.Sum([v * z3.RealVal(str(form[j]))
                    for v, (_, form, _) in zip(w, rows) if form[j]])
            for j in range(DIM)]
    solver.add(*[t == 0 for t in cols[1:]], cols[0] <= 0)
    solver.add(z3.Sum([v for v, (_, _, strict) in zip(w, rows) if strict])
               - cols[0] == 1)
    status = solver.check()
    if status != z3.sat:
        raise RuntimeError(f"no certificate in {key}: {status}")
    model = solver.model()
    vals = [Fraction(str(model[v])) for v in w]
    scale = math.lcm(*(a.denominator for a in vals))
    weights = [int(a*scale) for a in vals]
    common = math.gcd(*weights)
    return {r[0]: n//common for r, n in zip(rows, weights) if n}


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: python certify.py regenerated.json")
    path = Path(sys.argv[1])
    data = {key: generate(key, rows) for key, rows in cases()}
    path.write_text(json.dumps(data, sort_keys=True, indent=1)+"\n", encoding="utf-8")
    print(f"Z3 {z3.get_version_string()} produced {len(data)} certificates in {path}")


if __name__ == "__main__":
    main()
