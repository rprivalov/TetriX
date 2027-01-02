import json
import os

from model.highscore_store import HighscoreStore


# ── HighscoreStore.load — 14 тестов ──────────────────────────────────

def test_read_highscore_file_not_found(tmp_path):
    """Файл отсутствует → 0."""
    assert HighscoreStore(str(tmp_path / "nonexistent.json")).load() == 0


def test_read_highscore_empty_file(tmp_path):
    """Пустой файл → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        f.write("")
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_invalid_json(tmp_path):
    """Некорректный JSON → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        f.write("{bad json}")
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_missing_key(tmp_path):
    """JSON без ключа high_score → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"other_key": 999}, f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_valid(tmp_path):
    """Валидный файл → правильное значение."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": 1500}, f)
    assert HighscoreStore(filepath).load() == 1500


def test_read_highscore_float(tmp_path):
    """float (12.7) → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": 12.7}, f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_bool(tmp_path):
    """bool (true) → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": True}, f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_negative(tmp_path):
    """Отрицательное (-5) → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": -5}, f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_null(tmp_path):
    """null → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": None}, f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_string(tmp_path):
    """Строка ("100") → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": "100"}, f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_json_not_dict_list(tmp_path):
    """JSON-массив [1, 2] → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump([1, 2], f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_json_int_value(tmp_path):
    """JSON-число 5 (не словарь) → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump(5, f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_json_string_value(tmp_path):
    """JSON-строка "text" (не словарь) → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump("text", f)
    assert HighscoreStore(filepath).load() == 0


def test_read_highscore_zero(tmp_path):
    """Граница: high_score = 0 → 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": 0}, f)
    assert HighscoreStore(filepath).load() == 0


# ── HighscoreStore.save — 7 тестов ───────────────────────────────────

def test_save_highscore_new_record(tmp_path):
    """Нет файла, save(2000) → файл с 2000."""
    filepath = str(tmp_path / "highscore.json")
    HighscoreStore(filepath).save(2000)
    with open(filepath, "r") as f:
        data = json.load(f)
    assert data["high_score"] == 2000


def test_save_highscore_lower(tmp_path):
    """Файл 5000, save(3000) → файл остаётся 5000."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": 5000}, f)
    HighscoreStore(filepath).save(3000)
    with open(filepath, "r") as f:
        data = json.load(f)
    assert data["high_score"] == 5000


def test_save_highscore_equal(tmp_path):
    """Файл 1000, save(1000) → файл остаётся 1000."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": 1000}, f)
    HighscoreStore(filepath).save(1000)
    with open(filepath, "r") as f:
        data = json.load(f)
    assert data["high_score"] == 1000


def test_save_highscore_higher(tmp_path):
    """Файл 1000, save(2000) → файл становится 2000."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": 1000}, f)
    HighscoreStore(filepath).save(2000)
    with open(filepath, "r") as f:
        data = json.load(f)
    assert data["high_score"] == 2000


def test_save_highscore_from_corrupt(tmp_path):
    """Битый файл, save(100) → файл становится 100."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        f.write("{bad json}")
    HighscoreStore(filepath).save(100)
    with open(filepath, "r") as f:
        data = json.load(f)
    assert data["high_score"] == 100


def test_save_highscore_zero(tmp_path):
    """Файл 0, save(0) → файл остаётся 0."""
    filepath = str(tmp_path / "highscore.json")
    with open(filepath, "w") as f:
        json.dump({"high_score": 0}, f)
    HighscoreStore(filepath).save(0)
    with open(filepath, "r") as f:
        data = json.load(f)
    assert data["high_score"] == 0


def test_save_highscore_write_error(tmp_path):
    """filepath указывает на папку → без исключения."""
    dirpath = str(tmp_path / "a_directory")
    os.makedirs(dirpath, exist_ok=True)
    HighscoreStore(dirpath).save(100)


# ── Roundtrip ───────────────────────────────────────────────────

def test_save_and_read_roundtrip(tmp_path):
    """save(4200) → read() == 4200."""
    filepath = str(tmp_path / "highscore.json")
    HighscoreStore(filepath).save(4200)
    assert HighscoreStore(filepath).load() == 4200
