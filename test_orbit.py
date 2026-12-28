# @Author: Ibrahim Bashir
# @Date: 28 December 2026
# @Version: 1.0.0
# test_orbit.py - quick checks that the program behaves. Run: python -m unittest

# unittest is Python's built-in testing tool.
import unittest

import numpy as np

import app
import fit
import orbit


class Checks(unittest.TestCase):
    # Under ordinary gravity the planet must return to its start after one orbit.
    def test_orbit_closes(self):
        points = orbit.simulate(2.0, orbit.START, 1.0, 1)
        np.testing.assert_allclose(points[-1], [1.0, 0.0], atol=0.001)

    # The gap between the two laws grows: about 5.6% after 1 orbit, 27.9% after 5.
    def test_laws_drift_apart(self):
        a = orbit.simulate(2.0, orbit.START, 1.0, 5)
        b = orbit.simulate(2.02, orbit.START, 1.0, 5)
        gaps = np.linalg.norm(a - b, axis=1) / orbit.ORBIT_SIZE
        self.assertAlmostEqual(gaps[orbit.SAMPLES_PER_ORBIT - 1], 0.056, places=2)
        self.assertAlmostEqual(gaps[-1], 0.279, places=2)

    # With a long enough record the true law wins, even when the start is refitted.
    def test_true_law_wins(self):
        scores = fit.run_trial(0.01, 8, fit.START_ONLY, seed=1)
        self.assertGreater(scores[-1], fit.CLEAR_MARGIN)

    # "Needed" means the lead stays clear from then on, in every trial.
    def test_orbits_needed(self):
        self.assertEqual(fit.orbits_needed([[20, 1, 20, 30], [20, 20, 20, 30]]), 3)
        self.assertIsNone(fit.orbits_needed([[20, 1]]))

    # Bad typing is refused.
    def test_bad_settings(self):
        for bad in (("abc", "5", "5"), ("0.01", "999", "5"), ("0.01", "5", "0")):
            with self.assertRaises(ValueError):
                app.read_settings(*bad)


if __name__ == "__main__":
    unittest.main()
