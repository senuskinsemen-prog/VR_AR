# -*- coding: utf-8 -*-
"""Задание 3. Расстояние между точками в 3D-пространстве (средний)."""
from __future__ import annotations

from vr_math import distance


def main() -> None:
    """Расстояние от начала координат до точки (1, 2, 2)."""
    print(f"Расстояние: {distance((0, 0, 0), (1, 2, 2))}")


if __name__ == "__main__":
    main()
