"""Direct finite checks of local assignments and complete families."""
from collections import Counter
from itertools import combinations_with_replacement, product
from random import Random

from witness import solve, three, triple_cost


def check_result(sizes, profiles, result):
    kind, data = result
    assert len(data) == len(sizes)
    k = sum(profiles[0])
    if kind == "cover":
        assert all(0 <= count <= size for count, size in zip(data, sizes))
        assert sum(data) <= 3*k//4 + 5
        assert all(any(a+t > s for a, t, s in zip(p, data, sizes))
                   for p in profiles)
        return
    assert list(map(len, data)) == list(sizes)
    support = set().union(*data)
    assert all(0 <= v < 128 for v in support)
    for i in range(7):
        p = tuple(sum(bool(v & (1 << i)) for v in block) for block in data)
        assert p in profiles
    for v in support:
        missing = 127-v
        assert all(missing & w != missing for w in support)


def local_checks():
    def allowed(m):
        if m in (60, 51, 15):
            return True
        return m.bit_count() <= 3 and (
            not m & 64 or not any(m >> j & 3 == 3 for j in (0, 2, 4)))
    good = [m for m in range(128) if allowed(m)]
    assert len(good) == 64
    assert all((p | q) != 127 for p, q in product(good, repeat=2))
    count = 0
    for n in range(1, 21):
        for a, b, d in combinations_with_replacement(range(n+1), 3):
            value = max(0, a+b+d-n, 2*d+2*b-2*n, 3*d+2*b+a-3*n)
            exc = n % 3 == 2 and a == b == d == 2*(n//3)+1
            assert triple_cost(n, a, b, d) == value + exc
            for c in range(n-value-exc+1):
                block = three(n, a, b, d, c)
                assert all(allowed(m) for m in block)
                count += 1
    print("local assignments", count)


def sample():
    rng = Random(4600703)
    seen = Counter()
    for k in range(1, 81):
        for _ in range(65):
            L, d = rng.randint(1, 9), rng.randint(0, 7)
            sizes = [rng.randint((3*k+3)//4, (3*k+1)//2) for _ in range(L)]
            sizes += [rng.randrange(0, (3*k+3)//4) for _ in range(d)]
            caps = sizes[:L]+[s//2 if s != 2 else 0 for s in sizes[L:]]
            if sum(caps) < k:
                continue
            profiles = []
            for i in range(L):
                x = [0]*len(caps)
                lo = max(2*sizes[i]//3+1, k-sum(caps)+caps[i])
                if lo > min(caps[i], k):
                    continue
                x[i] = rng.randint(lo, min(caps[i], k))
                left = k-x[i]
                for j in rng.sample([j for j in range(len(x)) if j != i], len(x)-1):
                    x[j] = min(caps[j], left)
                    left -= x[j]
                assert left == 0
                profiles.append(tuple(x))
            if rng.randrange(3) == 0 or not profiles:
                slots = [j for j, size in enumerate(caps) for _ in range(size)]
                p = Counter(rng.sample(slots, k))
                profiles.append(tuple(p[j] for j in range(len(caps))))
            result = solve(sizes, profiles)
            check_result(sizes, profiles, result)
            seen[result[0]] += 1
    sizes = (652,)*3
    profiles = [(450, 350, 0), (0, 450, 350), (350, 0, 450)]
    result = solve(sizes, profiles)
    assert result[0] == "Fano"
    check_result(sizes, profiles, result)
    seen[result[0]] += 1
    print("families", sum(seen.values()), sorted(seen.items()))


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Enable assertions when running this checker.")
    local_checks()
    sample()
