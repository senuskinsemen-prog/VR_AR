# -*- coding: utf-8 -*-
"""Задание 6. Нормализация вектора направления (средний уровень)."""
from __future__ import annotations

from vr_math import normalize


def main() -> None:
    """Нормализация вектора (0, 3, 4)."""
    print(normalize((0, 3, 4)))


if __name__ == "__main__":
    main()
