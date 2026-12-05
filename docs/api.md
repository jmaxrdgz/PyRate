# HTTP API

Start the server and open one video stream as described in the [quick start](quickstart.md). The default base URL is `http://127.0.0.1:8000`. Interactive OpenAPI docs are available at [localhost:8000/docs](http://127.0.0.1:8000/docs).

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/` | Health check and welcome message |
| GET | `/players/{player_id}/status` | Read a player ship's state |
| GET | `/players/{player_id}/sensor` | Read contacts from a player ship |
| POST | `/players/{player_id}/command` | Issue one command to a player ship |
| GET | `/video/stream` | Watch the MJPEG feed and advance the simulation |
| POST | `/game/control` | Set the global control mode |

Player IDs are zero-based. The default game has four player ships, with IDs 0–3. An out-of-range index returns HTTP 404.

## Welcome

`GET /` returns `{"message":"Welcome to the PyRate API!"}`.

## Player status

`GET /players/0/status` returns the heading in degrees, angular velocity in degrees per tick, current speed, health, whether the ship is alive, and the last fire time for each side in Unix seconds. An unfired side starts at zero.

```json
{
  "angle": 45.0,
  "rotation_velocity": 0.3,
  "speed": 1.4,
  "health": 75.0,
  "is_living": true,
  "last_fire_time": {"left": 0.0, "right": 0.0}
}
```

## Ship sensor

`GET /players/0/sensor` returns all other ships currently tracked by the game. A contact contains the distance in simulation units, bearing in degrees in screen coordinates, living status, and a health category (`low` at 40 health or below, otherwise `high`).

```json
{
  "nearby_ships": [
    {"entity": "friendly", "distance": 150.2, "angle": 30.1, "is_living": true, "health": "high"},
    {"entity": "Unknown", "distance": 252.8, "angle": -24.4, "is_living": true, "health": "low"}
  ]
}
```

The sensor currently labels all other player ships `friendly`. Scripted enemy ships use their display name except between 200 and 400 units, where the sensor labels them `Unknown`. Distance and bearing are perturbed below 400 units, with less noise below 200.

## Control commands

`POST /players/0/command` takes an `action` of `accelerate`, `decelerate`, `turn_left`, `turn_right`, or `fire`. Every request requires a `side` of `left` or `right`. Movement commands ignore this field.

```json
{"action":"fire","side":"left"}
```

A successful command returns `{"status":"ok"}`. Unrecognized actions return HTTP 400. A missing or invalid `side` returns HTTP 422.

## Video stream and control mode

`GET /video/stream` serves JPEG frames in a multipart response with a `frame` boundary, paced by a 30 FPS clock. The current server advances the shared game while generating stream frames. Keep one stream open for a demo session.

`POST /game/control` accepts `{"mode":"api"}` or `{"mode":"keyboard"}` and returns the selected mode, for example `{"status":"ok","mode":"api"}`. Other modes return HTTP 400. Local keyboard play uses the [desktop launcher](quickstart.md#play-with-the-keyboard).

## Example requests

```sh
curl -fsS http://127.0.0.1:8000/
curl -fsS -X POST http://127.0.0.1:8000/game/control \
  -H 'Content-Type: application/json' -d '{"mode":"api"}'
curl -fsS http://127.0.0.1:8000/players/0/status
curl -fsS -X POST http://127.0.0.1:8000/players/0/command \
  -H 'Content-Type: application/json' -d '{"action":"accelerate","side":"left"}'
curl -fsS http://127.0.0.1:8000/players/0/sensor
```
