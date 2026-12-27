"""
Тесты для issue #9 «Раздел настроек» — Этап A.
37 тестов: validate_config (17), load_config (9), save_config (5), recalculate_derived (6).
"""

import json
import copy
from copy import deepcopy

import pytest

from tetrix import (
    validate_config,
    load_config,
    save_config,
    recalculate_derived,
    DEFAULT_CONFIG,
    CONFIG_PATH,
)


# =============================================================================
# validate_config — 17 тестов
# =============================================================================

class TestValidateConfig:

    # 1. Пустой {} → все значения из DEFAULT_CONFIG
    def test_validate_empty(self):
        result = validate_config({})
        assert result == deepcopy(DEFAULT_CONFIG)

    # 2. Валидный dict → возвращает тот же dict
    def test_validate_valid(self):
        valid = deepcopy(DEFAULT_CONFIG)
        result = validate_config(valid)
        assert result == valid

    # 3. {"block_size": 30} → остальные из DEFAULT
    def test_validate_missing_key(self):
        result = validate_config({"block_size": 30})
        assert result["block_size"] == 30
        # остальные ключи должны быть из DEFAULT
        for key in DEFAULT_CONFIG:
            if key != "block_size":
                assert result[key] == DEFAULT_CONFIG[key]

    # 4. {"block_size": True} → откат к DEFAULT (bool — подкласс int, но должен отклоняться)
    def test_validate_bool_instead_of_int(self):
        result = validate_config({"block_size": True})
        assert result["block_size"] == DEFAULT_CONFIG["block_size"]

    # 5. {"board_width": "10"} → откат к DEFAULT
    def test_validate_string_instead_of_int(self):
        result = validate_config({"board_width": "10"})
        assert result["board_width"] == DEFAULT_CONFIG["board_width"]

    # 6. {"block_size": 5} → откат к DEFAULT (5 < 15)
    def test_validate_out_of_range_low(self):
        result = validate_config({"block_size": 5})
        assert result["block_size"] == DEFAULT_CONFIG["block_size"]

    # 7. {"block_size": 100} → откат к DEFAULT (100 > 60)
    def test_validate_out_of_range_high(self):
        result = validate_config({"block_size": 100})
        assert result["block_size"] == DEFAULT_CONFIG["block_size"]

    # 8. {"block_size": 15} → валидно
    def test_validate_boundary_min(self):
        result = validate_config({"block_size": 15})
        assert result["block_size"] == 15

    # 9. {"block_size": 60} → валидно
    def test_validate_boundary_max(self):
        result = validate_config({"block_size": 60})
        assert result["block_size"] == 60

    # 10. {"line_scores": "bad"} → откат к DEFAULT
    def test_validate_invalid_line_scores_wrong_type(self):
        result = validate_config({"line_scores": "bad"})
        assert result["line_scores"] == DEFAULT_CONFIG["line_scores"]

    # 11. {"line_scores": [100]} → откат к DEFAULT (длина ≠ 4)
    def test_validate_invalid_line_scores_wrong_length(self):
        result = validate_config({"line_scores": [100]})
        assert result["line_scores"] == DEFAULT_CONFIG["line_scores"]

    # 12. {"line_scores": [100, 300, 500, 800]} → валидно
    def test_validate_valid_line_scores(self):
        result = validate_config({"line_scores": [100, 300, 500, 800]})
        assert result["line_scores"] == [100, 300, 500, 800]

    # 13. {"rows_per_level": 3.5} → откат к DEFAULT
    def test_validate_float_instead_of_int(self):
        result = validate_config({"rows_per_level": 3.5})
        assert result["rows_per_level"] == DEFAULT_CONFIG["rows_per_level"]

    # 14. {"fall_speed": -0.1} → откат к DEFAULT
    def test_validate_negative(self):
        result = validate_config({"fall_speed": -0.1})
        assert result["fall_speed"] == DEFAULT_CONFIG["fall_speed"]

    # 15. {"fall_speed": float("nan")} → откат к DEFAULT
    def test_validate_nan(self):
        import math
        result = validate_config({"fall_speed": float("nan")})
        assert result["fall_speed"] == DEFAULT_CONFIG["fall_speed"]

    # 16. {"fall_speed": float("inf")} → откат к DEFAULT
    def test_validate_inf(self):
        import math
        result = validate_config({"fall_speed": float("inf")})
        assert result["fall_speed"] == DEFAULT_CONFIG["fall_speed"]

    # 17. {"fall_speed": 1} → приводится к 1.0, валидно
    def test_validate_fall_speed_int_accepted(self):
        result = validate_config({"fall_speed": 1})
        assert result["fall_speed"] == 1.0


