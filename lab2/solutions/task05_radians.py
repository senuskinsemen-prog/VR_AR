# -*- coding: utf-8 -*-
"""Задание 5. Перевод градусов в радианы (базовый уровень)."""
from __future__ import annotations

from vr_math import to_radians


def main() -> None:
    """Перевод 0, 90 и 180 градусов."""
    for deg in (0, 90, 180):
        print(f"{deg}° = {round(to_radians(deg), 3)} рад")


if __name__ == "__main__":
    main()
