"""Exact finite checks for 'Seven-edge transversals above two-thirds occupancy'.

Use python check.py. All numerical comparisons are rational.
Bit 0 is the first row. Coefficients in a mask can only be 0 or 1.
"""
from fractions import Fraction as Q
from itertools import combinations, product

T = (13, 22, 35, 37, 38, 42, 49, 67, 100)
U = 127
# (n,x,y) and one mask for each point of this tile.
TILES = {
    (1, 1, 0): (7,),
    (2, 0, 1): (114, 89),
    (3, 1, 2): (114, 105, 60),
    (4, 1, 3): (114, 105, 90, 60),
    (6, 2, 4): (114, 105, 90, 85, 60, 60),
    (9, 4, 6): (114, 114, 105, 105, 85, 78, 60, 60, 27),
    (11, 4, 8): (114, 114, 105, 105, 105, 90, 90, 85, 60, 60, 60),
    (12, 4, 9): (114,)*3 + (105,)*3 + (92, 90, 89) + (60,)*3,
    (14, 5, 10): (114,)*4 + (105,)*3 + (92, 89, 78) + (60,)*3 + (27,),
}


def allowed(s):
    return (s.bit_count() <= 3 and s not in T) or U ^ s in T


def degree(masks, i):
    return sum((s >> i) & 1 for s in masks)


def check_supports():
    assert len(set(T)) == 9 and all(s.bit_count() == 3 for s in T)
    assert all(s & t for s, t in combinations(T, 2))
    available = [s for s in range(128) if allowed(s)]
    for s, t in product(available, repeat=2):
        assert s | t != U
    tight = []
    for s in available:
        assert (s & 120).bit_count() <= 3 and s.bit_count() <= 4
        score = sum((s >> i & 1)*w for i, w in enumerate((2, 2, 2, 1, 1, 2, 1)))
        signature = tuple((s & m).bit_count() % 2 for m in (13, 22))
        assert score <= 6
        if score == 6:
            assert signature == (0, 0)
            tight.append(s)
        if score == 5:
            assert signature != (1, 1)
        assert all(allowed(s & ~(1 << i)) for i in range(7))
    assert tight == [7, 27, 60, 78, 85, 105, 114]
    for (n, x, y), tile in TILES.items():
        assert len(tile) == n and all(allowed(s) for s in tile)
        assert all(degree(tile, i) >= (x if i < 3 else y) for i in range(7))
    print('allowed supports', len(available), 'tiles', len(TILES))

