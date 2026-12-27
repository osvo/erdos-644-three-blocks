"""Exact finite part of the profile-selection argument (Python >= 3.10).

For 4,5 columns, row entries are scaled by 4/k. The final column
collects all mass outside the selected square. For 6 columns, use only
the off-diagonal entries and clip each w to 1. The solver looks for
failure of every sufficient test, so each target answer is UNSAT.
"""
from argparse import ArgumentParser
from itertools import combinations, product
from pathlib import Path

import z3 as z


def data(m):
    S = z.SolverFor("QF_LRA")
    w = [z.Real(f"w{i}") for i in range(m)]
    r = [[z.Real(f"r{i}_{b}") for b in range(m + int(m < 6))]
         for i in range(m)]
    for i, row in enumerate(r):
        if m == 6:
            S.add(row[i] == 0, w[i] >= 0, w[i] <= 1, z.Sum(row) <= 1+w[i])
        else:
            S.add(w[i] >= 0, z.Sum(row) == 4,
                  row[i]+w[i] >= 3, row[i] > 2*w[i])
        S.add(*(a >= 0 for a in row))
        if i:
            S.add(w[i-1] >= w[i])
    if m < 6:
        S.add(z.Sum(w) >= 3)
    if m > 4:
        S.add(z.Sum(w[:-1]) <= 3)
    return S, w, r


def pair_failure(S, w, r, i, j):
    base = (r[i][i]+r[j][j]-2*w[i]-2*w[j]
            + (r[i][j]+r[j][i])*z.RealVal(3)/2)
    # At most one outside block costs anything. We use size 3 there.
    S.add(z.Or(base > 3, *[2*base+3*(r[i][b]+r[j][b]) > 12
                            for b in range(len(r[i])) if b not in (i, j)]))


def triple_failure(S, w, r, T):
    m = len(r)
    upper, sharp = [], []
    for b in T:
        y, a = [r[i][b] for i in T if i != b]
        u = w[b]
        upper.append([0, 2*(y+a-u)])
        if m == 4:
            sharp.append([0, y+a-u, 2*y-2*u, 2*a-2*u,
                          2*y+a-3*u, 2*a+y-3*u])
    if m == 6:
        # Here h_i is an upper bound on X_i - 1.
        h = [w[i] - sum(r[i][j] for j in T if j != i) for i in T]
        outside = [0, z.Sum(h)] + [2*(a+b-1) for a, b in combinations(h, 2)]
    else:
        X = [z.Sum([r[i][b] for b in range(m+1) if b not in T]) for i in T]
        outside = [0, z.Sum(X)-3] + [2*(a+b-3) for a, b in combinations(X, 2)]
    # Sum of maxima > 3 iff some choice of summands has sum > 3.
    S.add(z.Or(*[sum(v) > 3 for v in product(*upper, outside)
                 if any(isinstance(x, z.AstRef) for x in v)]))
    if m == 4:
        # Add the stronger condition using four existential variables.
        chosen = []
        for forms in sharp + [outside]:
            cost = z.FreshReal("cost")
            S.add(z.Or(*(cost == x for x in forms)))
            chosen.append(cost)
        S.add(z.Sum(chosen) > 3)


def instance(m):
    S, w, r = data(m)
    if m < 6:
        for i, j in combinations(range(m), 2):
            pair_failure(S, w, r, i, j)
    for T in combinations(range(m), 3):
        triple_failure(S, w, r, T)
    return S


def cvc_check(formula, check_proofs):
    import cvc5
    tm = cvc5.TermManager()
    solver = cvc5.Solver(tm)
    if check_proofs:
        solver.setOption("check-proofs", "true")
    parser = cvc5.InputParser(solver)
    parser.setStringInput(cvc5.InputLanguage.SMT_LIB_2_6, formula, "selection")
    output = []
    while not parser.done():
        cmd = parser.nextCommand()
        if cmd.isNull():
            break
        answer = cmd.invoke(solver, parser.getSymbolManager()).strip()
        if answer:
            output.append(answer)
    if len(output) != 1:
        raise RuntimeError(output)
    return output[0]


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("cases", type=int, nargs="*")
    p.add_argument("--export", type=Path, help="directory for the QF_LRA files")
    p.add_argument("--engine", choices=("z3", "cvc5", "cvc5-check", "export"),
                   default="z3")
    opt = p.parse_args()
    if opt.engine == "export" and not opt.export:
        p.error("use --export PATH when requesting export only")
    for m in opt.cases or [4, 5, 6]:
        if m not in (4, 5, 6):
            p.error("the cases are 4, 5 and 6")
        S = instance(m)
        formula = "(set-logic QF_LRA)\n" + S.sexpr() + "(check-sat)\n"
        if opt.export:
            opt.export.mkdir(parents=True, exist_ok=True)
            (opt.export / f"case-{m}.smt2").write_text(formula, encoding="ascii")
        if opt.engine == "export":
            continue
        if opt.engine == "z3":
            answer = str(S.check())
        else:
            answer = cvc_check(formula, opt.engine == "cvc5-check")
        print(f"case {m}: {opt.engine} {answer}", flush=True)
        if answer != "unsat":
            raise RuntimeError("selection check failed")


if __name__ == "__main__":
    main()
