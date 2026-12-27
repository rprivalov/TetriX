import re

from tetrix import VERSION


def test_version_format():
    """Версия задана в формате <major>.<minor>"""
    assert re.fullmatch(r"\d+\.\d+", VERSION)
