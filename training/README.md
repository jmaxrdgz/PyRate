# PyRate training gym

Train one ship to navigate three waypoints using the same movement physics as PyRate. The environment steps in-process and runs headlessly. It imports the ship physics directly and has no Pygame, server, or game asset dependency.

## Train and compare

Run these commands from the repository root in an activated Python environment.

```sh
python -m pip install -r training/requirements-ppo.txt
python -m training train --steps 50000
python -m training evaluate --method ppo
python -m training evaluate --method steering
python -m training evaluate --method random
```

The commands evaluate all policies on courses seeded from 10000 to 10029 by default. Change the range with `--seed` and `--episodes` and keep those flags consistent across policies. Use fresh ranges when making comparisons after tuning. Evaluation prints JSON with the seed list, completion rate, median simulated finish time among completions, mean waypoints reached, and mean return.

PPO trains on CPU in 512-step rollouts, rounding the requested budget up to a full rollout. The default checkpoint is `training/runs/ppo.zip`. Use `--checkpoint training/runs/experiment.zip` on both commands to store and evaluate a separate run. Retraining to the same path replaces the checkpoint. For only the environment, random, and steering methods, install `training/requirements.txt` and skip the PPO installation.

## Environment contract

Use the standard [Gymnasium API](https://gymnasium.farama.org/api/env/) from any trainer.

```python
from training import WaypointEnv

env = WaypointEnv()
observation, info = env.reset(seed=42)
try:
    while True:
        action = env.action_space.sample()
        observation, reward, terminated, truncated, info = env.step(action)
        if terminated or truncated:
            break
finally:
    env.close()
```

The observation is a seven-element `float32` vector in this order.

1. Sine of the current waypoint's relative bearing.
2. Cosine of the relative bearing.
3. Distance to the waypoint divided by the arena diagonal.
4. Speed divided by the ship's maximum speed.
5. Turn rate divided by the ship's maximum turn rate.
6. Horizontal position divided by arena width.
7. Vertical position divided by arena height.

The action is an integer from 0 to 8. Encode it as `3 * throttle + steering`, where throttle is brake, coast, or accelerate and steering is left, straight, or right, in that order. For example, 4 coasts with no new steering input and 7 accelerates without steering. Inertia still applies.

Each decision advances up to eight 60 Hz simulation ticks and stops early at a waypoint. Each step rewards the reduction in distance to the active waypoint, divided by 100, pays one point for reaching it, and subtracts 0.01 for taking the step. Completing the course terminates the episode. Reaching the 480-decision limit first truncates it. The `info` dictionary reports waypoints reached, course completion, and simulation seconds.

## Add a training method

The [environment](waypoints.py) works with any trainer that supports its spaces. To use the shared CLI, put the following two functions in an importable Python module such as `my_method.py`.

- `train(env, *, steps, seed, checkpoint)` trains on the supplied Gymnasium environment and writes to the supplied `Path`.
- `load(checkpoint)` returns a policy with `reset(seed)` and `act(observation) -> int`. Use `reset` to clear recurrent state or seed a stochastic policy. A stateless deterministic policy can leave it empty.

```sh
python -m training train --method my_method --checkpoint training/runs/my_method.bin
python -m training evaluate --method my_method --checkpoint training/runs/my_method.bin
```

Use [the PPO adapter](ppo.py) as a working example or [the baselines](baselines.py) for the minimal policy interface. A trainer with incompatible action spaces can wrap the environment inside its adapter and convert predictions back to the nine discrete actions for evaluation.
