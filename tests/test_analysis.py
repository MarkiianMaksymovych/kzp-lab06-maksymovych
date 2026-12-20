"""Тести функцій аналізу."""

import pytest

from kzp_lab06.analysis import (
    duration_by_performer,
    genres,
    long_tracks,
    longest_track,
    make_summary,
    summarize,
    total_duration,
)
from kzp_lab06.loader import Track


def track(performer: str, title: str, duration: int, genre: str = "рок") -> Track:
    """Будує запис для тестів."""
    return Track(performer=performer, title=title, album="Альбом", duration=duration, genre=genre)


RECORDS = [
    track("Океан Ельзи", "Відпусти", 243),
    track("Скрябін", "Кохана", 215),
    track("Jamala", "1944", 180, "поп"),
    track("Океан Ельзи", "Без бою", 300),
    track("KAZKA", "Плакала", 218, "поп"),
]


def test_filter_is_strict_on_boundary() -> None:
    """180 с не проходить відбір «понад 180», 181 с проходить."""
    titles = [record["title"] for record in long_tracks(RECORDS)]
    assert "1944" not in titles
    assert long_tracks([track("A", "B", 181)]) == [track("A", "B", 181)]


def test_filter_keeps_file_order() -> None:
    """Відбір зберігає порядок вхідних записів."""
    assert [r["title"] for r in long_tracks(RECORDS)] == [
        "Відпусти",
        "Кохана",
        "Без бою",
        "Плакала",
    ]


def test_empty_selection() -> None:
    """Поріг, вищий за всі треки, дає порожній відбір."""
    assert long_tracks(RECORDS, threshold=400) == []


def test_duration_by_performer_sorted() -> None:
    """Суми за виконавцем; ключі за абеткою незалежно від порядку входу."""
    result = duration_by_performer(RECORDS)
    assert result == {"Jamala": 180, "KAZKA": 218, "Океан Ельзи": 543, "Скрябін": 215}
    assert list(result) == sorted(result)
    assert duration_by_performer(list(reversed(RECORDS))) == result


def test_genres_are_unique() -> None:
    """Дубльовані жанри дають одне значення множини."""
    assert genres(RECORDS) == {"рок", "поп"}


def test_longest_and_total() -> None:
    """Найдовший трек і загальна тривалість."""
    assert longest_track(RECORDS)["title"] == "Без бою"
    assert total_duration(RECORDS) == 1156


def test_longest_tie_returns_first() -> None:
    """За однакової тривалості повертається перший трек."""
    tie = [track("A", "Перший", 218), track("B", "Другий", 218)]
    assert longest_track(tie)["title"] == "Перший"


def test_empty_input() -> None:
    """Порожній вхід: порожні колекції, None і нулі."""
    assert long_tracks([]) == []
    assert duration_by_performer([]) == {}
    assert genres([]) == set()
    assert longest_track([]) is None
    assert total_duration([]) == 0


def test_summarize_args_default_and_kwargs() -> None:
    """*metrics, типовий minimum_duration і **labels."""
    assert summarize(RECORDS, "duration", duration="Тривалість") == {
        "count": 5,
        "Тривалість": 1156,
    }
    assert summarize(RECORDS, "duration", minimum_duration=240) == {"count": 2, "duration": 543}
    assert summarize(RECORDS) == {"count": 5}


def test_summarize_empty_selection_gives_zero() -> None:
    """Якщо все відсіяно, метрика є і дорівнює 0."""
    assert summarize(RECORDS, "duration", minimum_duration=1000) == {"count": 0, "duration": 0}


def test_summarize_rejects_unknown_metric() -> None:
    """Невідома метрика — явна ValueError, а не неповний звіт."""
    with pytest.raises(ValueError, match="Невідома метрика: genre"):
        summarize(RECORDS, "genre")


def test_make_summary() -> None:
    """Повний підсумок варіанта 13."""
    summary = make_summary(RECORDS)
    assert summary["count"] == 5
    assert len(summary["long_tracks"]) == 4
    assert summary["genres"] == ["поп", "рок"]
    assert summary["total_duration"] == 1156
