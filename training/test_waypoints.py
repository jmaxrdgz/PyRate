import unittest

import gymnasium as gym
import numpy as np
from gymnasium.utils.env_checker import check_env

from training.baselines import SteeringPolicy
from training.evaluate import evaluate
from training.waypoints import WaypointEnv


class WaypointEnvTests(unittest.TestCase):
    def test_gymnasium_contract(self):
        check_env(WaypointEnv(), skip_render_check=True)

    def test_seed_replays_the_same_course_and_actions(self):
        left = WaypointEnv()
        right = WaypointEnv()
        np.testing.assert_array_equal(left.reset(seed=42)[0], right.reset(seed=42)[0])
        self.assertEqual(left.targets, right.targets)
        for action in (7, 6, 8, 4, 1) * 10:
            left_step = left.step(action)
            right_step = right.step(action)
            np.testing.assert_array_equal(left_step[0], right_step[0])
            self.assertEqual(left_step[1:], right_step[1:])
        self.assertNotEqual(left.targets, self._course_with_seed(43))

    def test_timeout_truncates_and_requires_reset(self):
        env = WaypointEnv(max_steps=1)
        env.reset(seed=42)
        _, _, terminated, truncated, info = env.step(4)
        self.assertFalse(terminated)
        self.assertTrue(truncated)
        self.assertFalse(info["course_complete"])
        self.assertEqual(info["waypoints_reached"], 0)
        with self.assertRaises(gym.error.ResetNeeded):
            env.step(4)

    def test_steering_completes_seeded_courses(self):
        result = evaluate(WaypointEnv(), SteeringPolicy(), [10000, 10001, 10002])
        self.assertEqual(result["completion_rate"], 1.0)
        self.assertEqual(result["mean_waypoints_reached"], 3)
        self.assertGreater(result["median_finish_seconds"], 0)

    @staticmethod
    def _course_with_seed(seed):
        env = WaypointEnv()
        env.reset(seed=seed)
        return env.targets


if __name__ == "__main__":
    unittest.main()
