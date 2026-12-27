# TetriX

Tetris game, X version, written in Python with pygame.

[Русская версия](README.ru.md)

Version: 1.2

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
- "Game Over!" and the final score stay on the playfield for up to 30 seconds or until a key press (keys are ignored for the first 0.5 s)
- Persistent high score saved to `tetrix_highscore.json`
- **Settings screen** before game start
- **Six interface languages:** English (default), Russian, French, German, Spanish, Italian
- **Configurable parameters:**
  - `block_size` (15–60, step 5) — cell size
  - `board_width` (5–30) — board width
  - `board_height` (10–40) — board height
  - `show_grid` (True/False) — show grid lines
  - `language` (en, ru, fr, de, es, it) — interface language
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

The settings screen shows parameters as a two-column table of names and values; `show_grid` is a checkbox. A hint on how to change the value appears next to the selected row only.

## Controls

### Settings Screen
| Key | Action |
|-----|--------|
| ↑ / ↓ | Select field |
| ← / → | Change value or language |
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
| Escape | Back to the settings screen (high score is saved) |
| Any key on Game Over | Return to settings |

## High Score

The best score is stored in `tetrix_highscore.json` (same directory as `tetrix.py`).
The file is updated on game over and when the window is closed.
The game shows `max(high_score, current_score)` on the dashboard.

## Settings

Settings are saved to `tetrix_config.json` (same directory as `tetrix.py`) when the game starts and when you leave the settings screen. The language is saved as soon as it changes.
If the file is missing or invalid, default values are used.

### Parameters

| Parameter | Type | Default | Range | Where to change |
|-----------|------|---------|-------|-----------------|
| `block_size` | int | 30 | 15–60 | Screen (step 5) |
| `board_width` | int | 10 | 5–30 | Screen |
| `board_height` | int | 20 | 10–40 | Screen |
| `show_grid` | bool | True | True/False | Screen (Space) |
| `language` | str | "en" | en, ru, fr, de, es, it | Screen |
| `fall_speed` | float | 0.45 | 0.10–1.00 | File only |
| `level_speed_step` | float | 0.05 | 0.01–0.10 | File only |
| `min_fall_speed` | float | 0.05 | 0.01–0.10 | File only |
| `rows_per_level` | int | 5 | 3–15 | File only |
| `hard_drop_points` | int | 2 | 1–10 | File only |
| `line_scores` | list | [100, 300, 500, 800] | 4 positive ints | File only |

### Languages

Translations live in `tetrix_i18n.json` (next to `tetrix.py`, UTF-8): language code, string id, text. If the file or a translation is missing, the English text is shown. The TetriX name is not translated. A string that does not fit its place is drawn with a smaller font.

### Window Size Control

The game window is at least 700×650 so that all text fits. A small board is centered in the space reserved for it. With large blocks the window can be taller to hold the next shape.

On launch, screen size is checked. If the window does not fit, `block_size` is automatically reduced.
A yellow warning is shown if the window still exceeds screen size.

## Game Panel

All panel text is drawn by `draw_slot_text`. Places 1–8 hold score, level and lines, places 9–10 hold "To next level" and the number of rows left, 11 holds "Next Shape" and the preview, centered under the label. A call without a number takes the next place; a call past place 10 raises `ValueError`. The pointer is reset every frame. The "TetriX" title is not numbered. "Paused" is centered on the playfield.

## Functions

### Logic (no pygame)

| Function | Purpose |
|----------|---------|
| `line_clear_score(cleared, config)` | Points for clearing N lines at once (0 when cleared=0) |
| `hard_drop_score(cells, config)` | Points for hard drop (cells × hard_drop_points) |
| `calculate_level(total_cleared_rows, config)` | Current level: 1 + rows // rows_per_level |
| `rows_to_next_level(total_cleared_rows, config)` | Rows left until the next level |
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
| `tr(key)` | String in the selected language, English otherwise |
| `load_translations(path)` | Load translations from JSON |
| `set_language(code)` | Select a language (unknown code means "en") |
| `fit_font_size(measure, text, max_width, size, min_size)` | Font size at which the text fits |
| `overlay_width(config)` | Width available for pause and game over text |
| `change_setting(config, key, direction, path)` | Change a setting; save the language at once |
| `resolve_slot(pointer, slot, count, reserved)` | Place number and new pointer |
| `slot_position(slot, origin, step)` | Coordinates of a place |
| `SlotCursor` | Place pointer: `take([slot])`, `reset()` |
| `center_in_rect(size, rect)` | Center an object in a rectangle |
| `preview_area(x, y, label_width, block_size)` | Next shape area under its label |
| `shape_offset(form, block_size, area)` | Center the shape's filled cells |
| `pause_position(size, field)` | "Paused" position on the playfield |
| `settings_field_positions(slot, top)` | Name and value positions of a settings row |
| `settings_hint_key(selected, fields)` | Hint key for the selected row |
| `game_over_finished(elapsed_ms, key_pressed)` | Whether to close the Game Over message |
| `wait_game_over()` | Keep Game Over up to 30 s or until a key press |

### Drawing (pygame only)

| Function | Purpose |
|----------|---------|
| `draw_text_middle(surface, text, size, color[, text_y, config])` | Text centered on the playfield (on screen without config) |
| `draw_grid(surface, row, col[, config])` | Draw grid lines (if show_grid=True) |
| `draw_window(surface, grid[, config])` | Clear screen, draw title and grid cells |
| `draw_next_shape(surface, shape[, config])` | Preview the next piece |
| `draw_pause_overlay(surface[, config])` | "Paused" text centered on the playfield |
| `draw_slot_text(surface, text, font, cursor, origin, step[, slot, color])` | Text at a numbered place |
| `draw_checkbox(surface, xy, checked, color)` | Checkbox with a tick |
| `draw_score(surface, score, level, lines, high_score, to_next[, config])` | Dashboard: score, level, lines, high score, progress |
| `draw_settings_screen(surface, config, selected_index, screen_w, screen_h)` | Settings screen |
| `draw_title(surface, xy[, center_x])` | TetriX title |
| `fit_font(text, size, max_width[, bold, italic])` | Font that fits the width |
| `place_font(key, font)` | Font for a string according to its place |

## Tests

Run all tests with pytest:

```
pytest
```

Tests cover pure logic functions only (no drawing). File I/O is tested via `tmp_path`.

## Project Structure

```
tetrix.py          # Game code (logic + rendering)
tetrix_i18n.json   # UI translations
tests/             # pytest test files
docs/              # Task log and docs
GIGACODE.md        # Project rules and conventions
AGENTS.md          # Entry point for Perplexity and other agents
requirements.txt   # Runtime dependencies
requirements-dev.txt # Dev dependencies (includes pytest)
pytest.ini         # pytest configuration
```
