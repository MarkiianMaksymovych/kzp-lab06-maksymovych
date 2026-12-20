"""Обчислення над записами фонотеки. Модуль не відкриває файлів."""

from typing import TypedDict

from .loader import Track

LONG_TRACK_THRESHOLD = 180
NUMERIC_FIELDS = ("duration",)


class Summary(TypedDict):
    """Усі показники звіту варіанта 13."""

    count: int
    threshold: int
    long_tracks: list[Track]
    duration_by_performer: dict[str, int]
    genres: list[str]
    longest: Track | None
    total_duration: int


def long_tracks(records: list[Track], threshold: int = LONG_TRACK_THRESHOLD) -> list[Track]:
    """Відбір: треки з тривалістю строго більшою за поріг, у порядку файла."""
    return [record for record in records if record["duration"] > threshold]


def duration_by_performer(records: list[Track]) -> dict[str, int]:
    """Словник: сумарна тривалість за виконавцем, ключі за абеткою."""
    performers = {record["performer"] for record in records}
    return {
        performer: sum(record["duration"] for record in records if record["performer"] == performer)
        for performer in sorted(performers)
    }


def genres(records: list[Track]) -> set[str]:
    """Множина: унікальні жанри."""
    return {record["genre"] for record in records}


def longest_track(records: list[Track]) -> Track | None:
    """Найдовший трек; за однакової тривалості — перший у файлі; None для порожнього входу."""
    return max(records, key=lambda record: record["duration"], default=None)


def total_duration(records: list[Track]) -> int:
    """Загальна тривалість усіх треків, с."""
    return sum(record["duration"] for record in records)


def summarize(
    records: list[Track],
    *metrics: str,
    minimum_duration: int = 0,
    **labels: str,
) -> dict[str, object]:
    """Обчислює вибрані числові метрики для треків не коротших за мінімум.

    ``metrics`` — кортеж назв числових полів, ``labels`` — словник підписів
    для них. Невідома метрика дає ValueError; порожній відбір дає 0 для
    кожної відомої метрики.
    """
    unknown = [metric for metric in metrics if metric not in NUMERIC_FIELDS]
    if unknown:
        raise ValueError(f"Невідома метрика: {', '.join(unknown)}")
    selected = [record for record in records if record["duration"] >= minimum_duration]
    result: dict[str, object] = {"count": len(selected)}
    for metric in metrics:
        result[labels.get(metric, metric)] = sum(int(record[metric]) for record in selected)
    return result


def make_summary(records: list[Track], threshold: int = LONG_TRACK_THRESHOLD) -> Summary:
    """Збирає всі показники звіту варіанта 13 в один словник."""
    return Summary(
        count=len(records),
        threshold=threshold,
        long_tracks=long_tracks(records, threshold),
        duration_by_performer=duration_by_performer(records),
        genres=sorted(genres(records)),
        longest=longest_track(records),
        total_duration=total_duration(records),
    )
