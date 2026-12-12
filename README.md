## Pong (console)

Console Pong in pure Python (stdlib only). Windows.

![version](https://img.shields.io/badge/version-1.0-blue)

## Features

- Ball physics with angle-based bounce (depends on hit point)
- Two paddles: player vs AI (toggle with `A`)
- Score to 5, pause, restart
- ANSI colors: green border, blue left paddle, red right paddle
- Sound effects via `winsound` (9 short `.wav` files)
- Non-blocking keyboard input via `GetAsyncKeyState`

## Requirements

- Python 3.10+
- Windows (uses `winsound` + `ctypes.windll.user32`)

## Run

    python pong.py

## Controls

| Key | Action |
|---|---|
| `W` / `S` | Left paddle up / down |
| `↑` / `↓` | Right paddle up / down (when AI off) |
| `A` | Toggle AI on / off |
| `P` | Pause / resume |
| `R` | Restart (after game over) |
| `Q` / `Esc` | Quit |

## Project structure

    pong/
    ├── pong.py          # single-file game (V1–V8)
    ├── sounds/          # 9 .wav SFX
    └── README.md

## Architecture

Four layers:

- **Model**: `Ball`, `Paddle`, `GameState`, `AIController`
- **View**: `Renderer` (state → string)
- **I/O**: `Terminal` (ANSI), `Input` (`ctypes`), `Sound` (`winsound`)
- **Orchestrator**: `Game`

`GameState.events` — list of event names per tick (`paddle_hit`, `wall_hit`, `goal`, ...).
`Game._tick` plays them via `Sound`, then clears.

## Status

Console version: **done** (v1.0).
Pygame port: planned.
