"""Witness construction for large blocks and blocks with occupancy <= half.

Run from a copy of the repository. Import the two constructions proved
in the first paper in the parent directory. Integer masks have one bit
per row. No SMT solver is used to construct or verify an instance.
"""
from itertools import combinations
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from construct import LINES, FULL, checked, cost, fano, mask, matching


def allocate(lo, hi, total):
    """Fill integral intervals greedily to an exact total."""
    result = list(lo)
    left = total - sum(lo)
    assert left >= 0 and len(hi) == len(lo)
    for j, upper in enumerate(hi):
        assert lo[j] <= upper
        increase = min(left, upper-lo[j])
        result[j] += increase
        left -= increase
    assert left == 0
    return result


def triple_cost(n, a, b, d):
    x, y, z = sorted((a, b, d), reverse=True)
    value = max(0, x+y+z-n, 2*(x+y-n), 3*x+2*y+z-3*n)
    return value + int(n % 3 == 2 and x == y == z == 2*(n//3)+1)


def residual(demand, N, c):
    # Assign to c marked vertices, each with at most two slots outside
    # the last row. Two slots on a marked vertex use different pairs.
    U = N - c
    lower = [max(0, a-U) for a in demand]
    def sums(v):
        return [v[j]+v[j+1] for j in (0, 2, 4)]
    extra = max(sum(lower), sum(demand)-3*U)
    assert 0 <= extra <= 2*c
    by_pair = allocate(sums(lower), [min(c, q) for q in sums(demand)], extra)
    marked = []
    for j in (0, 2, 4):
        marked += allocate(lower[j:j+2], demand[j:j+2], by_pair[j//2])
    # Consecutive runs on the two circles. The marked runs for any
    # pair together have length at most c, the unmarked runs per row
    # have length at most U.
    out = [64]*c + [0]*U
    im = iu = 0
    for j, a in enumerate(demand):
        for _ in range(marked[j]):
            out[im % c] |= 1 << j
            im += 1
        for _ in range(a-marked[j]):
            out[c + iu % U] |= 1 << j
            iu += 1
    assert im <= 2*c and iu <= 3*U
    return out


def three(n, a, b, d, c):
    """Realize row counts A B A D B D C with pairs AB, AD, BD."""
    assert min(a, b, d, c) >= 0 and max(a, b, d, c) <= n
    assert c <= n - triple_cost(n, a, b, d)
    entries = [a, b, a, d, b, d]
    Q = max(0, 2*(a+b+d)-3*n+c)
    assert Q <= n-c
    lo, hi = [], []
    for i in (0, 2, 4):
        v, u = sorted(entries[i:i+2])
        lo.append(max(0, Q-v))
        hi.append(min(n-u, n-(u+v+c+1)//2))
    q = allocate(lo, hi, Q)
    out = []
    for j, count in enumerate(q):
        out += [63 ^ (3 << (2*j))]*count
    reduced = [t-Q+q[i//2] for i, t in enumerate(entries)]
    out.extend(residual(reduced, n-Q, c))
    assert all(m in (60, 51, 15) or (m.bit_count() <= 3 and
               (not m & 64 or not (m & (m >> 1) & 21))) for m in out)
    return checked(out, n, entries+[c])


def fits(n, p, charges):
    return all(x+y <= size for x, y, size in zip(p, charges, n))


def balanced(n, profiles, x, large, high):
    # Local agreement outside the globally charged pool.
    out = [[0]*size for size in n]
    groups = {}
    for i, a in enumerate(x):
        u = (3*a+1)//2
        assert u <= n[i]
        in_budget = large[i] and (i in high or 3*u > n[i])
        bucket = groups.setdefault(-1 if in_budget else i, [[], [], []])
        for j in range(3*a):
            out[i][j % u] |= 1 << (j//a)
        for j in range(u):
            missing = next(t for t in range(3) if not out[i][j] & (1 << t))
            bucket[missing].append((i, j))
    for buckets in groups.values():
        for t, group in enumerate(buckets):
            pairs = [tuple(i for i in line if i != t) for line in LINES
                     if t in line and max(line) > 2]
            pairs.sort(key=lambda pair: 6 in pair)
            for j, (i, v) in enumerate(group):
                out[i][v] |= mask(pairs[j % 2])
    for t in range(3, 7):
        full = [sum(y >> t & 1 for y in block) for block in out]
        paid = [v if large[i] and (i in high or 3*((3*x[i]+1)//2) > n[i])
                else 0 for i, v in enumerate(full)]
        chosen = next((p for p in profiles if fits(n, p, paid)), None)
        if chosen is None:
            return "cover", paid
        assert fits(n, chosen, full)
        for i, need in enumerate(chosen):
            for j in range(n[i]):
                if out[i][j] & (1 << t):
                    out[i][j] ^= 1 << t
                elif need:
                    out[i][j] |= 1 << t
                    need -= 1
            assert not need
    return "balanced", out

def tiny(n, profiles):
    used = [0]*len(n)
    out = [[] for _ in n]
    for m in (7, 24, 96):
        p = next((p for p in profiles if fits(n, p, used)), None)
        if p is None:
            return "cover", used
        for j, amount in enumerate(p):
            out[j] += [m]*amount
            used[j] += amount
    return "disjoint", [block+[0]*(size-len(block))
                        for block, size in zip(out, n)]


def solve(sizes, profiles):
    """Return either ('cover', counts) or (method, lists of support masks)."""
    n = tuple(sizes)
    F = sorted(set(tuple(p) for p in profiles))
    assert n and F and min(n) >= 0
    k = sum(F[0])
    assert k > 0 and all(len(p) == len(n) and sum(p) == k and
                         all(0 <= a <= b for a, b in zip(p, n)) for p in F)
    large = [4*s >= 3*k for s in n]
    assert all(big or (2*max(col) <= s and (s != 2 or max(col) == 0))
               for big, s, col in zip(large, n, zip(*F)))
    if k < 4:
        return tiny(n, F)
    goal = 3*k//4+5
    P = {}
    low = None
    for p in F:
        high = [i for i, s in enumerate(n) if 3*p[i] > 2*s]
        if not high:
            low = p
            continue
        i, = high
        if i not in P or p[i] < P[i][i]:
            P[i] = p
    if len(P) <= 5:
        if low is not None:
            return balanced(n, F, low, large, P)
        h = [size-P[i][i]+1 if i in P else 0 for i, size in enumerate(n)]
        if sum(h) <= goal:
            return "cover", h
    indices = sorted(P, key=lambda i: P[i][i]-n[i])[:6]
    for count, charge, place, name in ((2, cost, matching, "pair"),
                                       (3, triple_cost, three, "triple")):
        for T in combinations(indices, count):
            rows = [P[b] for b in T]
            columns = list(zip(n, *rows))
            h = [charge(*v) if big else 0 for v, big in zip(columns, large)]
            if sum(h) > goal or any(a > b for a, b in zip(h, n)):
                continue
            last = next((p for p in F if fits(n, p, h)), None)
            if last is None:
                return "cover", h
            return name, [place(*column, c) for column, c in zip(columns, last)]
    for i, j, l in combinations(indices, 3):
        rows = [P[l], P[l], P[i], P[l], P[i], P[j], P[j]]
        columns = list(zip(*rows))
        if all(not s or (sum(d) <= 4*s-2 and
                         all(sum(d[t] for t in line) <= 2*s for line in LINES))
               for s, d in zip(n, columns)):
            return "Fano", [fano(s, d) if s else [] for s, d in zip(n, columns)]
    raise AssertionError("no certificate found")
