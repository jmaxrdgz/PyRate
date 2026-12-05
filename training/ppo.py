"""Stable-Baselines3 PPO adapter."""

from pathlib import Path

import gymnasium as gym
import numpy as np
from stable_baselines3 import PPO


class PPOPolicy:
    def __init__(self, model: PPO):
        self.model = model

    def reset(self, seed: int) -> None:
        pass

    def act(self, observation: np.ndarray) -> int:
        action, _ = self.model.predict(observation, deterministic=True)
        return int(action.item())


def train(env: gym.Env, *, steps: int, seed: int, checkpoint: Path) -> None:
    if checkpoint.suffix != ".zip":
        raise ValueError("Use a .zip checkpoint path with PPO.")
    model = PPO("MlpPolicy", env, n_steps=512, seed=seed, device="cpu")
    model.learn(total_timesteps=steps)
    model.save(checkpoint)


def load(checkpoint: Path) -> PPOPolicy:
    return PPOPolicy(PPO.load(checkpoint, device="cpu"))
