#!/usr/bin/env python3
"""Reconstruct extremizers and verify all subset orders with exact integers.

Run with Python 3.10+ from a writable copy. Only the standard library is used.
The tables certify finite moment and list questions, not continuous minimax fits.
"""

from fractions import Fraction as Q
from itertools import combinations, count, permutations
from math import lcm, gcd, prod
from pathlib import Path
import csv


def integral(values):
    denominator = lcm(*(Q(a).denominator for a in values))
    values = tuple(int(denominator * a) for a in values)
    g = gcd(*values)
    return tuple(a // g for a in values)


def moment(x, a, sites, degree):
    return sum(ai * xi**degree * prod(xi - x[k] for k in sites) for xi, ai in zip(x, a))


def construct(x):
    """Use zero-based indices. Exact rational arithmetic, integer input."""
    n = len(x)
    r = (n - 1) // 3
    if not r:
        return (1,) * n
    U = tuple(range(1, 2 * r, 2))
    e = 2 * r + 1
    V = U + (e,)
    N = 3 * r + 1
    K = tuple(i for i in range(N) if i not in V)
    extras = tuple(range(N, n))

    def poly(S, t):
        return prod(t - x[i] for i in S)

    def deriv(S, i):
        return prod(x[i] - x[j] for j in S if i != j)

    def restore(a, S, variable):
        # Lagrange interpolation eliminates the moments on S to order r-1.
        for i in variable:
            a[i] = -sum(
                a[j] * poly(S, x[j]) * poly([k for k in variable if k != i], x[j])
                for j in range(n)
                if j not in variable
            ) / (deriv(variable, i) * poly(S, x[i]))

    a = [Q(0)] * n
    for i in V:
        a[i] = Q(1, abs(deriv(range(N), i)))
    restore(a, U, K[:r])
    rays = []
    for j in K[r:]:
        W = K[:r] + (j,)
        rays.append(
            [Q(1, poly(U, x[i]) * deriv(W, i)) if i in W else Q(0) for i in range(n)]
        )
    # These r kernel directions form a basis by their final r coordinates.
    # A polynomial curve with distinct powers avoids every forbidden affine
    # hyperplane except at finitely many integer parameter values.
    A = integral(a)
    H = [integral(ray) for ray in rays]
    for z in count(1):
        w = [A[i] + sum(v[i] * z**h for h, v in enumerate(H, 1)) for i in range(n)]
        if min(w[:N]) > 0 and all(
            moment(x, w, S, 0) != 0 for S in combinations(range(n), r) if S != U
        ):
            break
    if extras:
        for j in count():
            a = [Q(y) for y in w]
            for i in extras:
                a[i] = Q(1, 2**j)
            restore(a, U, K[:r])
            restore(a, K, U)
            wprime = integral(a)
            if min(wprime) > 0 and all(
                moment(x, wprime, S, 0) != 0
                for S in combinations(range(n), r)
                if S != U
            ):
                w = wprime
                break
    assert min(w) > 0 and all(moment(x, w, S, j) == 0 for S in (K, U) for j in range(r))
    return integral(w)


def verify(original, weights):
    n = len(original)
    x = integral(original)  # Positive scaling preserves all moment orders.
    assert all(x[i] < x[i + 1] for i in range(n - 1)) and min(weights) > 0
    nus, maxima = {}, [0] * n
    for k in range(1, n):
        for S in combinations(range(n), k):
            j = next(
                i for i in range(min(k, n - k - 1) + 1) if moment(x, weights, S, i)
            )
            mask = sum(1 << i for i in S)
            nus[mask] = j
            maxima[k] = max(maxima[k], j)

    def deficit(mask):
        return maxima[mask.bit_count()] - nus[mask]

    dp = [0] * (1 << n)
    for mask in range(1, (1 << n) - 1):
        dp[mask] = max(
            deficit(mask), min(dp[mask ^ (1 << j)] for j in range(n) if mask >> j & 1)
        )
    best = min(dp[(1 << n) - 1 - (1 << i)] for i in range(n))
    assert best == (n - 1) // 3
    if n <= 7:

        def cost(order):
            return max(deficit(sum(1 << j for j in order[:k])) for k in range(1, n))

        assert min(map(cost, permutations(range(n)))) == best
    return len(nus), "/".join(map(str, maxima[1:])), best


def write():
    cases = [("four_site", (-1, 0, 1, Q(8, 3)), (33, 55, 9, 9))]
    for n in range(2, 14):
        sites = tuple(Q(j, j + 1) for j in range(n))
        assert all(
            (v - u) / (1 - 2 * u + u * v) == Q(1, 2) for u, v in zip(sites, sites[1:])
        )
        weights = construct(integral(sites))
        cases.append(("orbit", sites, weights))
    path = Path("poles_checks.csv")
    with path.open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(
            [
                "case",
                "n",
                "proper_nonempty_sets",
                "max_orders",
                "loss_exponent",
                "positive_integer_weights",
            ]
        )
        for name, sites, a in cases:
            result = verify(sites, a)
            print(name, len(sites), *result)
            writer.writerow([name, len(sites), *result, " ".join(map(str, a))])


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O or -OO, with assertions enabled.")
    write()
