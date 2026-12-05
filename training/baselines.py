"""Two policies for comparing learning algorithms on the same courses."""

import math

import numpy as np


class RandomPolicy:
    def __init__(self, action_count: int):
        self.action_count = action_count

    def reset(self, seed: int) -> None:
        self.rng = np.random.default_rng(seed)

    def act(self, observation: np.ndarray) -> int:
        return int(self.rng.integers(self.action_count))


class SteeringPolicy:
    def reset(self, seed: int) -> None:
        pass

    def act(self, observation: np.ndarray) -> int:
        sine, cosine, _, speed, turn_rate, _, _ = observation
        error = math.atan2(sine, cosine)
        correction = error - 0.2 * turn_rate
        steering = 1
        if correction < -0.10:
            steering = 0
        elif correction > 0.10:
            steering = 2

        throttle = 2 if abs(error) < 0.6 or speed < 0.25 else 0
        return 3 * throttle + steering
