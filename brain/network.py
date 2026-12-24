from pathlib import Path
import numpy as np

data = np.load(Path(__file__).parent / "brain_data.npz")
grid = data["grid"]

# we normalize here because before, the left giant fiber had 6424 synapses while the right had 4800. now both sides add up to = 1.0
totals = grid.sum(axis=0)
grid = grid / totals
sides = data["sides"]

def get_pours(left_loom, right_loom):
    inputs = np.where(sides == "L", left_loom, right_loom)
    pours = inputs @ grid
    return pours

class Brain:
    def __init__(self):
        self.levels = np.zeros(2)

    def step(self, left_loom, right_loom):
        pours = get_pours(left_loom, right_loom)
        self.levels = 0.8 * self.levels + pours
        fired = self.levels >= 1
        self.levels[fired] = 0
        return fired

if __name__ == "__main__":
    print(get_pours(1, 0))
    print(get_pours(0, 1))
    print(get_pours(0, 0))
    brain = Brain()
    for i in range(8):
        print(i + 1, brain.step(0.4, 0), brain.levels)