"""Constructive checks for three-block families with the seven-edge property.

The function solve(n, profiles) returns either a small transversal described
by counts or seven actual rows having no transversal of size two.  Blocks
are in nondecreasing order of size. Integers carry a bit for each row.
Python 3.10+, no third-party packages. Keep assertions enabled.
"""
from itertools import combinations

FULL = (1 << 7) - 1
LINES = [tuple(i-1 for i in l) for l in combinations(range(1, 8), 3)
         if l[0] ^ l[1] ^ l[2] == 0]


def mask(indices):
    return sum(1 << i for i in indices)


def degrees(block):
    return tuple(sum(x >> i & 1 for x in block) for i in range(7))


def checked(block, n, d):
    assert len(block) == n and degrees(block) == tuple(d)
    assert all(0 <= x < 128 for x in block)
    return block


def fano(n, d):
    """Realize d by subsets of line complements with two spare incidences."""
    y = list(d)
    assert len(y) == 7 and all(0 <= x <= n for x in y)

    def total(line):
        return sum(y[i] for i in line)
    assert max(map(total, LINES)) <= 2*n and sum(y) <= 4*n-2
    while sum(y) < 4*n:
        i = next(j for j in range(7) if y[j] < n and
                 all(total(l) < 2*n for l in LINES if j in l))
        y[i] += 1
    out, odd = [], []
    for line in LINES:
        copies, bit = divmod(2*n-total(line), 2)
        out += [FULL ^ mask(line)]*copies
        if bit:
            odd.append(line)
    if odd:
        assert len(odd) == 4
        t, = set(range(7)).difference(*odd)
        j = next((i for i in range(7) if i != t and y[i] > d[i]), None)
        if j is None:
            assert y[t] >= d[t]+2
            repair = [l for l in LINES if t in l][:2]
        else:
            repair = [l for l in odd if j in l]
        assert len(repair) == 2
        out += [FULL ^ mask(l) for l in repair]
    for i, (have, want) in enumerate(zip(degrees(out), d)):
        surplus = have-want
        assert surplus >= 0
        for j, x in enumerate(out):
            if not surplus:
                break
            if x >> i & 1:
                out[j] ^= 1 << i
                surplus -= 1
        assert not surplus
    assert all(any(not x & mask(l) for l in LINES) for x in out)
    return checked(out, n, d)


