import unittest
from reconstructed.bench import circuits,differential,active,hidden
class Tests(unittest.TestCase):
    def test_circuits(self): self.assertEqual(circuits()['total_gates'],579)
    def test_differential(self): self.assertLessEqual(differential()['queries'],128)
    def test_active(self): self.assertEqual(active()['max_queries'],3)
    def test_hidden(self): self.assertLess(hidden()['test_rmse'],1e-10)
