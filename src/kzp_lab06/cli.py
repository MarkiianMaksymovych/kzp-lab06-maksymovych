"""Командний рядок: аргументи, запуск і межа обробки помилок."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .analysis import LONG_TRACK_THRESHOLD, make_summary
from .errors import DataError
from .loader import load_records
from .reporting import format_report, write_report

EXIT_OK = 0
EXIT_DATA_ERROR = 2


def _use_utf8() -> None:
    """Перемикає stdout і stderr на UTF-8 (консоль Windows може мати інше кодування)."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            # Потік підмінено (наприклад, у тестах) і він не підтримує reconfigure.
            continue


def build_parser() -> argparse.ArgumentParser:
    """Описує аргументи командного рядка."""
    parser = argparse.ArgumentParser(
        prog="kzp-lab06",
        description="Звіт фонотеки з CSV (варіант 13).",
    )
    parser.add_argument("input_csv", type=Path, help="вхідний CSV (UTF-8)")
    parser.add_argument("output_report", type=Path, help="файл текстового звіту")
    parser.add_argument(
        "--threshold",
        type=int,
        default=LONG_TRACK_THRESHOLD,
        help=f"поріг відбору, с (за замовчуванням {LONG_TRACK_THRESHOLD})",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Читає CSV, будує звіт і записує його. Повертає код завершення."""
    _use_utf8()
    args = build_parser().parse_args(argv)
    try:
        records = load_records(args.input_csv)
        report = format_report(make_summary(records, args.threshold))
        write_report(args.output_report, report)
    except DataError as error:
        print(f"Помилка даних: {error}", file=sys.stderr)
        if error.__cause__ is not None:
            print(f"Причина: {error.__cause__!r}", file=sys.stderr)
        return EXIT_DATA_ERROR
    except OSError as error:
        print(f"Не вдалося записати звіт: {error}", file=sys.stderr)
        return EXIT_DATA_ERROR
    print(f"Звіт записано: {args.output_report} (записів: {len(records)})")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
