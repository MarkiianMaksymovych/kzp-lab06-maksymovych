"""Тести читання та перетворення CSV."""

from pathlib import Path

import pytest

from kzp_lab06.errors import DataError
from kzp_lab06.loader import load_records

from .conftest import HEADER


def test_loads_typed_records(sample_csv: Path) -> None:
    """Коректний файл дає 8 записів із цілою тривалістю."""
    records = load_records(sample_csv)
    assert len(records) == 8
    assert records[0] == {
        "performer": "Океан Ельзи",
        "title": "Відпусти",
        "album": "Земля",
        "duration": 243,
        "genre": "рок",
    }
    assert all(isinstance(record["duration"], int) for record in records)


def test_comma_and_quotes_inside_field(sample_csv: Path) -> None:
    """Поле з комою й подвоєними лапками читається як одне значення."""
    records = load_records(sample_csv)
    assert records[-1]["title"] == 'Пісня, що має "лапки"'


def test_text_is_normalized(write_csv) -> None:
    """Пробіли прибираються, жанр переводиться в нижній регістр."""
    path = write_csv(HEADER + "  Океан   Ельзи ,Відпусти,Земля, 243 , Рок \n")
    record = load_records(path)[0]
    assert record["performer"] == "Океан Ельзи"
    assert record["duration"] == 243
    assert record["genre"] == "рок"


def test_header_only_gives_empty_list(write_csv) -> None:
    """Файл лише із заголовком — коректний порожній набір."""
    assert load_records(write_csv(HEADER)) == []


def test_empty_file_is_error(write_csv) -> None:
    """Файл без заголовка — помилка даних."""
    with pytest.raises(DataError, match="немає заголовка"):
        load_records(write_csv(""))


def test_missing_column(write_csv) -> None:
    """Відсутній стовпець називається в повідомленні."""
    with pytest.raises(DataError, match="відсутні стовпці: genre"):
        load_records(write_csv("performer,title,album,duration\nA,B,C,200\n"))


def test_extra_column(write_csv) -> None:
    """Зайвий стовпець відхиляється."""
    with pytest.raises(DataError, match="зайві стовпці: year"):
        load_records(write_csv("performer,title,album,duration,genre,year\nA,B,C,200,рок,2020\n"))


def test_bad_number_keeps_row_field_and_cause(write_csv) -> None:
    """Хибне число: номер рядка, назва поля і ValueError як першопричина."""
    path = write_csv(HEADER + "A,B,C,200,рок\nD,E,F,хвилина,поп\n")
    with pytest.raises(DataError, match="Рядок 3: поле duration") as info:
        load_records(path)
    assert isinstance(info.value.__cause__, ValueError)


@pytest.mark.parametrize("value", ["0", "-5"])
def test_zero_and_negative_duration(write_csv, value: str) -> None:
    """Нульова й від'ємна тривалість заборонені."""
    with pytest.raises(DataError, match="більшим за 0"):
        load_records(write_csv(HEADER + f"A,B,C,{value},рок\n"))


def test_missing_value_in_row(write_csv) -> None:
    """Короткий рядок: значення поля genre відсутнє."""
    with pytest.raises(DataError, match="Рядок 2: відсутнє значення поля genre"):
        load_records(write_csv(HEADER + "A,B,C,200\n"))


def test_empty_text_value(write_csv) -> None:
    """Порожнє текстове поле відхиляється."""
    with pytest.raises(DataError, match="поле album порожнє"):
        load_records(write_csv(HEADER + "A,B, ,200,рок\n"))


def test_extra_values_in_row(write_csv) -> None:
    """Зайві значення поза заголовком відхиляються."""
    with pytest.raises(DataError, match="зайві значення"):
        load_records(write_csv(HEADER + "A,B,C,200,рок,ще\n"))


def test_missing_file_keeps_cause(tmp_path: Path) -> None:
    """Відсутній файл: першопричина FileNotFoundError."""
    with pytest.raises(DataError, match="Не вдалося прочитати") as info:
        load_records(tmp_path / "nope.csv")
    assert isinstance(info.value.__cause__, FileNotFoundError)


def test_not_utf8_file(tmp_path: Path) -> None:
    """Файл не в UTF-8 дає зрозумілу помилку."""
    path = tmp_path / "cp1251.csv"
    path.write_bytes((HEADER + "Скрябін,Кохана,Тихий океан,215,рок\n").encode("cp1251"))
    with pytest.raises(DataError, match="UTF-8"):
        load_records(path)


def test_input_file_is_not_modified(sample_csv: Path) -> None:
    """Читання не змінює вхідний файл."""
    before = sample_csv.read_bytes()
    load_records(sample_csv)
    assert sample_csv.read_bytes() == before
