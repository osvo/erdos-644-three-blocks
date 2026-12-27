"""Recompute the two three-block tests from exact vertex types.

Each column is reconstructed from the pair and triple sizes by subtraction,
including inactive singletons. All comparisons are between integer vectors.
"""
from collections import Counter
from itertools import permutations

from incidences import verify, options
from linear import NAMES, constant, variable, system


def regions(order, intersections):
    sizes = {frozenset(k): v for k, v in intersections.items()}
    for a in order:
        sizes[frozenset(a)] = constant(68)
    atoms = {}
    for A in sorted(sizes, key=len, reverse=True):
        atoms[A] = sizes[A] - sum((n for B, n in atoms.items() if A < B), constant(0))
    # An identically zero atom, in particular exact CW, cannot occur.
    return {A: n for A, n in atoms.items() if any(n)}


def test(order, sizes, masks, other):
    atoms = regions(order, sizes)
    allowed = {frozenset(k): options(v) for k, v in masks.items()}
    if not set(allowed) <= atoms.keys():
        raise ValueError("unknown type")
    for v in atoms:
        allowed.setdefault(v, options(""))
    verify(order, order, allowed.get)

    weights = sorted({p for w in [(1, 0, 0), (1, 1, 0), (1, 1, 1), (2, 1, 1)]
                      for p in permutations(w)})
    totals = []
    for w in weights:
        total = constant(-57*sum(w))
        for A, amount in atoms.items():
            total += amount*min(sum(w[int(i)-1] for i in opt) for opt in allowed[A])
        totals.append(total)

    entries = system()[1][order]
    if not all(len(entry) == 1 and entry[0][1] for entry in entries):
        raise ValueError("expected one strict row per option")
    retained = [entry[0][0] for entry in entries]
    if Counter(totals) != Counter(retained+other) or len(weights) != 10:
        raise ValueError(order+" cost mismatch")
    print(f"{order} checked {len(weights)} costs, {len(retained)} retained")


def main():
    (x, y, z, h, c, a, H, C, A, p, q, i, j, o, beta, zeta, v1, b0,
     omega, psi, delta, E, Ex, lam) = map(variable, range(len(NAMES)))
    b, d, t = beta+b0, zeta+v1, i+j+o
    test("BCEW",
         {"BE": x, "BC": y, "CE": z, "BW": b, "EW": d, "CW": beta+zeta,
          "BCW": beta, "CEW": zeta},
         {"CEW": "12", "BCW": "23", "BC": "1/23", "EW": "12/13", "BE": "2/13",
          "CE": "12/13", "BW": "1/23", "B": "1/2", "E": "2/3"},
         [beta-57, zeta+beta-57, 2*beta-46, v1+z-57, y+v1+z+b0-114,
          2*beta+v1-x+z-92, d+2*beta+z-92])
    test("BEFW",
         {"BE": x, "BF": q, "BW": b, "EF": t, "EW": d, "FW": omega+psi+delta,
          "BEF": i, "BFW": psi, "EFW": omega},
         {"EFW": "12", "BFW": "13", "BEF": "23", "BE": "1/23", "FW": "12/13",
          "BF": "13/23", "EW": "12/3", "EF": "12/23", "BW": "2/13",
          "B": "1/2", "E": "1/3", "W": "2/3"},
         [q-57, t-57, omega+psi+delta-57])


if __name__ == "__main__":
    main()
