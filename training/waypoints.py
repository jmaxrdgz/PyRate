"""A single PyRate ship navigates a seeded course."""

import math

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from pyrate.engine.entities.ship import Ship
from pyrate.settings import FPS, SCREEN_HEIGHT, SCREEN_WIDTH


class WaypointEnv(gym.Env[np.ndarray, int]):
    """Navigate checkpoints with the original ship dynamics at a fixed tick rate."""

    metadata = {"render_modes": []}
    target_radius = 35
    target_margin = 100
    min_leg_distance = 200
    action_repeat = 8

    def __init__(self, waypoint_count: int = 3, max_steps: int = 480):
        if waypoint_count < 1 or max_steps < 1:
            raise ValueError("waypoint_count and max_steps must be positive")
        self.waypoint_count = waypoint_count
        self.max_steps = max_steps
        self.action_space = spaces.Discrete(9)
        self.observation_space = spaces.Box(
            low=np.array([-1, -1, 0, 0, -1, 0, 0], dtype=np.float32),
            high=1.0,
            dtype=np.float32,
        )
        self.ship = None
        self._done = True

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        position = self._sample_point()
        self.ship = Ship(*position, angle=float(self.np_random.uniform(-180, 180)))
        self.targets = []
        for _ in range(self.waypoint_count):
            target = self._sample_point()
            while math.dist(position, target) < self.min_leg_distance:
                target = self._sample_point()
            self.targets.append(target)
            position = target

        self.reached = 0
        self.steps = 0
        self.ticks = 0
        self._done = False
        return self._observation(), self._info()

    def step(self, action):
        if self._done:
            raise gym.error.ResetNeeded("Call reset() before starting another episode.")
        if not self.action_space.contains(action):
            raise ValueError(f"Expected a discrete action from 0 to 8, got {action!r}")

        ship = self.ship
        throttle, steering = divmod(int(action), 3)
        change_speed = (ship.decelerate, None, ship.accelerate)[throttle]
        change_heading = (ship.turn_left, None, ship.turn_right)[steering]

        target = self.targets[self.reached]
        start_distance = math.dist((ship.x, ship.y), target)
        for _ in range(self.action_repeat):
            if change_speed is not None:
                change_speed()
            if change_heading is not None:
                change_heading()
            ship.update()
            self.ticks += 1
            distance = math.dist((ship.x, ship.y), target)
            if distance <= self.target_radius:
                self.reached += 1
                break

        reward = (start_distance - distance) / 100 - 0.01
        if distance <= self.target_radius:
            reward += 1.0

        self.steps += 1
        terminated = self.reached == self.waypoint_count
        truncated = self.steps >= self.max_steps and not terminated
        self._done = terminated or truncated
        return self._observation(), float(reward), terminated, truncated, self._info()

    def _sample_point(self):
        margin = self.target_margin
        return (
            float(self.np_random.uniform(margin, SCREEN_WIDTH - margin)),
            float(self.np_random.uniform(margin, SCREEN_HEIGHT - margin)),
        )

    def _observation(self):
        ship = self.ship
        if self.reached == self.waypoint_count:
            sine, cosine, distance = 0.0, 1.0, 0.0
        else:
            target_x, target_y = self.targets[self.reached]
            dx, dy = target_x - ship.x, target_y - ship.y
            bearing = math.atan2(dy, dx) - math.radians(ship.angle)
            sine, cosine = math.sin(bearing), math.cos(bearing)
            distance = math.hypot(dx, dy) / math.hypot(SCREEN_WIDTH, SCREEN_HEIGHT)

        return np.array(
            [
                sine, cosine, distance,
                ship.speed / ship.max_speed,
                ship.rotation_velocity / ship.rotation_max_speed,
                ship.x / SCREEN_WIDTH, ship.y / SCREEN_HEIGHT,
            ],
            dtype=np.float32,
        )

    def _info(self):
        return {
            "waypoints_reached": self.reached,
            "course_complete": self.reached == self.waypoint_count,
            "simulation_seconds": self.ticks / FPS,
        }
