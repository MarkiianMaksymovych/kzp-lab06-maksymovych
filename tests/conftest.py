"""Спільні фікстури тестів."""

from pathlib import Path

import pytest

HEADER = "performer,title,album,duration,genre\n"


@pytest.fixture
def write_csv(tmp_path: Path):
    """Створює CSV у тимчасовому каталозі й повертає шлях до нього."""

    def _write(text: str, name: str = "input.csv") -> Path:
        path = tmp_path / name
        path.write_text(text, encoding="utf-8", newline="")
        return path

    return _write


@pytest.fixture
def sample_csv(write_csv) -> Path:
    """Контрольний набір варіанта 13 (той самий, що data/input.csv)."""
    data = Path(__file__).resolve().parents[1] / "data" / "input.csv"
    return write_csv(data.read_text(encoding="utf-8"))
