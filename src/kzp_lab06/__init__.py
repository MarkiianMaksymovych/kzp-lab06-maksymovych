"""Звіт фонотеки з CSV (КЗП, ЛР6, варіант 13).

Версія не записується в коді: вона береться з ``pyproject.toml``
через метадані встановленого пакета.
"""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("kzp-lab06")
except PackageNotFoundError:  # пакет не встановлено (запуск із сирців без pip install)
    __version__ = "0+unknown"

__all__ = ["__version__"]
