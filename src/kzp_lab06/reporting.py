"""Формування та запис текстового звіту. Модуль не читає CSV."""

from pathlib import Path

from .analysis import Summary
from .loader import Track


def format_duration(seconds: int) -> str:
    """Форматує секунди як хв:сс, наприклад 300 → 5:00."""
    minutes, rest = divmod(seconds, 60)
    return f"{minutes}:{rest:02d}"


def _track_line(track: Track) -> str:
    """Рядок «виконавець – назва (N с)»."""
    return f"{track['performer']} – {track['title']} ({track['duration']} с)"


def format_report(summary: Summary) -> str:
    """Форматує підсумок у детермінований текстовий звіт (рядки з \\n)."""
    long_list = summary["long_tracks"]
    by_performer = summary["duration_by_performer"]
    genre_list = summary["genres"]
    longest = summary["longest"]
    total = summary["total_duration"]

    lines = [
        "Фонотека — звіт (варіант 13)",
        f"Записів: {summary['count']}",
        f"Треків понад {summary['threshold']} с: {len(long_list)}",
    ]
    lines += [f"  - {_track_line(track)}" for track in long_list]
    lines.append("Тривалість за виконавцем, с:")
    lines += [f"  {performer}: {seconds}" for performer, seconds in sorted(by_performer.items())]
    lines.append(f"Жанри ({len(genre_list)}): {', '.join(sorted(genre_list)) or 'немає'}")
    if longest is None:
        lines.append("Найдовший трек: немає даних")
    else:
        lines.append(
            f"Найдовший трек: {_track_line(longest)}, {format_duration(longest['duration'])}"
        )
    lines.append(f"Загальна тривалість: {total} с ({format_duration(total)})")
    return "\n".join(lines) + "\n"


def write_report(path: Path, text: str) -> None:
    """Створює каталог і записує звіт у файл UTF-8 з роздільником \\n."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as target:
        target.write(text)
