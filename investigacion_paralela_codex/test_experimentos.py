"""Independent small checks of known exact decision trees and identifiability."""
import unittest
from fractions import Fraction
from itertools import product
from experimento_decisiones import solve
from experimento_intervenciones import outcome


class Experimentos(unittest.TestCase):
    def test_irrelevant_bit_can_fool_pair_count(self):
        worlds = list(product((0, 1), repeat=3))
        labels = tuple(w[1] ^ w[2] for w in worlds)
        optimal, pair_rule = solve(worlds, labels)
        self.assertEqual(optimal, (Fraction(2), 1))
        self.assertEqual(pair_rule, (Fraction(3), 0))

    def test_single_or(self):
        worlds = list(product((0, 1), repeat=2))
        labels = tuple(int(any(w)) for w in worlds)
        self.assertEqual(solve(worlds, labels)[0][0], Fraction(3, 2))

    def test_intervention(self):
        self.assertTrue(all(outcome(0, x, 0) == outcome(1, x, 0) for x in (0, 1)))
        self.assertTrue(all(outcome(0, x, 1) != outcome(1, x, 1) for x in (0, 1)))


if __name__ == '__main__':
    unittest.main()
