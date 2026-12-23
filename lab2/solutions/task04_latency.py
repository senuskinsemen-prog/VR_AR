# -*- coding: utf-8 -*-
"""Задание 4. Задержка motion-to-photon (средний уровень)."""
from __future__ import annotations

COMFORT_LIMIT_MS = 20.0


def latency_ok(ms: float) -> bool:
    """Проверяет, укладывается ли задержка в комфортный порог 20 мс."""
    return ms <= COMFORT_LIMIT_MS


def main() -> None:
    """Проверка значений 12, 20 и 35 мс."""
    for ms in (12, 20, 35):
        verdict = "комфортно" if latency_ok(ms) else "риск укачивания"
        print(f"{ms} мс -> {verdict}")


if __name__ == "__main__":
    main()
