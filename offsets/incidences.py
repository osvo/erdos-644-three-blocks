"""Independent support-pair tests for the block assignments in the paper.

A vertex type records every anchor it belongs to. Only the stated
disjointness conditions filter types. A pair must be covered whenever
the union of the two types is the full anchor set. Loads are separate.
"""
from itertools import combinations_with_replacement, product


def types(anchors):
    for t in product((0, 1), repeat=len(anchors)):
        yield frozenset(c for c, bit in zip(anchors, t) if bit)


def options(text):
    return tuple(frozenset(t) for t in text.replace("_", "").split("/"))


def verify(title, anchors, rule, verbose=True):
    full = frozenset(anchors)
    allowed = {v: rule(v) for v in types(anchors)}
    allowed = {v: masks for v, masks in allowed.items() if masks is not None}
    if full in allowed or not all(allowed.values()):
        raise ValueError((title, "common point or empty list of options"))
    pairs = tests = 0
    for v, w in combinations_with_replacement(allowed, 2):
        if v | w != full:
            continue
        pairs += 1
        for mask, other in product(allowed[v], allowed[w]):
            tests += 1
            if not mask & other:
                raise ValueError((title, v, w, mask, other))
    if not pairs:
        raise ValueError((title, "vacuous"))
    if verbose:
        print(f"{title:23} {pairs:3} pairs  {tests:4} option pairs")
    return pairs, tests


def triple(v, mode):
    if len(v) == 3:
        return None
    if not v:
        return options("")
    idx = next(iter(set("123") - v if len(v) == 2 else v))
    if mode == "half":
        r = (int(idx)-1+int(len(v) == 1)) % 3
        return options(["12/34", "13/24", "14/23"][r])
    return options(idx+"4/123" if len(v) == 2 else idx)


def four(v, row):
    core = v & set("123")
    if len(core) == 3 or ("T" in v and len(core) == 2 and "1" in v):
        return None
    if not core:
        return options("")
    name = "".join(sorted(core))+("T" if "T" in v else "")
    names = ("23T", "23", "1T", "1", "13", "2T", "12", "3T")
    if name not in names:
        return options("")
    return options(row.split()[names.index(name)])


def area(v):
    if set("BCE") <= v:
        return None
    return {(1, 1, 0): "Y", (1, 0, 1): "X", (0, 1, 1): "Z",
            (1, 0, 0): "D", (0, 1, 0): "U", (0, 0, 1): "V"
            }.get(tuple(int(c in v) for c in "BCE"), "out")


def second(v, mode):
    t = area(v)
    G, F = "G" in v, "F" in v
    if t is None or (t == "Y" and F):
        return None
    if mode == 1:
        if G and (t in ("Y", "D") or (F and t in ("X", "Z"))):
            return None
        if t == "D" and F:
            return options("1/2")
        left = t in ("X", "U") or (t == "Z" and (G or F))
        right = t == "Y" or (t == "V" and G and F) or (t == "Z" and G)
        return options("1"*left+"2"*right)
    mask = ""
    if t == "Y":
        return options("12/13")
    if t == "D" and not F:
        return options("1/2/3")
    mask += "1"*(F and t in ("V", "Z"))
    mask += "2"*(t == "Z" or (F and t in ("D", "X")))
    mask += "3"*(t in ("X", "U") or (t == "Z" and F))
    return options(mask)


def charge(v, mode):
    t = area(v)
    G, W = "G" in v, "W" in v
    if t is None or (G and t in ("Y", "D")) or (W and t in ("X", "U")):
        return None
    if t == "Z" and G and W:
        return None
    if t == "Z" and G:
        return options(mode)
    if t == "D" and W:
        return options("1/2" if mode == "12" else mode)
    left = t == "Y" or (t == "V" and G)
    right = (t in ("Y", "Z") and W) or (t == "X" and G)
    return options("1"*left+"2"*right)


def pivot(v):
    B, E, A, W = (c in v for c in "BEAW")
    if B and E:
        return None if A or W else options("2/13")
    first = (E and A) or (B and not E and not A)
    both = (B and A) or (A and W and not B and not E)
    mask = "1"*first+"2"*(both or (E and A and W))+"3"*both
    if E and not (A and W):
        return options(mask+"2/"+mask+"3")
    return options(mask)


def forced(v):
    t, reply = area(v), "T" in v
    if t is None or (t == "Z" and reply):
        return None
    return options({"X": "123" if reply else "1", "Y": "123" if reply else "2",
                    "Z": "3", "D": "3", "U": "1" if reply else "1/3",
                    "V": "2", "out": ""}[t])


def disjoint(v):
    if {"2", "3", "T"} <= v:
        return None
    return four(v, "_ 12/13 1/23 _ 2 2 3 3")


def maximum(v):
    if {"3", "T"} <= v and not ({"1", "2"} & v):
        return None
    return four(v, "123 23 2/3 1/2/3 1 1 1/2/3 _")


def main():
    tests = [verify(mode, "123", lambda v: triple(v, mode)) for mode in ("half", "star")]
    # Columns H, P1-H, A1, U1-, P2, A2, P3, A3.
    patterns = {
        "I": "123 3 3 1/2/3 1 1 2 2",
        "II": "12 2 2 1/2 13 1/3 1 1",
        "III": "12 2 2 1/2 13/23 3 1 1",
        "overflow": "123 13/23 12/3 1/2/3 1 1 2 2",
        "overflow exchange": "123 23 2/3 1/2/3 1 1 2 2",
    }
    for name, row in patterns.items():
        tests.append(verify(name, "123T", lambda v: four(v, row)))
    tests.append(verify("disjoint products", "123T", disjoint))
    tests.append(verify("maximum", "123T", maximum))
    tests.append(verify("forced", "BCET", forced))
    for mode in (1, 3):
        tests.append(verify(f"F cover {mode}", "BCEGF" if mode == 1 else "BCEF",
                            lambda v: second(v, mode)))
    for mode in ("1", "2", "12"):
        tests.append(verify("charge "+mode, "BCEGW", lambda v: charge(v, mode)))
    tests.append(verify("pivot", "BEAW", pivot))
    print(f"{len(tests)} assignments, {sum(a for a,b in tests)} required pairs, "
          f"{sum(b for a,b in tests)} choices checked")


if __name__ == "__main__":
    main()
