# TetriX

Tetris game, X version, written in Python with pygame.

[Русская версия](README.ru.md)

Version: 1.0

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
- **Settings screen** before game start
- **Configurable parameters:**
  - `block_size` (15–60, step 5) — cell size
  - `board_width` (5–30) — board width
  - `board_height` (10–40) — board height
  - `show_grid` (True/False) — show grid lines
  - `fall_speed` (0.10–1.00) — base speed
  - `level_speed_step` (0.01–0.10) — speed step
  - `min_fall_speed` (0.01–0.10) — minimum speed
  - `rows_per_level` (3–15) — rows per level
  - `hard_drop_points` (1–10) — hard drop points
  - `line_scores` [100, 300, 500, 800] — line clear scores
- Settings saved to `tetrix_config.json`
- Window size control: automatic block_size reduction on small screens

## Requirements

- Python 3.12
- pygame

## Install and run

```
pip install -r requirements.txt
python tetrix.py
```

## Controls

### Settings Screen
| Key | Action |
|-----|--------|
| ↑ / ↓ | Select field |
| ← / → | Change value |
| Space | Toggle show_grid (checkbox) |
| Enter / KP_Enter | Start game |
| Escape | Quit |
| Mouse click on button | Start game |

### In Game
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

## Settings

Settings are saved to `tetrix_config.json` (same directory as `tetrix.py`).
If the file is missing or invalid, default values are used.

### Parameters

| Parameter | Type | Default | Range | Where to change |
|-----------|------|---------|-------|-----------------|
| `block_size` | int | 30 | 15–60 | Screen (step 5) |
| `board_width` | int | 10 | 5–30 | Screen |
| `board_height` | int | 20 | 10–40 | Screen |
| `show_grid` | bool | True | True/False | Screen (Space) |
| `fall_speed` | float | 0.45 | 0.10–1.00 | File only |
| `level_speed_step` | float | 0.05 | 0.01–0.10 | File only |
| `min_fall_speed` | float | 0.05 | 0.01–0.10 | File only |
| `rows_per_level` | int | 5 | 3–15 | File only |
| `hard_drop_points` | int | 2 | 1–10 | File only |
| `line_scores` | list | [100, 300, 500, 800] | 4 positive ints | File only |

### Window Size Control

On launch, screen size is checked. If the window does not fit, `block_size` is automatically reduced.
A yellow warning is shown if the window still exceeds screen size.

## Functions

### Logic (no pygame)

| Function | Purpose |
|----------|---------|
| `line_clear_score(cleared, config)` | Points for clearing N lines at once (0 when cleared=0) |
| `hard_drop_score(cells, config)` | Points for hard drop (cells × hard_drop_points) |
| `calculate_level(total_cleared_rows, config)` | Current level: 1 + rows // rows_per_level |
| `calculate_fall_speed(level, config)` | Fall interval in seconds for a given level |
| `read_highscore(filepath)` | Read high score from JSON file (returns 0 on error) |
| `save_highscore(score, filepath)` | Save new high score if `score > current` |
| `toggle_paused(paused)` | Toggle pause state |
| `advance_fall_time(paused, fall_time, delta_ms)` | Advance timer (returns 0 when paused) |
| `create_grid(locked_positions, config)` | Build grid from locked positions |
| `convert_shape_form(shape)` | Convert shape object to screen positions |
| `valid_space(shape, grid, config)` | Check if shape can move to current position |
| `check_lost(positions)` | True if any locked piece is in the top row |
| `get_shape(config)` | Generate a random piece at the top center |
| `clear_rows(grid, locked)` | Remove full rows, shift blocks down, return count |
| `load_config(path)` | Load config from JSON (DEFAULT_CONFIG on error) |
| `save_config(config, path)` | Save config to JSON |
| `validate_config(raw)` | Validation with fallback to DEFAULT_CONFIG |
| `recalculate_derived(config)` | Recalculate derived sizes |
| `get_default_config()` | Copy of DEFAULT_CONFIG for tests |
| `toggle_setting(config, key)` | Toggle bool value |
| `adjust_setting(config, key, direction)` | Change value (value + direction × step, clamp) |
| `max_block_size(screen_w, screen_h, cols, rows)` | Max block size for screen |
| `get_screen_size(screen_info)` | Screen size from pygame.display.Info() |
| `clamp_config_to_screen(config, screen_w, screen_h)` | Reduce block_size if window does not fit |
| `move_selection(index, direction, count)` | Cyclic selection |
| `tr(key)` | Translation string (stub, "en" only) |

### Drawing (pygame only)

| Function | Purpose |
|----------|---------|
| `draw_text_middle(surface, text, size, color[, text_y, config])` | Centered text on screen |
| `draw_grid(surface, row, col[, config])` | Draw grid lines (if show_grid=True) |
| `draw_window(surface, grid[, config])` | Clear screen, draw title and grid cells |
| `draw_next_shape(surface, shape[, config])` | Preview the next piece |
| `draw_pause_overlay(surface)` | "Paused" text in center |
| `draw_score(surface, score, level, lines, high_score[, config])` | Dashboard: score, level, lines, high score |
| `draw_settings_screen(surface, config, selected_index, screen_w, screen_h)` | Settings screen |
| `draw_title(surface, xy)` | TetriX title |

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
AGENTS.md          # Entry point for Perplexity and other agents
requirements.txt   # Runtime dependencies
requirements-dev.txt # Dev dependencies (includes pytest)
pytest.ini         # pytest configuration
```
