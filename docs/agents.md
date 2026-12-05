# Example agent

The [dummy agent](../tests/dummy_agent.py) is a runnable example client. It reads ship status and contacts from the HTTP API, then picks a command with a mix of simple rules and randomness. Follow the [quick start](quickstart.md#run-the-api-and-example-agent) to watch it in the game.

## Write an agent

1. Copy the example with `cp tests/dummy_agent.py tests/my_agent.py`.
2. Set `API_URL` and `PLAYER_ID` in the copy to select the server and ship.
3. Replace `dummy_decision()` with your own decision logic. Return an action and side, or `(None, None)` to skip a command. Keep the existing request helpers to read observations and send actions.
4. Open one video stream and run `python tests/my_agent.py` from the repository root. See the [API reference](api.md) for endpoint details.

## Reinforcement learning follow-up

A first PPO experiment could use a single ship and a waypoint course. The simulation currently advances with rendering, so a training environment would first need an in-process fixed-step loop and a seeded reset. A [Gymnasium environment](https://gymnasium.farama.org/api/env/) can expose the ship's speed and relative waypoint bearing and distance.

Compare a [PPO policy](https://stable-baselines3.readthedocs.io/en/stable/modules/ppo.html) with random inputs and a simple steering rule on held-out courses. Report waypoint completion rate and median time to finish, then render the same course side by side for each policy.