# =============================================================================
# load_config — 9 тестов
# =============================================================================

class TestLoadConfig:

    # 18. Файл отсутствует → deepcopy(DEFAULT_CONFIG)
    def test_load_no_file(self, tmp_path):
        nonexistent = tmp_path / "no_config.json"
        result = load_config(str(nonexistent))
        assert result == deepcopy(DEFAULT_CONFIG)

    # 19. Пустой файл → deepcopy(DEFAULT_CONFIG)
    def test_load_empty_file(self, tmp_path):
        path = tmp_path / "empty.json"
        path.write_text("")
        result = load_config(str(path))
        assert result == deepcopy(DEFAULT_CONFIG)

    # 20. {bad json} → deepcopy(DEFAULT_CONFIG)
    def test_load_invalid_json(self, tmp_path):
        path = tmp_path / "invalid.json"
        path.write_text("{bad json}")
        result = load_config(str(path))
        assert result == deepcopy(DEFAULT_CONFIG)

    # 21. Частичный валидный JSON → merge с DEFAULT
    def test_load_valid_partial(self, tmp_path):
        path = tmp_path / "partial.json"
        path.write_text(json.dumps({"block_size": 20}))
        result = load_config(str(path))
        assert result["block_size"] == 20
        for key in DEFAULT_CONFIG:
            if key != "block_size":
                assert result[key] == DEFAULT_CONFIG[key]

    # 22. Полный валидный JSON → тот же конфиг
    def test_load_valid_full(self, tmp_path):
        path = tmp_path / "full.json"
        path.write_text(json.dumps(deepcopy(DEFAULT_CONFIG)))
        result = load_config(str(path))
        assert result == deepcopy(DEFAULT_CONFIG)

    # 23. [1, 2, 3] → deepcopy(DEFAULT_CONFIG)
    def test_load_json_array(self, tmp_path):
        path = tmp_path / "array.json"
        path.write_text("[1, 2, 3]")
        result = load_config(str(path))
        assert result == deepcopy(DEFAULT_CONFIG)

    # 24. "text" → deepcopy(DEFAULT_CONFIG)
    def test_load_json_string(self, tmp_path):
        path = tmp_path / "string.json"
        path.write_text('"text"')
        result = load_config(str(path))
        assert result == deepcopy(DEFAULT_CONFIG)

    # 25. save → load → конфиг идентичен (line_scores как список)
    def test_load_roundtrip(self, tmp_path):
        original = deepcopy(DEFAULT_CONFIG)
        original["line_scores"] = [100, 300, 500, 800]
        original["block_size"] = 25
        path = tmp_path / "roundtrip.json"
        save_config(original, str(path))
        result = load_config(str(path))
        assert result == original

    # 26. load_config после изменения DEFAULT_CONFIG → не влияет
    def test_load_does_not_mutate_default(self, tmp_path):
        # Сохраняем копию DEFAULT_CONFIG до вызова
        before = deepcopy(DEFAULT_CONFIG)
        path = tmp_path / "test.json"
        path.write_text("{}")
        result = load_config(str(path))
        # DEFAULT_CONFIG не должен измениться
        assert DEFAULT_CONFIG == before
        # result должен быть копией
        assert result is not DEFAULT_CONFIG


# =============================================================================
# save_config — 5 тестов
# =============================================================================

