# @Author: Ibrahim Bashir
# @Date: 28 December 2026
# @Version: 1.0.0
# orbit.py - the physics: where is the planet at each moment?

# math gives us pi and other everyday maths.
import math

# NumPy holds long lists of numbers and does arithmetic on all of them at once.
import numpy as np

# The planet starts 1 unit to the right of the star, moving straight up at speed 0.9.
# The four numbers are: x position, y position, x velocity, y velocity.
START = [1.0, 0.0, 0.0, 0.9]

# The "strength" of the star's pull. 1.0 keeps the numbers simple.
STRENGTH = 1.0

# The length of one trip round the star under ordinary gravity (p = 2).
# The first line finds the average size of the orbit, the second uses Kepler's rule.
ORBIT_SIZE = 1.0 / (2.0 - START[3] ** 2)
PERIOD = 2.0 * math.pi * ORBIT_SIZE ** 1.5

# We record the position 40 times per orbit, like 40 photographs.
SAMPLES_PER_ORBIT = 40

# Between two photographs the computer takes 10 small steps, to stay accurate.
STEPS_PER_SAMPLE = 10


# This function moves the planet forward in time and records where it was.
def simulate(p, start, strength, orbits,
             samples=SAMPLES_PER_ORBIT, steps=STEPS_PER_SAMPLE):
    # Return an array with one (x, y) row for every photograph.
    # Unpack the four starting numbers into four names.
    x, y, vx, vy = (float(value) for value in start)
    strength = float(strength)
    # The length of one small step in time.
    step = PERIOD / (samples * steps)
    # The pull per unit of x or y is strength / distance^(p + 1).
    # Using the squared distance saves taking a square root, so we halve the power.
    power = -(p + 1.0) / 2.0

    # Work out the pull at the starting point.
    pull = strength * (x * x + y * y) ** power
    points = []

    # Repeat for every photograph we want.
    for _ in range(int(orbits * samples)):
        # Take the small steps that lead up to the next photograph.
        for _ in range(steps):
            # "Leapfrog" method: push the speed half a step towards the star,
            vx -= 0.5 * step * pull * x
            vy -= 0.5 * step * pull * y
            # move a full step at that speed,
            x += step * vx
            y += step * vy
            # work out the pull at the new place,
            pull = strength * (x * x + y * y) ** power
            # then push the speed the other half step.
            vx -= 0.5 * step * pull * x
            vy -= 0.5 * step * pull * y
        # Take the photograph.
        points.append((x, y))

    # Hand the positions back as a table with two columns.
    return np.array(points)


# Real measurements are never perfect, so we jiggle each position a little.
def add_noise(points, noise, seed):
    # Add random errors of typical size "noise". The same seed gives the same errors.
    random = np.random.default_rng(seed)
    return points + random.normal(0.0, noise, size=points.shape)
