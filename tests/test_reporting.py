"""Тести формування та запису звіту."""

from pathlib import Path

from kzp_lab06.analysis import make_summary
from kzp_lab06.loader import load_records
from kzp_lab06.reporting import format_duration, format_report, write_report

EXPECTED = """Фонотека — звіт (варіант 13)
Записів: 8
Треків понад 180 с: 7
  - Океан Ельзи – Відпусти (243 с)
  - Скрябін – Кохана (215 с)
  - ONUKA – Вселенная (218 с)
  - Океан Ельзи – Без бою (300 с)
  - KAZKA – Плакала (218 с)
  - Скрябін – Кохана (230 с)
  - Гурт «Перевірка» – Пісня, що має "лапки" (201 с)
Тривалість за виконавцем, с:
  Jamala: 180
  KAZKA: 218
  ONUKA: 218
  Гурт «Перевірка»: 201
  Океан Ельзи: 543
  Скрябін: 445
Жанри (3): електроніка, поп, рок
Найдовший трек: Океан Ельзи – Без бою (300 с), 5:00
Загальна тривалість: 1805 с (30:05)
"""


def test_full_report_text(sample_csv: Path) -> None:
    """Повний текст звіту на контрольному наборі."""
    assert format_report(make_summary(load_records(sample_csv))) == EXPECTED


def test_report_does_not_depend_on_source_order(sample_csv: Path) -> None:
    """Розділи словника й множини стабільні за будь-якого порядку записів."""
    records = load_records(sample_csv)
    straight = format_report(make_summary(records)).splitlines()
    reverse = format_report(make_summary(list(reversed(records)))).splitlines()
    tail = slice(11, None)  # усе після списку відібраних треків
    assert straight[tail] == reverse[tail]


def test_empty_report() -> None:
    """Порожній набір дає звіт без помилок."""
    text = format_report(make_summary([]))
    assert "Записів: 0" in text
    assert "Жанри (0): немає" in text
    assert "Найдовший трек: немає даних" in text
    assert "Загальна тривалість: 0 с (0:00)" in text


def test_format_duration() -> None:
    """Секунди як хв:сс."""
    assert format_duration(0) == "0:00"
    assert format_duration(65) == "1:05"
    assert format_duration(1805) == "30:05"


def test_write_report_creates_dirs_and_uses_utf8(tmp_path: Path) -> None:
    """Каталог створюється, текст записується в UTF-8 з \\n."""
    output = tmp_path / "nested" / "report.txt"
    write_report(output, "Готово\nдругий рядок\n")
    assert output.read_bytes() == "Готово\nдругий рядок\n".encode()
