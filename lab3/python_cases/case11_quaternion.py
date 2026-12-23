# -*- coding: utf-8 -*-
"""Кейс 11. Кватернионы: поворот вектора взгляда."""
from __future__ import annotations

import math

import numpy as np


def quaternion_from_axis_angle(axis: np.ndarray, angle_rad: float) -> np.ndarray:
    """Строит кватернион (w, x, y, z) из оси и угла поворота."""
    axis = axis / np.linalg.norm(axis)
    half = angle_rad / 2.0
    return np.array([
        math.cos(half),
        *(axis * math.sin(half)),
    ])


def quaternion_to_matrix(q: np.ndarray) -> np.ndarray:
    """Преобразует кватернион (w, x, y, z) в матрицу поворота 3×3."""
    w, x, y, z = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
        [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
        [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
    ])


def main() -> None:
    """Поворот взгляда (0, 1, 0) на 90 градусов вокруг оси Z (yaw)."""
    q = quaternion_from_axis_angle(np.array([0.0, 0.0, 1.0]), math.radians(90))
    forward = np.array([0.0, 1.0, 0.0])
    rotated = quaternion_to_matrix(q) @ forward
    print(f"Кватернион (w,x,y,z): {np.round(q, 3)}")
    print(f"Вектор взгляда до поворота: {forward.astype(int).tolist()}")
    print(f"После поворота на 90 по Z: {np.round(rotated, 3)}")


if __name__ == "__main__":
    main()
