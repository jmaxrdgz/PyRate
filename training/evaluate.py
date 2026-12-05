"""Evaluate any policy on a repeatable set of courses."""

from statistics import mean, median
from typing import Iterable

from training.methods import Policy
from training.waypoints import WaypointEnv


def evaluate(env: WaypointEnv, policy: Policy, seeds: Iterable[int]) -> dict:
    course_seeds = list(seeds)
    if not course_seeds:
        raise ValueError("Provide at least one evaluation seed.")

    returns = []
    waypoints = []
    finish_times = []
    for seed in course_seeds:
        observation, _ = env.reset(seed=seed)
        policy.reset(seed)
        terminated = truncated = False
        total_reward = 0.0
        while not (terminated or truncated):
            action = policy.act(observation)
            observation, reward, terminated, truncated, info = env.step(action)
            total_reward += reward
        if info["course_complete"]:
            finish_times.append(info["simulation_seconds"])
        returns.append(total_reward)
        waypoints.append(info["waypoints_reached"])

    return {
        "course_seeds": course_seeds,
        "episodes": len(course_seeds),
        "completion_rate": len(finish_times) / len(course_seeds),
        "median_finish_seconds": median(finish_times) if finish_times else None,
        "mean_waypoints_reached": mean(waypoints),
        "mean_return": mean(returns),
    }
