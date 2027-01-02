# TetriX

Tetris game, X version, written in Python with pygame.

[Русская версия](README.ru.md)

Version: 2.0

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
- "Game Over!", the final score and "New record!" (if the high score is beaten) stay on the playfield for up to 30 seconds or until a key press (keys are ignored for the first 0.5 s)
- Persistent high score saved to `tetrix_highscore.json`
- **Settings screen** before game start
- **Six interface languages:** English (default), Russian, French, German, Spanish, Italian
- **Difficulty levels:** Beginner, Intermediate, Expert and Custom
- **Configurable parameters:**
  - `difficulty` (beginner, intermediate, expert, custom) — difficulty level
  - `block_size` (15–60, step 5) — cell size
  - `board_width` (5–30) — board width
  - `board_height` (10–40) — board height
  - `start_level` (1–9) — level at the start of a game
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

Each row of the settings screen has a name on the left and a value between `<` and `>`. The selected row is framed, the key hint is at the bottom.

## Controls

### Settings Screen
| Key | Action |
|-----|--------|
| ↑ / ↓ | Select field |
| ← / → | Change value or language |
| Shift + ← / → | Change a number by 10 steps |
| Space | Toggle show_grid |
| Enter / KP_Enter | Start game |
| Escape | Quit |
| Click on `<` or `>` | Change value (Shift: 10 steps) |
| Click on the button | Start game |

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
| `difficulty` | str | "beginner" | beginner, intermediate, expert, custom | Screen |
| `block_size` | int | 30 | 15–60 | Screen (step 5) |
| `board_width` | int | 10 | 5–30 | Screen (Custom) |
| `board_height` | int | 20 | 10–40 | Screen (Custom) |
| `start_level` | int | 1 | 1–9 | Screen (Custom) |
| `show_grid` | bool | True | True/False | Screen |
| `language` | str | "en" | en, ru, fr, de, es, it | Screen |
| `fall_speed` | float | 0.45 | 0.10–1.00 | File only |
| `level_speed_step` | float | 0.05 | 0.01–0.10 | File only |
| `min_fall_speed` | float | 0.05 | 0.01–0.10 | File only |
| `rows_per_level` | int | 5 | 3–15 | File only |
| `hard_drop_points` | int | 2 | 1–10 | File only |
| `line_scores` | list | [100, 300, 500, 800] | 4 positive ints | File only |

### Difficulty

| Level | Board | Start level |
|-------|-------|-------------|
| Beginner | 10×20 | 1 |
| Intermediate | 15×25 | 3 |
| Expert | 20×30 | 5 |
| Custom | any | 1–9 |

A level sets the board size and the start level and locks them; locked rows are gray. Choosing Custom resets these three values to 10×20 and level 1 and lets you change them. The level grows from the start level by one every `rows_per_level` rows. A settings file of version 2.0 opens as Custom with its board size. There is one high score for all levels.

### Languages

Translations live in `tetrix_i18n.json` (next to `tetrix.py`, UTF-8): language code, string id, text. If the file or a translation is missing, the English text is shown. The TetriX name is not translated. A string that does not fit its place is drawn with a smaller font.

### Window Size Control

The game window is at least 700×650 so that all text fits. A small board is centered in the space reserved for it. With large blocks the window can be taller to hold the next shape.

On launch, screen size is checked. If the window does not fit, `block_size` is automatically reduced.
A yellow warning is shown if the window still exceeds screen size.

## Game Panel

All panel text is drawn by `TextPainter.draw_slot`, `SlotCursor` hands out the places. Places 1–8 hold score, level and lines, places 9–10 hold "To next level" and the number of rows left, 11 holds "Next Shape" and the preview, centered under the label. A call without a number takes the next place; a call past place 10 raises `ValueError`. The pointer is reset every frame. The "TetriX" title is not numbered. "Paused" is centered on the playfield.

## Architecture

`tetrix.py` only starts `App`. The code follows MVC: `model/` does not know about pygame, `view/` draws the state without changing it, `controller/` handles events and connects the two.

| Package | Class | Purpose |
|---------|-------|---------|
| `model/` | `Piece` | Falling piece: shape, color, rotation, cells |
| `model/` | `Board` | Locked cells, collisions, row clearing, loss check |
| `model/` | `GameRules` | Scores, levels, fall speed |
| `model/` | `Game` | One game: frame order, moves, score, pause |
| `model/` | `Difficulty` | Difficulty levels and their values |
| `model/` | `Settings` | Setting values, ranges, validation, changes |
| `model/` | `SettingsStore` | Reads and writes `tetrix_config.json` |
| `model/` | `HighscoreStore` | Reads and writes `tetrix_highscore.json` |
| `model/` | `Translator` | UI strings in the selected language |
| `model/` | `GameLayout` | Window, playfield and panel geometry |
| `model/` | `ScreenLimits` | Largest block for the screen, size warning |
| `model/` | `SlotCursor` | Numbered places for text |
| `view/` | `TextPainter` | Fonts, fitting text to its place, title |
| `view/` | `SettingsView` | Settings screen |
| `view/` | `GameView` | Playfield, panel, pause, Game Over |
| `controller/` | `App` | Startup, screen switching, saving |
| `controller/` | `SettingsController` | Keys and mouse on the settings screen |
| `controller/` | `GameController` | Keys during the game |
| `controller/` | `GameOverController` | Waiting on Game Over |
| `controller/` | `Action` | What the controllers ask `App` to do |

## Tests

Run all tests with pytest:

```
pytest
```

Tests cover the logic, event handling and data files; the look of the frames is checked by hand. File I/O is tested via `tmp_path`.

## Project Structure

```
tetrix.py          # Entry point and VERSION
model/             # Rules, game state, settings, data files (no pygame)
view/              # Drawing
controller/        # Events, screens, saving
tetrix_i18n.json   # UI translations
tests/             # pytest test files
docs/              # Task log and docs
GIGACODE.md        # Project rules and conventions
AGENTS.md          # Entry point for Perplexity and other agents
requirements.txt   # Runtime dependencies
requirements-dev.txt # Dev dependencies (includes pytest)
pytest.ini         # pytest configuration
```