def cost(n, a, b):
    M, m = max(a, b), min(a, b)
    twice = max(0, 3*(a+b)-2*n, 6*M+3*m-4*n)
    extra = int(n % 3 == 2 and a == b == 2*(n//3)+1)
    return (twice+1)//2 + extra


def matching(n, a, b, c):
    """Use labels A0,A1,A2,B0,B1,B2,C, in that order."""
    assert min(a, b, c) >= 0 and max(a, b, c) <= n
    assert c <= n-cost(n, a, b)
    if a < b:
        raw = matching(n, b, a, c)
        out = [((x & 7) << 3) | ((x >> 3) & 7) | (x & 64) for x in raw]
        return checked(out, n, [a]*3+[b]*3+[c])
    Q = max(0, 3*(a+b-n)+c)
    assert Q <= n-c and 2*Q <= 3*b
    special = False
    if Q and c == 1:
        u = a+b-n
        assert u >= 0
        if b >= 2*u+2:
            Q += 1
        else:
            assert b == 2*u+1 and a == n-u-1 and n >= 3*u+3
            special = True
    q = [(Q+2-i)//3 for i in range(3)]
    assert sum(q) == Q and max(q)-min(q) <= 1
    out = []
    for i in range(3):
        out += [63 ^ (9 << i)] * q[i]
    N = n-Q
    if special:
        assert N >= 2
        out.extend([64+1+2, 1+4+8]+[7]*(N-2))
    else:
        d = [a+b-2*Q+2*x for x in q]
        assert max(d) <= N and min(d) >= 0 and sum(d) <= 3*N-c
        more = [64]*c + [0]*(N-c)
        start = 0
        for i in range(3):
            skip = {(start+j) % N for j in range(N-d[i])}
            start += len(skip)
            need_a = a-Q+q[i]
            assert 0 <= need_a <= d[i]
            for j in range(N):
                if j not in skip:
                    more[j] |= 1 << (i if need_a else i+3)
                    need_a -= int(need_a > 0)
            assert not need_a
        out.extend(more)
    assert all(x in (54, 45, 27) or (x.bit_count() <= 3 and
               (not x & 64 or not (x & (x >> 3) & 7))) for x in out)
    return checked(out, n, [a]*3+[b]*3+[c])

def fits(n, p, targets):
    return all(p[i] <= n[i]-targets[i] for i in range(3))


def balanced(n, profiles, x):
    out = [[0]*m for m in n]
    groups = [[], [], []]
    for i, a in enumerate(x):
        u = (3*a+1)//2
        assert u <= n[i]
        for j in range(3*a):
            out[i][j % u] |= 1 << (j//a)
        for j in range(u):
            missing = next(t for t in range(3) if not (out[i][j] >> t & 1))
            groups[missing].append((i, j))
    for t, group in enumerate(groups):
        match = [tuple(i for i in l if i != t) for l in LINES
                 if t in l and max(l) > 2]
        assert len(match) == 2
        # Choose the three edges of a triangle for any unmatched leftovers.
        match.sort(key=lambda pair: 6 in pair)
        for j, (i, v) in enumerate(group):
            out[i][v] |= mask(match[j % 2])
    for t in range(3, 7):
        ban = tuple(sum(y >> t & 1 for y in block) for block in out)
        chosen = next((p for p in profiles if fits(n, p, ban)), None)
        if chosen is None:
            return 'cover', ban
        for i in range(3):
            need = chosen[i]
            for j in range(n[i]):
                if out[i][j] & (1 << t):  # was forbidden
                    out[i][j] ^= 1 << t
                elif need:
                    out[i][j] |= 1 << t
                    need -= 1
            assert not need
    return 'balanced', out


def solve(n, profiles):
    """Produce and check a certificate. Endpoints and quotas are integral."""
    n = tuple(n)
    profiles = sorted(set(map(tuple, profiles)))
    assert len(n) == 3 and 0 <= n[0] <= n[1] <= n[2] and profiles
    k = sum(profiles[0])
    assert k >= 1 and all(len(p) == 3 and sum(p) == k and min(p) >= 0
                          and fits(n, p, (0, 0, 0)) for p in profiles)
    goal = (3*k)//4+2
    def cover(h):
        h = tuple(h)
        assert sum(h) <= goal and all(0 <= y <= x for x, y in zip(n, h))
        assert not any(fits(n, p, h) for p in profiles)
        return 'cover', h
    def witness(name, blocks):
        assert list(map(len, blocks)) == list(n)
        labels = set().union(*blocks)
        assert all(x | y != FULL for x in labels for y in labels)
        for profile in zip(*map(degrees, blocks)):
            assert profile in profiles
        return name, blocks
    high = {p: tuple(i for i in range(3) if 3*p[i] > 2*n[i]) for p in profiles}
    for p in profiles:
        if not high[p]:
            name, data = balanced(n, profiles, p)
            return cover(data) if name == 'cover' else witness(name, data)
    easy = [(m+2)//3 for m in n]
    if sum(easy) <= goal:
        return cover(easy)
    assert 4*sum(n) > 9*k
    if n[2] == 1:  # N>9k/4 forces k=1 and three singleton blocks
        if len(profiles) < 3:
            return cover(sum(column) for column in zip(*profiles))
        return witness('singletons', [[7], [24], [96]])
    P = {}
    if 4*n[0] >= 3*k:
        for i in range(3):
            pool = [p for p in profiles if i in high[p]]
            if pool:
                P[i] = min(pool, key=lambda p: p[i])
    else:
        for i in (1, 2):
            pool = [p for p in profiles if high[p] == (i,)]
            if not pool:
                active = set().union(*high.values()) - {i}
                return cover(easy[j] if j in active else 0 for j in range(3))
            P[i] = min(pool, key=lambda p: p[i])
        pool = [p for p in profiles if p[1] < P[1][1] and p[2] < P[2][2]]
        if pool:
            P[0] = min(pool, key=lambda p: p[0])
    w = {i: n[i]-p[i] for i, p in P.items()}
    assert all(3*p[i] > 2*n[i] and all(x[i] < p[i] for j, x in P.items()
               if i != j) for i, p in P.items())
    tau_test = [w[i]+1 if i in w else 0 for i in range(3)]
    if sum(tau_test) <= goal:
        return cover(tau_test)
    if len(P) == 2:
        r, = set(range(3)) - set(P)
    else:
        assert len(P) == 3
        over = [i for i in range(3) if sum(P[j][i] for j in range(3)
                if j != i) > 2*w[i]]
        if not over:
            rows = [P[2], P[2], P[0], P[2], P[0], P[1], P[1]]
            return witness('fano', [fano(m, d) for m, d in zip(n, zip(*rows))])
        r = min(over)
    A, B = [p for i, p in sorted(P.items()) if i != r]
    T = tuple(cost(m, a, b) for m, a, b in zip(n, A, B))
    assert all(t <= m for t, m in zip(T, n)) and sum(T) <= goal
    C = next((p for p in profiles if fits(n, p, T)), None)
    if C is None:
        return cover(T)
    return witness(f'match{len(P)}-residual{r+1}',
                   [matching(*args) for args in zip(n, A, B, C)])
