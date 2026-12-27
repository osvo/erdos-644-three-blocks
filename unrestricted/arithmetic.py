"""Generate the linear cases in Section 6. All arithmetic is exact.

A row (name, form, strict) asserts form >= 0 or, when strict, form > 0.
Each form is represented by its constant followed by its coefficients.
The cases are an optional cross-check. The paper gives a direct proof.
"""
from fractions import Fraction as Q
from itertools import product

NAMES = "X Y w gamma D R gamma_prime D_prime S p q o".split()
DIM = len(NAMES) + 1


class Form(tuple):
    def __new__(cls, entries):
        values = tuple(entries)
        assert len(values) == DIM
        return super().__new__(cls, values)

    def __add__(self, other):
        if not isinstance(other, Form):
            other = constant(other)
        return Form(a+b for a, b in zip(self, other))

    __radd__ = __add__

    def __neg__(self):
        return Form(-a for a in self)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, scale):
        return Form(a*scale for a in self)

    __rmul__ = __mul__


def constant(n):
    return Form([n] + [0]*len(NAMES))


def variable(i):
    return Form(int(j == i+1) for j in range(DIM))


def cases():
    X, Y, w, C, D, R, Cp, Dp, S, p, q, o = map(variable, range(len(NAMES)))
    x, y = 11+X, 11+Y
    J, Jp = 3-2*X-Y, 3-X-2*Y
    h, c, a = 9-X-D, x+C, 11+D-R
    hp, cp, ap = 9-Y-Dp, y+Cp, 11+Dp-S
    base = [
        ("w", w, True), ("w<Y", Y-w, True), ("Y<=X", X-Y, False),
        ("J", J, False), ("gamma", C, False), ("gamma'", Cp, False),
        ("gamma<=J", J-C, False), ("gamma'<=J'", Jp-Cp, False),
        ("D+gamma", D+C-J, True), ("D'+gamma'", Dp+Cp-Jp, True),
        ("R", R-C, False), ("S", S-Cp, False), ("dir", 1+2*Y-w-D, True),
    ]
    e = Q(1, 2)*(1+Y)
    # In order of increasing X. Since Y <= 1, 3Y/2 <= 2Y <= (1+3Y)/2.
    cuts = [Q(3, 2)*Y, 2*Y, Q(1, 2)*(1+3*Y)]
    for high, alt, zone in product(range(2), "AB", range(4)):
        rows = base.copy()
        ell = Y-D if high else constant(0)
        rows.append(("ell", Y-D if high else D-Y, bool(high)))
        rows += [
            ("p-low", p-x, False), ("p-high", 14-X-Y+ell-p, False),
            ("q", 9-X+ell-q, True), ("o", 14-2*X-Y+w-o, False),
            ("p+q+o", 31-p-q-o, False),
        ]
        # L = q + min(a,o) + o. Both inequalities hold.
        low = 31-4*Y+3*w-2*ell
        if alt == "A":
            rows.append(("A", x+q+Y-w+ell-21, True))
        else:
            # Keep both lower bounds, even if one is redundant.
            low2 = 32-4*Y+4*w-3*ell
            rows += [("B:a", q+a+o-low2, True), ("B:o", q+2*o-low2, True)]
        rows += [("L:a", q+a+o-low, True), ("L:o", q+2*o-low, True)]

        if zone > 0:
            rows.append(("zone-low", X-cuts[zone-1], False))
        if zone < 3:
            rows.append(("zone-high", cuts[zone]-X, False))
        e0 = 1+2*Y-X if zone == 3 else e
        li = 1+2*Y-X if zone >= 2 else constant(1)
        lf = 1+2*X-3*Y if zone == 0 else constant(1)
        BG = 9+3*Y-2*X-2*w-R-e0
        BI = 9+3*X-2*Y-2*w-S-e
        comparisons = [
            (x, hp, cp, ap, li, BG),
            (y, h, c, a, constant(1), BI),
            (y, q, p, o, lf, BI),
        ]
        # In rows I and G, choice 1 is excluded by the direction lemma.
        for choices in product((2, 3, 4), (2, 3, 4), (1, 2, 3, 4)):
            branch = rows.copy()
            for label, data, j in zip("IGF", comparisons, choices):
                x0, m, n, a0, lam, cap = data
                forms = (n-m-x0+5, n+cap-21, 10+cap-m-a0-lam,
                         Q(41, 2)-n-a0-lam)
                branch.append((label+str(j), forms[j-1], True))
            key = f"{high}{alt}{zone}-" + "".join(map(str, choices))
            assert len({name for name, _, _ in branch}) == len(branch)
            yield key, branch
