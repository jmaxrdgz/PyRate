"""The policy and method contracts used by the training CLI."""

import importlib
from pathlib import Path
from typing import Protocol

import gymnasium as gym
import numpy as np


class Policy(Protocol):
    def reset(self, seed: int) -> None:
        """Reset episode-specific state, including any policy RNG."""

    def act(self, observation: np.ndarray) -> int:
        """Return one action in the environment's action space."""


class Method(Protocol):
    def train(self, env: gym.Env, *, steps: int, seed: int, checkpoint: Path) -> None:
        """Train a policy and write a checkpoint that load() can read."""

    def load(self, checkpoint: Path) -> Policy:
        """Load a policy for evaluation."""


def load_method(name: str) -> Method:
    module = importlib.import_module("training.ppo" if name == "ppo" else name)
    for attribute in ("train", "load"):
        if not callable(getattr(module, attribute, None)):
            raise ValueError(f"Training method {name!r} must export {attribute}().")
    return module
