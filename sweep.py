# @Author: Ibrahim Bashir
# @Date: 29 December 2026
# @Version: 1.1.0
# sweep.py - how do orbit shape, noise and sampling change what the data can tell us?

# math gives us square roots and "round up".
import math

# NumPy for arithmetic on whole lists of numbers.
import numpy as np

# least_squares adjusts numbers until predictions are close to measurements.
from scipy.optimize import least_squares

# Our own files from the first version.
import fit
import orbit

# The computer takes at least this many small steps in every orbit. A stretched
# orbit moves very fast near the star, so it needs more steps than before.
STEPS_PER_ORBIT = 1600

# The things we can vary, each with the values we will try.
SWEEPS = {
    "Eccentricity (orbit shape)": ("eccentricity", [0.0, 0.05, 0.1, 0.19, 0.4, 0.6]),
    "Noise in each position": ("noise", [0.01, 0.03, 0.1, 0.3]),
    "Positions recorded per orbit": ("samples", [10, 20, 40, 80]),
}


# The starting point for an orbit of a chosen shape.
# Eccentricity 0 is a circle. Closer to 1 is a longer, thinner oval.
# Every shape has the same average size, so one orbit takes the same time.
def start_for(eccentricity):
    # Start at the point farthest from the star.
    distance = orbit.ORBIT_SIZE * (1.0 + eccentricity)
    # The speed that ordinary gravity (p = 2) needs at that point for this shape.
    speed = math.sqrt((1.0 - eccentricity) / distance)
    return [distance, 0.0, 0.0, speed]


# Predict positions under law p. "numbers" holds whatever the fit is allowed to change.
def predict(p, numbers, start, samples, orbits):
    # Use the adjusted start and strength if present, otherwise the true ones.
    used_start = numbers[:4] if len(numbers) >= 4 else start
    strength = numbers[4] if len(numbers) == 5 else orbit.STRENGTH
    # Enough small steps between two recorded positions to stay accurate.
    steps = math.ceil(STEPS_PER_ORBIT / samples)
    return orbit.simulate(p, used_start, strength, orbits, samples, steps)


# Which numbers may the fit change, and what are they before it starts?
def first_guess(mode, start):
    if mode == fit.START_ONLY:
        return list(start)
    if mode == fit.START_AND_STRENGTH:
        return list(start) + [orbit.STRENGTH]
    return []


# The lengths of record to fit in turn, for example 1, 2, 4, 8 orbits.
def record_lengths(orbits):
    lengths = [orbits]
    # Keep halving until we reach one orbit.
    while lengths[0] > 1:
        lengths.insert(0, (lengths[0] + 1) // 2)
    return lengths


# The score for one set of noisy data. Positive means p = 2 explains it better.
def score(eccentricity, noise, samples, orbits, mode, seed):
    # Make the "observations" with the true law, then add noise.
    start = start_for(eccentricity)
    clean = predict(fit.TRUE_P, [], start, samples, orbits)
    data = orbit.add_noise(clean, noise, seed)

    errors = {}
    for p in (fit.TRUE_P, fit.RIVAL_P):
        numbers = first_guess(mode, start)
        # Fit a short record first, then longer ones. Each search starts from the
        # previous answer, which stops it getting lost on long records.
        for length in record_lengths(orbits):
            part = data[: length * samples]

            # The gaps between prediction and measurement.
            def gaps(values):
                return (predict(p, values, start, samples, length) - part).ravel()

            # Only search if there is something to adjust.
            if numbers:
                numbers = list(least_squares(gaps, numbers, x_scale="jac").x)
        # The leftover error on the longest record.
        errors[p] = float(np.sum(gaps(numbers) ** 2))
    return (errors[fit.RIVAL_P] - errors[fit.TRUE_P]) / noise ** 2


# Try every value of one setting, with every choice of what may be adjusted.
def run_sweep(name, settings, orbits, trials, progress=None):
    # Return one row per value: (value, [middle score for each of the three choices]).
    key, values = SWEEPS[name]
    rows = []
    for value in values:
        # Copy the fixed settings and replace the one we are varying.
        chosen = dict(settings)
        chosen[key] = value
        middles = []
        for mode in fit.MODES:
            # Tell the window what we are doing.
            if progress:
                progress(f"Trying {key} = {value}: {mode}")
            results = [score(chosen["eccentricity"], chosen["noise"], chosen["samples"],
                             orbits, mode, seed) for seed in range(trials)]
            # The median is the middle result, so one lucky run cannot mislead us.
            middles.append(float(np.median(results)))
        rows.append((value, middles))
    return rows
