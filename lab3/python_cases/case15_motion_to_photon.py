# -*- coding: utf-8 -*-
"""Кейс 15. Задержка motion-to-photon по этапам конвейера."""
from __future__ import annotations

LIMIT_MS = 20.0

STAGES = {
    "Датчик (трекинг)": 2.0,
    "Обработка": 3.0,
    "Рендер": 11.0,
    "Вывод на дисплей": 4.0,
}


def total_latency(stages: dict) -> float:
    """Суммирует задержки всех этапов конвейера."""
    return sum(stages.values())


def main() -> None:
    """Вывод задержек по этапам и итоговой проверки."""
    for stage, ms in STAGES.items():
        print(f"{stage}: {ms} мс")

    total = total_latency(STAGES)
    print(f"Суммарная задержка motion-to-photon: {total} мс")
    print(f"Комфортно (< {LIMIT_MS:g} мс)? {total < LIMIT_MS}")


if __name__ == "__main__":
    main()
