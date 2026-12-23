# -*- coding: utf-8 -*-
"""Задание 11. Плавная анимация: линейная интерполяция (средний)."""
from __future__ import annotations

from vr_math import lerp


def main() -> None:
    """Позиция на отрезке от 0 до 10 при t = 0, 0.5 и 1."""
    for t in (0, 0.5, 1):
        print(f"t={t}: {lerp(0, 10, t)}")


if __name__ == "__main__":
    main()
