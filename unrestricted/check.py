"""Replay the final arithmetic using integer multipliers and exact rationals."""
import json
from pathlib import Path
import sys

from arithmetic import DIM, NAMES, cases


def no_duplicates(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def validate(key, rows, multipliers):
    by_name = {name: (form, strict) for name, form, strict in rows}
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
    system = dict(cases())
    if not isinstance(data, dict) or len(system) != 576 or set(data) != set(system):
        raise ValueError("missing, duplicated or unrecognized cases")
    sizes, contradictions = [], []
    for key, rows in system.items():
        contradictions.append(validate(key, rows, data[key]))
        sizes.append(len(data[key]))
    print(f"{len(system)} valid contradictions, {min(sizes)} to {max(sizes)} rows each")
    print(f"{contradictions.count(0)} have the form 0 > 0")


if __name__ == "__main__":
    path = (Path(sys.argv[1]) if len(sys.argv) > 1 else
            Path(__file__).with_name("certificates.json"))
    check(json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicates))
