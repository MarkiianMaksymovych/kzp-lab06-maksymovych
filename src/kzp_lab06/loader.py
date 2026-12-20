"""Читання CSV фонотеки та перетворення рядків на типізовані записи."""

import csv
from pathlib import Path
from typing import TypedDict

from .errors import DataError

REQUIRED_FIELDS = ("performer", "title", "album", "duration", "genre")
TEXT_FIELDS = ("performer", "title", "album", "genre")


class Track(TypedDict):
    """Типізований запис треку після перетворення."""

    performer: str
    title: str
    album: str
    duration: int
    genre: str


def _normalize(value: str) -> str:
    """Прибирає зайві пробіли всередині й на краях тексту."""
    return " ".join(value.split())


def _text(row: dict[str, str], field: str, row_number: int) -> str:
    """Повертає непорожнє нормалізоване текстове поле."""
    raw = row.get(field)
    if raw is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля {field}")
    text = _normalize(raw)
    if not text:
        raise DataError(f"Рядок {row_number}: поле {field} порожнє")
    return text


def _duration(row: dict[str, str], row_number: int) -> int:
    """Перетворює тривалість на ціле додатне число секунд."""
    raw = row.get("duration")
    if raw is None:
        raise DataError(f"Рядок {row_number}: відсутнє значення поля duration")
    try:
        duration = int(raw.strip())
    except ValueError as error:
        raise DataError(
            f"Рядок {row_number}: поле duration має бути цілим числом, отримано {raw!r}"
        ) from error
    if duration <= 0:
        raise DataError(f"Рядок {row_number}: поле duration має бути більшим за 0")
    return duration


def parse_row(row: dict[str, str], row_number: int) -> Track:
    """Перетворює один рядок CSV на типізований запис."""
    if None in row:
        # DictReader кладе зайві значення рядка під ключ None.
        raise DataError(f"Рядок {row_number}: зайві значення поза заголовком")
    performer, title, album, genre = (_text(row, field, row_number) for field in TEXT_FIELDS)
    return Track(
        performer=performer,
        title=title,
        album=album,
        duration=_duration(row, row_number),
        genre=genre.lower(),
    )


def _check_header(fieldnames: list[str] | None) -> None:
    """Перевіряє, що заголовок містить рівно обов'язкові стовпці."""
    if fieldnames is None:
        raise DataError("CSV порожній: немає заголовка")
    names = [name.strip() for name in fieldnames]
    missing = [field for field in REQUIRED_FIELDS if field not in names]
    if missing:
        raise DataError(f"У заголовку відсутні стовпці: {', '.join(missing)}")
    extra = sorted(set(names) - set(REQUIRED_FIELDS))
    if extra:
        raise DataError(f"У заголовку зайві стовпці: {', '.join(extra)}")


def load_records(path: Path) -> list[Track]:
    """Читає CSV (UTF-8) і повертає список записів у порядку файла.

    Файл лише із заголовком дає порожній список. Файл без заголовка,
    хибний стовпець або значення дають DataError із номером рядка.
    Вхідний файл не змінюється.
    """
    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            reader = csv.DictReader(source)
            _check_header(reader.fieldnames)
            # Рядок 1 — заголовок, тому записи нумеруються з 2.
            return [parse_row(row, row_number) for row_number, row in enumerate(reader, start=2)]
    except OSError as error:
        raise DataError(f"Не вдалося прочитати файл: {path}") from error
    except UnicodeDecodeError as error:
        raise DataError(f"Файл не в кодуванні UTF-8: {path}") from error
