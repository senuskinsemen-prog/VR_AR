# -*- coding: utf-8 -*-
"""Кейс 10. Поле зрения (FOV) и размер объекта в кадре."""
from __future__ import annotations

import math

FOV_DEG = 100.0
DISTANCE_M = 5.0
OBJECT_WIDTH_M = 2.0


def visible_width(distance: float, fov_deg: float) -> float:
    """Ширина видимой области на заданном расстоянии.

    Формула: 2 · distance · tan(FOV / 2).
    """
    return 2.0 * distance * math.tan(math.radians(fov_deg) / 2.0)


def main() -> None:
    """Расчёт ширины области и доли кадра, занятой объектом."""
    width = visible_width(DISTANCE_M, FOV_DEG)
    share = OBJECT_WIDTH_M / width * 100.0
    print(f"FOV = {FOV_DEG} град, расстояние = {DISTANCE_M} м")
    print(f"Ширина видимой области: {width:.2f} м")
    print(f"Объект шириной {OBJECT_WIDTH_M} м занимает {share:.1f}% ширины кадра")


if __name__ == "__main__":
    main()
