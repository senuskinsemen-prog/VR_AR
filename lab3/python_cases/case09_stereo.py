# -*- coding: utf-8 -*-
"""Кейс 9. Стереокамеры: позиции левого и правого глаза."""
from __future__ import annotations

import numpy as np

IPD_M = 0.065          # межзрачковое расстояние, метры
HEAD_POSITION = np.array([0.0, -2.0, 1.6])
RIGHT = np.array([1.0, 0.0, 0.0])   # локальная ось «вправо»


def eye_positions(head: np.ndarray, ipd: float, right: np.ndarray) -> tuple:
    """Считает позиции камер левого и правого глаза.

    Камеры смещаются от центра головы на ±IPD/2 вдоль локальной оси «вправо».

    Args:
        head: позиция головы (x, y, z).
        ipd: межзрачковое расстояние в метрах.
        right: единичный вектор локальной оси «вправо».

    Returns:
        Кортеж (позиция левого глаза, позиция правого глаза).
    """
    offset = right * (ipd / 2.0)
    return head - offset, head + offset


def main() -> None:
    """Расчёт и проверка расстояния между камерами."""
    left, right_eye = eye_positions(HEAD_POSITION, IPD_M, RIGHT)
    print(f"Левый глаз:  {left}")
    print(f"Правый глаз: {right_eye}")
    print(f"Расстояние между камерами: {np.linalg.norm(right_eye - left):.3f} м")


if __name__ == "__main__":
    main()
