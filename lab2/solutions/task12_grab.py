# -*- coding: utf-8 -*-
"""Задание 12. Зона взаимодействия: можно ли взять объект (средний)."""
from __future__ import annotations

from vr_math import Vector3, distance


def can_grab(hand: Vector3, obj: Vector3, reach: float = 0.3) -> bool:
    """Проверяет, дотягивается ли рука до объекта.

    Args:
        hand: позиция руки.
        obj: позиция объекта.
        reach: радиус досягаемости, метры.
    """
    return distance(hand, obj) <= reach


def main() -> None:
    """Проверка на близком и далёком объектах."""
    hand = (0.0, 0.0, 0.0)
    print(can_grab(hand, (0.1, 0.1, 0.1)))   # близкий объект
    print(can_grab(hand, (1.0, 1.0, 1.0)))   # далёкий объект


if __name__ == "__main__":
    main()
