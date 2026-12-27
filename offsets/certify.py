"""Optional discovery procedure. Verification needs neither this file nor Z3.

Branch on one disjunction at a time. If the active rows are inconsistent,
reuse the smaller infeasible subsystem on any branch containing it. Convert
the final subsystems to integer contradictions by a dual linear program.
"""
from fractions import Fraction
import json
import math
from pathlib import Path
import sys

import z3
from linear import system, DIM, NAMES


class Proof:
    def __init__(self):
        base, groups = system()
        self.base = frozenset(base)
        self.rows = dict(base)
        self.add = {}
        for name, options in groups.items():
            self.add[name] = []
            for i, option in enumerate(options, 1):
                new = {f"{name}.{i}.{j}": r for j, r in enumerate(option, 1)}
                self.add[name].append(frozenset(new))
                self.rows.update(new)

        self.track = {k: z3.Bool("t_"+k) for k in self.rows}
        variables = z3.Reals(" ".join(NAMES))
        self.solver = z3.SolverFor("QF_LRA")
        self.solver.set(unsat_core=True)
        for k, (form, strict) in self.rows.items():
            a = form[0]+z3.Sum([c*v for c, v in zip(form[1:], variables) if c])
            self.solver.add(z3.Implies(self.track[k], a > 0 if strict else a >= 0))
        self.cache = {}
        self.known = {}

    def check(self, active):
        """Return an inconsistent subset, or None for a feasible relaxation."""
        if active in self.cache:
            return self.cache[active]
        for support, core in self.known.items():
            if support <= active:
                self.cache[active] = core
                return core
        assumptions = [self.track[k] for k in sorted(active | self.base)]
        status = self.solver.check(*assumptions)
        if status == z3.unsat:
            core = frozenset(str(t)[2:] for t in self.solver.unsat_core())
            self.known[core-self.base] = core
            self.cache[active] = core
            return core
        if status != z3.sat:
            raise RuntimeError(status)
        self.cache[active] = None
        return None

    def branch(self, active, remaining):
        core = self.check(active)
        if core:
            return sorted(core), core-self.base
        if not remaining:
            raise RuntimeError("compatible branch", active)

        # Prefer the list with the fewest surviving alternatives.
        best = None
        for j, k in enumerate(remaining):
            parts = self.add[k]
            alive = sum(self.check(active | p) is None for p in parts)
            rank = (alive, Fraction(alive, len(parts)), len(parts), j)
            if best is None or rank < best[0]:
                best = (rank, k)
            if not alive:
                break
        k = best[1]
        next_groups = tuple(u for u in remaining if u != k)
        kids = []
        sources = frozenset()
        for part in self.add[k]:
            tree, used = self.branch(active | part, next_groups)
            if not used & part:
                # The subtree is independent of this choice.
                return tree, used
            sources |= used-part
            kids.append(tree)
        return {k: kids}, sources


def generate(key, rows):
    # Every multiplier is nonnegative. Cancel all variables and normalize
    # (strict weight minus constant) to 1 before clearing denominators.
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


def leaves(tree):
    if isinstance(tree, list):
        yield tuple(tree)
    else:
        for child in next(iter(tree.values())):
            yield from leaves(child)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python certify.py regenerated.json')
    p = Proof()
    first = ['reservation', 'force', 'minimum', 'split']
    order = first + [k for k in p.add if k not in first]
    tree, used = p.branch(frozenset(), tuple(order))
    if used:
        raise RuntimeError(used)
    sums = []
    for i, support in enumerate(sorted(set(leaves(tree)))):
        rows = [(k, *p.rows[k]) for k in support]
        sums.append(generate(i, rows))
    Path(sys.argv[1]).write_text(json.dumps(sums, sort_keys=True, indent=1)+'\n',
                                 encoding='utf-8', newline='\n')
    print(f'Z3 {z3.get_version_string()} constructed {len(sums)} certificates')
