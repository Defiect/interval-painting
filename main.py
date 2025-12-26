# Inspired by https://www.reddit.com/r/mathriddles/comments/1pvud7z/your_greatn_grandchildren_is_almost_surely/

import random
from concurrent.futures import ProcessPoolExecutor
from statistics import mean

# S is the SymPy singleton registry. S.Reals is the set of all Real numbers.
import sympy
from sympy import EmptySet, Interval, N, S, Union


class ExactCanvas:
    def __init__(self):
        # We work on [0, 1]
        self.bounds = Interval(0, 1)

        # Layers: dictionary mapping 'color' -> SymPy Set object
        self.layers = {}

    def get_random_cut(self):
        """
        Samples a random float in [0, 1] and converts it immediately
        to an EXACT SymPy Rational to prevent floating point drift later.
        """
        # random.random() gives a float.
        # sympy.Rational() converts that float to its exact fractional representation.
        # e.g., 0.5 -> 1/2
        r = random.uniform(0, 1)
        return sympy.Rational(r)

    def paint(self, color, interval):
        """
        Paints 'color' onto the 'interval'.
        1. Adds interval to 'color'
        2. Subtracts interval from all other colors (Overwrite logic)
        """
        # Ensure we only care about the part of the interval inside [0, 1]
        paint_region = interval.intersect(self.bounds)

        if paint_region == EmptySet:
            return

        # 1. Add to target color
        current_set = self.layers.get(color, EmptySet)
        self.layers[color] = Union(current_set, paint_region)

        # 2. Overwrite: Remove this region from all other existing layers
        # Note: Subtracting a closed interval from a closed interval
        # results in Open or Half-Open intervals. SymPy handles this natively.
        for other_color in list(self.layers.keys()):
            if other_color != color:
                self.layers[other_color] = self.layers[other_color] - paint_region

                # Cleanup: If a color is completely wiped out, remove the key
                if self.layers[other_color] == EmptySet:
                    del self.layers[other_color]

    def check_full_coverage(self, color):
        if color not in self.layers:
            return False
        # Check if the set for 'color' is exactly [0, 1]
        return self.layers[color] == self.bounds


def run_painting_task(_=None):
    canvas = ExactCanvas()
    n = 0
    canvas.paint("white", Interval(0, 1))

    while canvas.check_full_coverage("black") is not True:
        x = canvas.get_random_cut()

        # print(f"Sampled x (Rational): {x}")
        # print(f"Sampled x (Float approximation): {N(x)}")

        if random.choice([True, False]):
            canvas.paint("black", Interval(0, x))
        else:
            canvas.paint("black", Interval(x, 1))

        n = n + 1

    # print(f"Final value of n: {n}")
    return n


if __name__ == "__main__":
    num_trials = 10000
    num_workers = 12  # Use 12 workers for your 12 cores

    # Use ProcessPoolExecutor for CPU-bound parallel tasks
    with ProcessPoolExecutor(max_workers=num_workers) as executor:
        results_list = list(executor.map(run_painting_task, range(num_trials)))

    print(
        f"Average number of painting iterations over {num_trials} trials: {mean(results_list)}"
    )


# # 1. Sample our "x"
# x = canvas.get_random_cut()
# print(f"Sampled x (Rational): {x}")
# print(f"Sampled x (Float approximation): {N(x)}")


# # 2. Paint [0, x] Red
# print("\n--- Painting Red [0, x] ---")

# canvas.paint("red", Interval(0, x))

# print(f"Red coverage: {canvas.layers.get('red')}")

# # 3. Paint [x, 1] Blue (Adjacent, touching at x)
# print("\n--- Painting Blue [x, 1] ---")

# canvas.paint("blue", Interval(x, 1))

# print(f"Blue coverage: {canvas.layers.get('blue')}")

# # 4. Critical Logic Check: Paint Red over the Blue part?
# # Let's say we sample a new y > x and paint [x, y] Red.
# # This tests if the library correctly merges the old Red [0, x] with new Red [x, y]
# y = x + sympy.Rational(0.9)
# if y > 1:
#     y = 1

# print(f"\n--- Overpainting Red [x, {y}] ---")

# canvas.paint("red", Interval(x, y))

# # Expected:
# # Red should now be [0, y] (Merged perfectly at x)
# # Blue should have lost [x, y] and become (y, 1]
# print(f"Red coverage:  {canvas.layers.get('red')}")
# print(f"Blue coverage: {canvas.layers.get('blue')}")

# # 5. Check if Red covers the whole canvas
# print(f"\nIs Red covering [0, 1]? {canvas.check_full_coverage('red')}")
