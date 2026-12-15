import math
import unittest
from calculations.model import Leg, runtime_minutes, stability_margin


class Geometry(unittest.TestCase):
    def test_round_trip(self):
        leg = Leg()
        for roll in (-30, -10, 0, 30):
            for hip in (-10, 20, 50):
                for knee in (15, 55, 85):
                    angles = tuple(map(math.radians, (roll, hip, knee)))
                    result = leg.inverse(*leg.forward(*angles))
                    for left, right in zip(angles, result):
                        self.assertAlmostEqual(left, right)

    def test_zero(self):
        self.assertEqual(Leg().forward(0, 0, 0), (0., .035, -.18))

    def test_invalid(self):
        for xyz in [(0, 0, 0), (0, .035, -.18), (1, .035, -.1),
                    (0, math.nan, -.1), (0, -.15, -.01)]:
            with self.assertRaises(ValueError):
                Leg().inverse(*xyz)

    def test_support(self):
        polygon = [(-.12,-.09),(.12,-.09),(.12,.09),(-.12,.09)]
        self.assertAlmostEqual(stability_margin(polygon,(0,0)), .09)
        self.assertAlmostEqual(stability_margin(polygon[:3],(0,0)), 0)
        self.assertLess(stability_margin(polygon,(.15,0)), 0)

    def test_energy(self):
        self.assertAlmostEqual(runtime_minutes(.6)*48.2/.88/60, 26.64)
