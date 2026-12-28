# @Author: Ibrahim Bashir
# @Date: 28 December 2026
# @Version: 1.0.0
# fit.py - which force law explains the noisy positions better?

# NumPy for arithmetic on whole lists of numbers.
import numpy as np

# least_squares adjusts some numbers until the predictions are as close as possible
# to the measurements.
from scipy.optimize import least_squares

# Our own physics file.
import orbit

# The two candidate laws. The first one is the truth: it makes the data.
TRUE_P = 2.0
RIVAL_P = 2.02

# What each law is allowed to adjust while trying to match the data.
NOTHING = "Nothing (start and strength known)"
START_ONLY = "Starting position and speed"
START_AND_STRENGTH = "Start, speed and pull strength"
MODES = [NOTHING, START_ONLY, START_AND_STRENGTH]

# How much better one law must score before we say the data "prefer" it.
# The score is explained in the tutorial. 9 is a demanding, common-sense bar.
CLEAR_MARGIN = 9.0


# Turn the chosen mode into the list of numbers that the fit may change.
def first_guess(mode):
    if mode == START_ONLY:
        return list(orbit.START)
    if mode == START_AND_STRENGTH:
        return list(orbit.START) + [orbit.STRENGTH]
    return []


# Predict the positions under law p, using the adjustable numbers.
def predict(p, numbers, orbits):
    # Take the adjusted start if there is one, otherwise the true start.
    start = numbers[:4] if len(numbers) >= 4 else orbit.START
    # The fifth number, if present, is the pull strength.
    strength = numbers[4] if len(numbers) == 5 else orbit.STRENGTH
    return orbit.simulate(p, start, strength, orbits)


# Fit one law to the data. Returns the leftover error and the best numbers.
def fit_law(p, data, orbits, guess):
    # "Residuals" are the gaps between prediction and measurement.
    def residuals(numbers):
        return (predict(p, numbers, orbits) - data).ravel()

    # With nothing to adjust, there is nothing to search for.
    if not guess:
        gaps = residuals([])
        return float(np.sum(gaps ** 2)), []

    # Search for the numbers that make the squared gaps as small as possible.
    result = least_squares(residuals, guess, x_scale="jac")
    return float(np.sum(result.fun ** 2)), list(result.x)


# Run one experiment: make noisy data, then fit both laws to longer and longer records.
def run_trial(noise, max_orbits, mode, seed, progress=None):
    # Return one score per record length. Positive means the true law wins.
    # Make the "observations" once, for the longest record.
    clean = orbit.simulate(TRUE_P, orbit.START, orbit.STRENGTH, max_orbits)
    data = orbit.add_noise(clean, noise, seed)

    # Each law starts its search from the textbook values.
    guesses = {TRUE_P: first_guess(mode), RIVAL_P: first_guess(mode)}
    scores = []

    # Look at 1 orbit of data, then 2, then 3, and so on.
    for orbits in range(1, max_orbits + 1):
        part = data[: orbits * orbit.SAMPLES_PER_ORBIT]
        errors = {}
        # Fit both laws to the same data.
        for p in (TRUE_P, RIVAL_P):
            # Starting from the previous answer stops the search getting lost.
            errors[p], guesses[p] = fit_law(p, part, orbits, guesses[p])
        # Difference of the leftover errors, measured in units of the noise.
        scores.append((errors[RIVAL_P] - errors[TRUE_P]) / noise ** 2)
        # Tell the window how far we have got.
        if progress:
            progress(orbits)
    return scores


# Find the first record length from which the true law stays clearly ahead.
def orbits_needed(all_scores):
    # all_scores holds one list of scores per trial. Returns None if never reached.
    # For each length, take the weakest trial: every trial has to be convinced.
    weakest = np.min(np.array(all_scores), axis=0)
    needed = None
    # Walk backwards from the longest record while the lead stays clear.
    for index in range(len(weakest) - 1, -1, -1):
        if weakest[index] <= CLEAR_MARGIN:
            break
        needed = index + 1
    return needed
