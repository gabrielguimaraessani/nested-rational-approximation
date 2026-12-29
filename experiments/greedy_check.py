#!/usr/bin/env python3
"""Exact examples separating optimal nesting from reverse greedy deletion."""

import csv
from fractions import Fraction as Q
from itertools import count, product, combinations
from math import prod
from poles_check import integral, moment


def example(n):
    """Construct on the ordered rational orbit 0, 1/2, 2/3, ... (zero-based)."""
    x = integral([Q(i, i + 1) for i in range(n)])
    d = (n - 1) // 2
    U = tuple(range(1, 2 * d, 2))
    rest = [i for i in range(n) if i not in U]

    def polynomial(A, i):
        return prod(x[i] - x[j] for j in A if i != j)

    rays = [Q(0)] * n
    cuts = (-1,) + U + (n,)
    for W in product(*(range(a + 1, b) for a, b in zip(cuts, cuts[1:]))):
        for i in W:
            rays[i] += Q(1, polynomial(U, i) * polynomial(W, i))
    rays = integral(rays)
    assert min(rays[i] for i in rest) > 0
    deriv = [abs(polynomial(range(n), i)) for i in range(n)]
    for z in count(2):
        a = list(rays)
        for j, i in enumerate(U, 1):
            a[i] = Q(1, deriv[i] * z**j)
        a = integral(a)
        prices = [ai * di for ai, di in zip(a, deriv)]
        if not (prices.count(min(prices)) == 1 and prices.index(min(prices)) == U[-1]):
            continue
        ok = True
        for k in range(1, n):
            for S in combinations(range(n), k):
                if not set(U).issubset(S) and not moment(x, a, S, 0):
                    ok = False
                    break
            if not ok:
                break
        if ok:
            return x, a, U, z


def verify(n):
    x, a, U, z = example(n)
    d = len(U)
    assert all(v > 0 for v in a)
    count_sets = 0
    maxima = []
    for k in range(1, n):
        best = 0
        for S in combinations(range(n), k):
            count_sets += 1
            order = next(j for j in range(n - k) if moment(x, a, S, j))
            expected = max(0, 2 * d - k) if set(U) <= set(S) else 0
            assert order == expected
            best = max(best, order)
            if k == d and U[-1] not in S:
                assert order == 0
        maxima.append(best)
    assert maxima[d - 1] == d and count_sets == 2**n - 2
    return (
        n,
        z,
        " ".join(str(i + 1) for i in U),
        U[-1] + 1,
        0,
        d,
        count_sets,
        " ".join(map(str, a)),
    )


def main():
    if not __debug__:
        raise SystemExit("Enable assertions.")
    rows = [verify(n) for n in range(3, 14)]
    with open("greedy_checks.csv", "w", newline="") as out:
        w = csv.writer(out)
        w.writerow(
            [
                "n",
                "z",
                "U_one_based",
                "first_deleted",
                "optimal_exponent",
                "greedy_exponent",
                "proper_nonempty_sets",
                "weights",
            ]
        )
        w.writerows(rows)
    print(
        "Reverse deletion:",
        len(rows),
        "instances,",
        sum(r[6] for r in rows),
        "subsets.",
    )


if __name__ == "__main__":
    main()
