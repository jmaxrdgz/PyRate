# Quick start

## Install

From a terminal, clone PyRate and create a virtual environment. The original Conda environment uses Python 3.11.

```sh
git clone https://github.com/jmaxrdgz/PyRate.git
cd PyRate
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. The repository also includes an Apple Silicon Conda export. On a compatible Mac, run `conda env create -f environment.yml` and `conda activate pyrate`.

## Play with the keyboard

Run the following from the repository root with `INPUT_MODE = "keyboard"` in [settings](../pyrate/settings.py).

```sh
python -m pyrate.main
```

| Key | Action |
| --- | --- |
| Z / S | Accelerate / slow down |
| Q / D | Turn left / right while moving |
| Left / Right arrow | Fire from the left / right side |

The current keyboard mode applies the same controls to all player ships. Close the game window to quit. Set `DEBUG_MODE = False` in the same settings file to hide hitboxes, sensor points, and enemy activation circles.

## Run the API and example agent

1. From the repository root, run `python -m uvicorn pyrate.api:app` or `bash launch_server.sh`. The API starts in API control mode.
2. Open the [video stream on localhost](http://127.0.0.1:8000/video/stream) and leave it open while the agent runs. The stream advances the simulation.
3. In a second terminal with the same environment active, run `python tests/dummy_agent.py`. On macOS or Linux, `bash launch_client.sh` can open the stream and start the agent.
4. To stop, close the stream and press Ctrl+C in the server and agent terminals. To stop an agent started in the background by the launcher, run `pkill -f "[p]ython tests/dummy_agent.py"`.

See the [HTTP API reference](api.md) for request examples and the [agent guide](agents.md) to write a policy.
