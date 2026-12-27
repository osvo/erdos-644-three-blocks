"""Independently verify the certificates produced by construct.solve.

Run with Python 3.10 or later, with assertions on.  --emit prints fresh
JSON and --extended tests extra matching cases through n=49.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import json
import random
import sys

from construct import solve, cost, matching, fano


def check_answer(n, profiles, answer):
    """Only the block sizes, allowed profiles and output are used here."""
    kind, data = answer
    k = sum(profiles[0])
    if kind == 'cover':
        assert len(data) == 3 and all(0 <= x <= cap for x, cap in zip(data, n))
        assert 4*sum(data) <= 3*k+8
        for p in profiles:
            assert any(a+t > cap for a, t, cap in zip(p, data, n))
    else:
        assert list(map(len, data)) == list(n)
        # Transpose vertex labels to explicit sets of vertices.
        rows = [{(i, j) for i, group in enumerate(data)
                 for j, v in enumerate(group) if v & (1 << r)} for r in range(7)]
        for row in rows:
            assert len(row) == k
            p = tuple(sum(c == i for c, j in row) for i in range(3))
            assert p in profiles
        # For every vertex, the rows it misses have empty intersection.
        # Hence no partner, including itself, completes a transversal.
        vertices = set.union(*rows)
        for vertex in vertices:
            missed = [row for row in rows if vertex not in row]
            assert missed and not set.intersection(*missed)


def all_profiles(n, k):
    return [(x, y, k-x-y) for x in range(min(n[0], k)+1)
            for y in range(max(0, k-x-n[2]), min(n[1], k-x)+1)]


def families():
    tally, examples = Counter(), {}

    def try_it(n, profiles):
        answer = solve(n, profiles)
        check_answer(n, profiles, answer)
        kind, data = answer
        tally[kind] += 1
        record = dict(sizes=n, profiles=sorted(profiles), certificate=data)
        if kind not in examples or sum(n) < sum(examples[kind]['sizes']):
            examples[kind] = record

    # Every nonempty collection for all sorted triples of block sizes
    # from zero through three, and every possible positive edge size.
    for n in combinations_with_replacement(range(4), 3):
        for k in range(1, sum(n)+1):
            pool = all_profiles(n, k)
            for i in range(1, 1 << len(pool)):
                try_it(n, [v for j, v in enumerate(pool) if i >> j & 1])
    exhaustive = sum(tally.values())
    # In the next example a single profile is high in two blocks.
    try_it((4, 34, 46), [(3, 23, 9), (0, 24, 11), (0, 4, 31)])
    try_it((85, 85, 85), [(7, 34, 59), (34, 59, 7), (59, 7, 34)])
    # Fixed integer PRNG and sampling by keys for reproducibility.
    rng = random.Random(11533)
    def draw(m):
        return int(rng.random()*m)
    for rep in range(8000):
        k = 2+draw(79)
        n = tuple(sorted(draw(k*3//2+1) for _ in range(3)))
        if sum(n) < k:
            continue
        pool = all_profiles(n, k)
        if rep % 4:
            pool = [p for p in pool if any(3*a > 2*m for a, m in zip(p, n))]
        if not pool:
            continue
        chosen = []
        for _ in range(min(len(pool), 1+draw(19))):
            j = draw(len(pool))
            pool[j], pool[-1] = pool[-1], pool[j]
            chosen.append(pool.pop())
        try_it(n, chosen)
    return dict(exhaustive_small=exhaustive, total_families=sum(tally.values()),
                outcomes=dict(tally), examples=examples)

def local_tests(bound):
    counts = Counter()
    union = set()
    for n in range(bound+1):
        for a, b in product(range(n+1), repeat=2):
            price = cost(n, a, b)
            for c in range(n-price+1):
                supports = matching(n, a, b, c)
                union.update(supports)
                assert len(supports) == n
                assert [sum(int(bool(x & 2**i)) for x in supports) for i in range(7)] == (
                    [a]*3 + [b]*3 + [c])
                counts['matching'] += 1
                if c == 1 and a+b >= n:
                    counts['single_mark_adjustment'] += 1
    assert not any(x | y == 127 for x in union for y in union)
    # Obtain lines by x+y over the three-bit vector space.
    lines = {tuple(sorted((x-1, y-1, (x ^ y)-1)))
             for x, y in combinations(range(1, 8), 2)}
    totals = set()
    for n in range(1, 5):
        for d in product(range(n+1), repeat=7):
            if sum(d) > 4*n-2 or any(sum(d[i] for i in l) > 2*n for l in lines):
                continue
            block = fano(n, d)
            assert len(block) == n
            assert tuple(sum(bool(b & 2**i) for b in block) for i in range(7)) == d
            totals.update(block)
            counts['fano'] += 1
    assert all(x | y != 127 for x in totals for y in totals)
    assert cost(2, 1, 1) == 2
    return dict(counts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    if sys.argv[1:] == ['--extended']:
        print('Extended checks', local_tests(49))
    else:
        result = families()
        result['local'] = local_tests(18)
        text = json.dumps(result, indent=2, sort_keys=True)
        if sys.argv[1:] == ['--emit']:
            print(text)
        else:
            assert not sys.argv[1:]
            assert json.loads(Path(__file__).with_name('certificate.json').read_text(
                encoding='utf-8')) == json.loads(text)
            print('PASS', result['total_families'], 'families, including',
                  result['exhaustive_small'], 'exhaustive small cases')
            print(result['outcomes'], result['local'])
