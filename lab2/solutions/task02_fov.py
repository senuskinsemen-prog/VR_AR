# -*- coding: utf-8 -*-
"""Задание 2. Поле зрения (FOV) гарнитуры (базовый уровень)."""
from __future__ import annotations


def in_fov(angle: float, fov: float) -> bool:
    """Проверяет, попадает ли объект в поле зрения гарнитуры.

    Args:
        angle: угол объекта относительно центра взгляда, градусы.
        fov: полный угол обзора гарнитуры, градусы.

    Returns:
        True, если объект не выходит за половину FOV в каждую сторону.
    """
    return abs(angle) <= fov / 2


def main() -> None:
    """Проверка углов 10, 45 и 60 градусов при FOV 110 градусов."""
    fov = 110
    for angle in (10, 45, 60):
        print(f"угол {angle}° при FOV {fov}° -> {in_fov(angle, fov)}")


if __name__ == "__main__":
    main()