class TestSaveConfig:

    # 27. save → файл существует
    def test_save_creates_file(self, tmp_path):
        path = tmp_path / "save_test.json"
        save_config(deepcopy(DEFAULT_CONFIG), str(path))
        assert path.exists()

    # 28. save → json.load читается без ошибок
    def test_save_valid_json(self, tmp_path):
        path = tmp_path / "valid.json"
        save_config(deepcopy(DEFAULT_CONFIG), str(path))
        with open(path, "r") as f:
            data = json.load(f)
        assert isinstance(data, dict)

    # 29. save дважды → файл содержит последнее значение
    def test_save_overwrite(self, tmp_path):
        path = tmp_path / "overwrite.json"
        cfg1 = deepcopy(DEFAULT_CONFIG)
        cfg1["block_size"] = 10
        save_config(cfg1, str(path))
        cfg2 = deepcopy(DEFAULT_CONFIG)
        cfg2["block_size"] = 50
        save_config(cfg2, str(path))
        with open(path, "r") as f:
            data = json.load(f)
        assert data["block_size"] == 50

    # 30. path = папка → без исключения
    def test_save_write_error(self, tmp_path):
        # Передаём путь к директории — должно обработаться без исключения
        save_config(deepcopy(DEFAULT_CONFIG), str(tmp_path))

    # 31. save → в файле нет ключей BOARD_SIZE, play_width и т.д.
    def test_save_no_derived_keys(self, tmp_path):
        path = tmp_path / "no_derived.json"
        save_config(deepcopy(DEFAULT_CONFIG), str(path))
        with open(path, "r") as f:
            data = json.load(f)
        forbidden = [
            "BOARD_SIZE",
            "play_width",
            "play_height",
            "s_width",
            "s_height",
            "top_left_x",
            "top_left_y",
            "title_xy",
            "dashb_xy",
            "Piece_rows",
            "Piece_columns",
        ]
        for key in forbidden:
            assert key not in data, f"Ключ '{key}' не должен быть в сохранённом JSON"


# =============================================================================
# recalculate_derived — 6 тестов
# =============================================================================

class TestRecalculateDerived:

    # 32. DEFAULT_CONFIG → play_width=300, play_height=600, s_width=700, s_height=650
    def test_derived_default(self):
        result = recalculate_derived(deepcopy(DEFAULT_CONFIG))
        assert result["play_width"] == 300
        assert result["play_height"] == 600
        assert result["s_width"] == 700
        assert result["s_height"] == 650

    # 33. block_size=20 → play_width=200, play_height=400
    def test_derived_custom_block(self):
        cfg = deepcopy(DEFAULT_CONFIG)
        cfg["block_size"] = 20
        result = recalculate_derived(cfg)
        assert result["play_width"] == 200
        assert result["play_height"] == 400

    # 34. block_size=30, board_width=15, board_height=25 → play_width=450, play_height=750
    def test_derived_custom_board(self):
        cfg = deepcopy(DEFAULT_CONFIG)
        cfg["block_size"] = 30
        cfg["board_width"] = 15
        cfg["board_height"] = 25
        result = recalculate_derived(cfg)
        assert result["play_width"] == 450
        assert result["play_height"] == 750

    # 35. top_left_y = (s_height - play_height) // 2
    def test_derived_top_left_y(self):
        cfg = deepcopy(DEFAULT_CONFIG)
        result = recalculate_derived(cfg)
        expected_top_left_y = (result["s_height"] - result["play_height"]) // 2
        assert result["top_left_y"] == expected_top_left_y

    # 36. Входной dict не изменяется
    def test_derived_preserves_input(self):
        cfg = deepcopy(DEFAULT_CONFIG)
        cfg["block_size"] = 25
        original = deepcopy(cfg)
        recalculate_derived(cfg)
        assert cfg == original

    # 37. При значениях по умолчанию: block_size=30, BOARD_SIZE=(10,20), play_width=300, play_height=600
    def test_derived_default_matches_old_constants(self):
        cfg = deepcopy(DEFAULT_CONFIG)
        result = recalculate_derived(cfg)
        assert result["block_size"] == 30
        assert result["BOARD_SIZE"] == (10, 20)
        assert result["play_width"] == 300
        assert result["play_height"] == 600
