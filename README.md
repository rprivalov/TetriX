# TetriX

Tetris game, X version, written in Python with pygame.

[Русская версия](README.ru.md)

## Description

A classic Tetris clone on a 10×20 grid with 7 standard shapes (S, Z, I, O, J, L, T). Features progressive difficulty through levels, a scoring system for line clears and hard drops, pause functionality, and persistent high score.

## Features

- 7 classic Tetris shapes with rotation
- Next shape preview
- Scoring: 100/300/500/800 points for 1/2/3/4 lines at once
- Hard drop: 2 points per row skipped
- Progressive levels: +1 level every 5 cleared rows
- Speed increases with level
- Pause by pressing `P`
- Persistent high score saved to `tetrix_highscore.json`

## Requirements

- Python 3.8+
- pygame

## Install and run

```
pip install -r requirements.txt
python tetrix.py
```

## Controls

| Key | Action |
|-----|--------|
| ← | Move left |
| → | Move right |
| ↑ | Rotate shape |
| ↓ | Move down |
| Space | Hard drop (instant place) |
| P | Pause / Resume |

## High Score

The best score is stored in `tetrix_highscore.json` (same directory as `tetrix.py`).
The file is updated on game over and when the window is closed.
The game shows `max(high_score, current_score)` on the dashboard.

## Functions

### Logic (no pygame)

| Function | Purpose |
|----------|---------|
| `line_clear_score(cleared)` | Points for clearing N lines at once |
| `hard_drop_score(cells)` | Points for hard drop (cells × 2) |
| `calculate_level(total_cleared_rows)` | Current level: 1 + rows // 5 |
| `calculate_fall_speed(level)` | Fall interval in seconds for a given level |
| `read_highscore(filepath)` | Read high score from JSON file (returns 0 on error) |
| `save_highscore(score, filepath)` | Save new high score if `score > current` |
| `toggle_paused(paused)` | Toggle pause state |
| `advance_fall_time(paused, fall_time, delta_ms)` | Advance timer (returns 0 when paused) |
| `create_grid(locked_positions)` | Build 10×20 grid from locked positions |
| `convert_shape_form(shape)` | Convert shape object to screen positions |
| `valid_space(shape, grid)` | Check if shape can move to current position |
| `check_lost(positions)` | True if any locked piece is in the top row |
| `get_shape()` | Generate a random piece at the top center |
| `clear_rows(grid, locked)` | Remove full rows, shift blocks down, return count |

### Drawing (pygame only)

| Function | Purpose |
|----------|---------|
| `draw_text_middle(text, size, color, surface[, text_y])` | Centered text on screen |
| `draw_grid(surface, row, col)` | Draw grid lines |
| `draw_window(surface, grid)` | Clear screen, draw title and grid cells |
| `draw_next_shape(shape, surface)` | Preview the next piece |
| `draw_pause_overlay(surface)` | "Paused" text in center |
| `draw_score(score, level, lines, high_score, surface)` | Dashboard: score, level, lines, high score |

## Tests

Run all tests with pytest:

```
pytest
```

Tests cover pure logic functions only (no drawing). File I/O is tested via `tmp_path`.

## Project Structure

```
tetrix.py          # Game code (logic + rendering)
tests/             # pytest test files
docs/              # Task log and docs
GIGACODE.md        # Project rules and conventions
requirements.txt   # Runtime dependencies
requirements-dev.txt # Dev dependencies (includes pytest)
pytest.ini         # pytest configuration
```
