"""Check integer contradictions and exhaust the product of all options.

Only Python's standard library and the explicit inequality list are used.
"""
import json
from pathlib import Path
import sys

from linear import DIM, NAMES, system


def no_duplicates(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def validate(key, rows, multipliers):
    by_name = rows
    if not isinstance(multipliers, dict) or not multipliers.keys() <= by_name.keys():
        raise ValueError(f"{key}: unknown inequality or malformed certificate")
    total = [0]*DIM
    strict = False
    for name, mult in multipliers.items():
        if type(mult) is not int or mult <= 0:
            raise ValueError(f"{key}: invalid multiplier for {name}")
        form, is_strict = by_name[name]
        strict |= is_strict
        for j in range(DIM):
            total[j] += form[j]*mult
    for variable, coeff in zip(NAMES, total[1:]):
        if coeff:
            raise ValueError(f"{key}: {variable} did not cancel")
    # A nonnegative combination is >= 0, or > 0 if it uses a strict row.
    if not (total[0] < 0 or (total[0] == 0 and strict)):
        raise ValueError(f"{key}: no contradiction")
    return total[0]


def check(data):
    base, groups = system()
    rows = dict(base)
    choices = {}
    for name, options in groups.items():
        choices[name] = []
        for i, option in enumerate(options, 1):
            keys = []
            for j, row in enumerate(option, 1):
                key = f'{name}.{i}.{j}'
                if key in rows:
                    raise ValueError(key)
                rows[key] = row
                keys.append(key)
            choices[name].append(set(keys))
    if not isinstance(data, list) or not data:
        raise ValueError('expected a nonempty list of certificates')
    constants = [validate(i, rows, cert) for i, cert in enumerate(data, 1)]

    # A bit per certificate. A choice is compatible with a certificate
    # exactly when it does not exclude any inequality used in that sum.
    masks = []
    for name, options in choices.items():
        all_here = set.union(*options)
        group = []
        for keys in options:
            excluded = all_here - keys
            group.append(sum(1 << i for i, cert in enumerate(data)
                             if excluded.isdisjoint(cert)))
        masks.append(group)

    def visit(depth, available):
        if not available:
            raise ValueError('uncovered branch')
        if depth == len(masks):
            return 1
        return sum(visit(depth+1, available & mask) for mask in masks[depth])

    total = visit(0, (1 << len(data))-1)
    if len(base) != 58 or len(groups) != 14 or total != 1935360:
        raise ValueError('unexpected dimensions')
    print(f'{len(base)} base rows, {len(groups)} groups, {len(NAMES)} variables')
    print(f'{len(data)} integer contradictions cover all {total} choices')
    print(f'{constants.count(0)} sums give 0 > 0')
    print(f'largest support {max(map(len, data))}, largest coefficient '
          f'{max(max(cert.values()) for cert in data)}')


if __name__ == '__main__':
    path = (Path(sys.argv[1]) if len(sys.argv) > 1 else
            Path(__file__).with_name('certificates.json'))
    check(json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=no_duplicates))
