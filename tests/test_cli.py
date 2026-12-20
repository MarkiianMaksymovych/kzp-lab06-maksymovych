"""Тести командного рядка та кодів завершення."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from kzp_lab06 import __version__
from kzp_lab06.cli import EXIT_DATA_ERROR, EXIT_OK, main

from .conftest import HEADER


def test_success(sample_csv: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Успіх: код 0, файл звіту створено, повідомлення в stdout."""
    output = tmp_path / "reports" / "summary.txt"
    assert main([str(sample_csv), str(output)]) == EXIT_OK
    assert output.read_text(encoding="utf-8").startswith("Фонотека — звіт")
    assert "Звіт записано" in capsys.readouterr().out


def test_broken_csv(write_csv, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Пошкоджений CSV: код 2, пояснення в stderr, звіт не створено."""
    path = write_csv(HEADER + "A,B,C,хвилина,рок\n")
    output = tmp_path / "out.txt"
    assert main([str(path), str(output)]) == EXIT_DATA_ERROR
    err = capsys.readouterr().err
    assert "Помилка даних: Рядок 2: поле duration" in err
    assert "Причина: ValueError" in err
    assert not output.exists()


def test_missing_column_code(write_csv, tmp_path: Path) -> None:
    """Відсутній стовпець теж дає код 2."""
    path = write_csv("performer,title\nA,B\n")
    assert main([str(path), str(tmp_path / "out.txt")]) == EXIT_DATA_ERROR


def test_threshold_option(sample_csv: Path, tmp_path: Path) -> None:
    """--threshold змінює поріг відбору; 400 с дає порожній відбір."""
    output = tmp_path / "out.txt"
    assert main([str(sample_csv), str(output), "--threshold", "400"]) == EXIT_OK
    assert "Треків понад 400 с: 0" in output.read_text(encoding="utf-8")


def test_version(capsys: pytest.CaptureFixture[str]) -> None:
    """--version виводить версію з метаданих пакета."""
    with pytest.raises(SystemExit) as info:
        main(["--version"])
    assert info.value.code == 0
    assert __version__ in capsys.readouterr().out


def test_module_entry_point(sample_csv: Path, tmp_path: Path) -> None:
    """python -m kzp_lab06.cli працює як окремий процес і повертає 0."""
    src = Path(__file__).resolve().parents[1] / "src"
    result = subprocess.run(
        [sys.executable, "-m", "kzp_lab06.cli", str(sample_csv), str(tmp_path / "r.txt")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONPATH": str(src), "PYTHONIOENCODING": "utf-8"},
        check=False,
    )
    assert result.returncode == EXIT_OK, result.stderr


def test_import_does_not_run_cli() -> None:
    """Імпорт модуля не запускає CLI і не потребує аргументів."""
    import importlib

    module = importlib.import_module("kzp_lab06.cli")
    assert callable(module.main)
