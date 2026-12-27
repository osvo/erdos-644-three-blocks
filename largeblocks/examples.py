"""Examples from Section 6 of the paper. Run here with Python 3.10+."""
from itertools import combinations
from check import check_result
from witness import cost, solve, three, triple_cost


def pair_costs(sizes, profiles):
    return [sum(cost(n, a, b) for n, a, b in zip(sizes, A, B))
            for A, B in combinations(profiles, 2)]


def verify(sizes, profiles, method):
    answer = solve(sizes, profiles)
    check_result(sizes, profiles, answer)
    assert answer[0] == method
    print(sum(profiles[0]), method, "verified")


if __name__ == "__main__":
    sizes = (111,)*5
    P = [tuple(90*(j == i) + 30*(j == (i+1) % 5) for j in range(5))
         for i in range(5)]
    assert sorted(pair_costs(sizes, P)) == [96]*5 + [141]*5
    cols = list(zip(sizes, P[0], P[2], P[4]))
    assert [triple_cost(*col) for col in cols] == [18, 0, 0, 0, 0]
    rows = [three(*col, c) for col, c in zip(cols, P[1])]
    check_result(sizes, P, ("triple", rows))
    verify(sizes, P, "triple")

    sizes = (652,)*3
    P = [(450, 350, 0), (0, 450, 350), (350, 0, 450)]
    assert pair_costs(sizes, P) == [617]*3
    assert [triple_cost(*col) for col in zip(sizes, *P)] == [296]*3
    verify(sizes, P, "Fano")
