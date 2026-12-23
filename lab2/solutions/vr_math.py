# -*- coding: utf-8 -*-
"""Общие математические примитивы для задач лабораторной работы 2.

Модуль вынесен отдельно, потому что одни и те же операции
(расстояние, нормализация, перевод углов, интерполяция) нужны
сразу в нескольких задачах: 3, 5, 6, 11, 12.
"""
from __future__ import annotations

import math
from typing import Sequence, Tuple

Vector3 = Sequence[float]


def distance(p1: Vector3, p2: Vector3) -> float:
    """Евклидово расстояние между двумя точками в 3D."""
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(p1, p2)))


def normalize(v: Vector3) -> Tuple[float, ...]:
    """Приводит 3D-вектор к единичной длине."""
    length = math.sqrt(sum(x * x for x in v))
    if length == 0:
        return tuple(0.0 for _ in v)
    return tuple(x / length for x in v)


def to_radians(deg: float) -> float:
    """Переводит градусы в радианы."""
    return deg * math.pi / 180.0


def lerp(a: float, b: float, t: float) -> float:
    """Линейная интерполяция между a и b; t лежит в диапазоне 0..1."""
    if t <= 0:
        return a
    if t >= 1:
        return b
    return a + (b - a) * t
