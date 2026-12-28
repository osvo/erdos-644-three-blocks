"""Explore the mixed intersecting triples for a 3+4 split of the rows.

These counts describe a discovery search. They are not premises of
the proof. Only check.py is needed to verify the finite steps.
"""
from itertools import permutations, product
from check import T


def maximal(candidates, excluded=frozenset(), chosen=()):
    """Bron-Kerbosch with adjacency given by nonempty intersection."""
    if not candidates and not excluded:
        yield tuple(sorted(chosen))
        return
    pivot = min(candidates | excluded,
                key=lambda s: (sum(not s & t or s == t for t in candidates), s))
    branch = sorted(s for s in candidates if s == pivot or not s & pivot)
    candidates = set(candidates)
    for s in branch:
        candidates.remove(s)
        yield from maximal({t for t in candidates if s & t},
                           {t for t in excluded if s & t}, chosen+(s,))
        excluded = excluded | {s}


def main():
    mixed = {s for s in range(128) if s.bit_count() == 3 and s & 7 and s & 120}
    group = []
    for p, q in product(permutations(range(3)), permutations(range(3, 7))):
        group.append({s: sum(1 << j for i, j in enumerate(p+q) if s >> i & 1)
                      for s in mixed})
    families = set(maximal(mixed))
    assert T in families
    seen = set()
    count = 0
    for fam in sorted(families):
        if fam in seen:
            continue
        count += 1
        seen.update(tuple(sorted(perm[t] for t in fam)) for perm in group)
    assert seen == families
    print('mixed triples', len(mixed), 'maximal intersecting systems', len(families))
    print('orbits under S3 x S4', count)
    print('system in the paper', T)


if __name__ == '__main__':
    main()
