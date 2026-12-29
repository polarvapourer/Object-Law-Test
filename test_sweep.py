# @Author: Ibrahim Bashir
# @Date: 29 December 2026
# @Version: 1.1.0
# test_sweep.py - checks for the extension. Run: python -m unittest

import unittest

import explore
import fit
import orbit
import sweep


class SweepChecks(unittest.TestCase):
    # Eccentricity 0.19 gives the orbit used in the first version.
    def test_old_orbit_is_recovered(self):
        start = sweep.start_for(0.19)
        self.assertAlmostEqual(start[0], 1.0, places=6)
        self.assertAlmostEqual(start[3], 0.9, places=6)

    # A circle with unknown strength cannot tell the laws apart.
    def test_circle_hides_the_difference(self):
        value = sweep.score(0.0, 0.01, 20, 4, fit.START_AND_STRENGTH, seed=1)
        self.assertLess(abs(value), fit.CLEAR_MARGIN)

    # A stretched orbit can, even with unknown strength.
    def test_oval_reveals_the_difference(self):
        value = sweep.score(0.4, 0.01, 20, 4, fit.START_AND_STRENGTH, seed=1)
        self.assertGreater(value, fit.CLEAR_MARGIN)

    # The halving list ends at the length asked for.
    def test_record_lengths(self):
        self.assertEqual(sweep.record_lengths(8), [1, 2, 4, 8])
        self.assertEqual(sweep.record_lengths(1), [1])

    # Bad typing is refused.
    def test_bad_settings(self):
        with self.assertRaises(ValueError):
            explore.read_settings("0.9", "0.03", "40", "8", "3")


if __name__ == "__main__":
    unittest.main()
