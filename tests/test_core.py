import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments"))

from fractions import Fraction as F
from itertools import combinations
from math import prod
from ordering import solve
from greedy_check import example
from poles_check import moment


class ExactTests(unittest.TestCase):
    def test_witness(self):
        result = solve([-1, 0, 1, "8/3"], [33, 55, 9, 9])
        self.assertEqual(result["exponent"], 1)
        self.assertEqual(sorted(result["ordering"]), [1, 2, 3, 4])
        self.assertEqual(result["optimal_moment_orders"], [1, 1, 0])
        self.assertEqual(
            max(
                x - y
                for x, y in zip(
                    result["optimal_moment_orders"], result["prefix_moment_orders"]
                )
            ),
            1,
        )

    def test_invalid_inputs(self):
        for x, a in [([1, 1], [1, 1]), ([0, 1], [-1, 1]), ([1], [1])]:
            with self.assertRaises(ValueError):
                solve(x, a)
        with self.assertRaises(TypeError):
            solve([1, 2.0], [1, 2])

    def test_greedy_optimum(self):
        for n in range(3, 9):
            x, a, U, z = example(n)
            self.assertEqual(solve(x, a)["exponent"], 0)

    def test_interpolatory_quadrature(self):
        x = [F(-1), F(0), F(1), F(8, 3)]
        a = [33, 55, 9, 9]
        for k in range(1, len(x)):
            for S in combinations(range(len(x)), k):
                w = [
                    sum(
                        A * prod((t - x[j]) / (x[i] - x[j]) for j in S if j != i)
                        for A, t in zip(a, x)
                    )
                    for i in S
                ]
                fail = next(
                    t
                    for t in range(8)
                    if sum(A * r**t for A, r in zip(a, x))
                    != sum(W * x[i] ** t for W, i in zip(w, S))
                )
                nu = next(j for j in range(len(x)) if moment(x, a, S, j))
                self.assertEqual(fail, k + nu)