def realize(n, x, y):
    """Return exactly n masks with the specified integer row counts."""
    h = n - x
    assert n >= x >= 0 and 0 <= 4*y <= 3*n and 3*x + 4*y <= 4*n
    assert 6*h >= 5*y and 6*h - 5*y != 1
    out = []
    if y == 1:
        out.extend(TILES[2, 0, 1])
    elif y >= 2:
        j = max(0, y-h)
        if y <= 9*j:
            e = y - 6*j
            assert e != 1 and 0 <= e <= 3*j
            threes, rem = divmod(e, 3)
            if rem == 1:
                threes -= 1
                twos = 2
            else:
                twos = rem // 2
            assert min(threes, twos, j-threes-twos) >= 0
            out.extend(TILES[9, 4, 6] * (j-threes-twos))
            out.extend(TILES[11, 4, 8] * twos)
            out.extend(TILES[12, 4, 9] * threes)
        else:
            z = y - 9*j
            if z == 1:
                assert j > 0
                out.extend(TILES[12, 4, 9] * (j-1))
                out.extend(TILES[14, 5, 10])
            else:
                out.extend(TILES[12, 4, 9] * j)
                if z % 3 == 1:
                    out.extend(TILES[6, 2, 4])
                    z -= 4
                elif z % 3 == 2:
                    out.extend(TILES[3, 1, 2])
                    z -= 2
                assert z >= 0 and z % 3 == 0
                out.extend(TILES[4, 1, 3] * (z//3))
    assert len(out) <= n
    out.extend([7] * (n-len(out)))
    for i in range(7):
        extra = degree(out, i) - (x if i < 3 else y)
        assert extra >= 0
        for j, mask in enumerate(out):
            if extra == 0:
                break
            if mask >> i & 1:
                out[j] ^= 1 << i
                extra -= 1
    return out

def check_realizations(limit=56):
    # A reproducible finite smoke test, separate from the proof by tiling.
    tests = 0
    for n in range(1, limit+1):
        for x in range(n+1):
            for y in range(min(3*n//4, (4*n-3*x)//4, 6*(n-x)//5)+1):
                if 6*(n-x) - 5*y == 1:
                    continue
                masks = realize(n, x, y)
                assert len(masks) == n and all(allowed(s) for s in masks)
                assert [degree(masks, i) for i in range(7)] == [x]*3 + [y]*4
                tests += 1
    print('realizations through n =', limit, 'checked', tests)


def f(x):
    return max(0, Q(3, 4)*x-Q('.372'))


def p(a, b):
    return max(0, Q(3, 2)*(a+b)-1, Q(3, 2)*(a+b+max(a, b))-2)


def cost_difference(a, b, region):
    # Use the extension from the indicated side at every discontinuity.
    r = max(Q(3, 4)*a, Q(6, 5)*a-Q(1, 5)) if region else 0
    L = (max(0, b-Q('.33')), 0, a-Q('.33'))[region]
    return (Q('.94')*a+Q('1.055')*b-L-Q('1.05')*r
            -Q('2.75')*(f(b)-f(a))-Q('.625')*p(a, b))


def check_polygons():
    regions = [
        (Q(0), Q('.439'), Q('.67')),
        (Q('.439'), Q('.496'), Q('.66')),
        (Q('.496'), Q('.66'), Q('.66')),
        (Q('.66'), Q('.67'), Q('.525')),
    ]
    for i, (lo, hi, top) in enumerate(regions):
        region = (0, 1, 1, 2)[i]
        def ceiling(a):
            return min(top, 1-Q(3, 4)*a) if region == 1 else top
        vertices = [(a, b) for a in (lo, hi) for b in (0, ceiling(a))]
        kink = (1-top)*Q(4, 3)
        if region == 1 and lo < kink < hi:
            vertices.append((kink, top))
        margins = [cost_difference(a, b, region) for a, b in vertices]
        assert min(margins) >= 0
        print('polygon', i+1, 'vertices', len(vertices), 'minimum slack', min(margins))

def check_fano():
    positions = ' DCABABA'
    lines = [t for t in combinations(range(1, 8), 3) if t[0] ^ t[1] == t[2]]
    assert len(lines) == 7
    assert all(set(t) & set(u) for t, u in combinations(lines, 2))
    types = {''.join(sorted(positions[i] for i in t)) for t in lines}
    assert types == {'AAB', 'AAC', 'ABD', 'ACD', 'BBC'}
    print('line types', *sorted(types))


def check_constants():
    alpha, delta, u = Q('.67'), Q('.02'), Q('.439')
    assert (Q('.34') - Q('.75')*u)*(1/Q('.68')-Q('.66')) / u < delta
    assert Q('.34')*(Q('.68') + 1/Q('.66')) < Q('.75')
    assert Q('.94')+Q('1.055')-Q('.75')*(Q('1.05')+Q('.625')) == Q('.73875')
    assert 6*(1-u)-5*alpha == Q('.016')
    assert 1+alpha/4+delta == Q('1.1875')
    assert Q('.66')+Q('.73')*(2*Q('1.1875')-Q('1.66')) < Q('1.1875')
    assert Q('.34')*(2-Q('.73')*Q('.75'))/Q('.66') < Q('.75')
    assert Q('1.005') + Q('1.25')*Q('.496')+Q('.372') < 2


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    check_supports()
    check_polygons()
    check_fano()
    check_constants()
    check_realizations()
