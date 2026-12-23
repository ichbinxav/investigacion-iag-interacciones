"""Independent small checks of known exact decision trees and identifiability."""
import unittest
from fractions import Fraction
from itertools import product
from experimento_decisiones import solve, product_weight
from experimento_intervenciones import outcome
from banco_lenguaje_insuficiente import episode, QUERIES, TRUTHS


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

    def test_asymmetric_or_counterexample(self):
        worlds = list(product((0, 1), repeat=4))
        prior = (Fraction(1, 8), Fraction(1, 8), Fraction(1, 2), Fraction(7, 8))
        weights = tuple(product_weight(w, prior) for w in worlds)
        edges = ((0, 1), (0, 3), (0, 2, 3))
        labels = tuple(tuple(int(any(w[i] for i in edge)) for edge in edges) for w in worlds)
        exact, pair_rule = solve(worlds, labels, weights=weights)
        self.assertEqual(exact[0], Fraction(183, 64))
        self.assertEqual(pair_rule[0], Fraction(31, 8))

    def test_outside_catalogue_needs_intervention(self):
        passive = tuple(q for q in QUERIES if q[1] == 0)
        for name in ('xor', 'and_'):
            self.assertEqual(episode(TRUTHS[name], passive)['status'], 'compatible')
            self.assertEqual(episode(TRUTHS[name], QUERIES)['status'], 'outside')


if __name__ == '__main__':
    unittest.main()
