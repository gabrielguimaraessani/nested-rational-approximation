"""Find a list minimizing the loss exponent, with a checkable ordering witness.

Read one JSON object with arrays 'sites' and 'weights'. Supply integer values or
strings understood by Fraction. Output indices are one-based in input order.
Work and memory are exponential in the number of sites.
"""

import argparse
import json
from fractions import Fraction
from itertools import combinations
from pathlib import Path
from poles_check import integral, moment


def rational(v):
    if type(v) not in (str, int):
        raise TypeError("Represent an exact rational as an integer or string.")
    return Fraction(v)


def solve(sites, weights):
    n = len(sites)
    if n < 2 or len(weights) != n:
        raise ValueError("Use equally sized lists of length at least two.")
    x = integral(list(map(rational, sites)))
    a0 = list(map(rational, weights))
    if len(set(x)) != n or min(a0) <= 0:
        raise ValueError("Sites must be distinct and weights positive.")
    a = integral(a0)
    size = 1 << n
    pred = [0] * size
    order = [0] * size
    cost = [0] * size
    best = []
    for k in range(1, n):
        group = []
        for S in combinations(range(n), k):
            mask = sum(1 << i for i in S)
            group.append(mask)
            order[mask] = next(j for j in range(n - k) if moment(x, a, S, j))
            pred[mask] = min((mask ^ (1 << i) for i in S), key=lambda v: (cost[v], v))
        target = max(order[mask] for mask in group)
        best.append(target)
        for mask in group:
            cost[mask] = max(target - order[mask], cost[pred[mask]])
    mask = min((size - 1 - (1 << i) for i in range(n)), key=lambda v: (cost[v], v))
    exponent = cost[mask]
    path = []
    prefix = []
    last = (size - 1 - mask).bit_length()
    while mask:
        path.append((mask ^ pred[mask]).bit_length())
        prefix.append(order[mask])
        mask = pred[mask]
    return dict(
        exponent=exponent,
        ordering=path[::-1] + [last],
        prefix_moment_orders=prefix[::-1],
        optimal_moment_orders=best,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    print(json.dumps(solve(**json.loads(args.file.read_text())), indent=2))
