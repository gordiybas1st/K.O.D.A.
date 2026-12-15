import unittest
from calculations.model import Leg
from calculations.load_cases import jacobian


class Loads(unittest.TestCase):
    def test_jacobian_by_independent_differences(self):
        leg = Leg()
        q = [.2, -.15, 1.2]
        matrix = jacobian(q, leg)
        epsilon = 1e-6
        for axis in range(3):
            lower, upper = q.copy(), q.copy()
            lower[axis] -= epsilon
            upper[axis] += epsilon
            for i,(l,u) in enumerate(zip(leg.forward(*lower),leg.forward(*upper))):
                self.assertAlmostEqual(matrix[i][axis], (u-l)/(2*epsilon), places=8)
