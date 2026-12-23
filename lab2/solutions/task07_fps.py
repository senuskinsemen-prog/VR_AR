# -*- coding: utf-8 -*-
"""Задание 7. Частота кадров (FPS) (средний уровень)."""
from __future__ import annotations

from typing import Tuple


def fps_ok(frames: int, seconds: float, target: float = 90.0) -> Tuple[float, bool]:
    """Считает FPS и проверяет, достаточно ли его для комфортного VR.

    Args:
        frames: число отрисованных кадров.
        seconds: длительность замера, секунды.
        target: целевая частота кадров, по умолчанию 90.

    Returns:
        Кортеж (fps, достаточно ли fps).
    """
    fps = frames / seconds
    return fps, fps >= target


def main() -> None:
    """Проверка: 540 кадров за 6 секунд."""
    fps, ok = fps_ok(540, 6)
    print(f"FPS = {fps}, комфортно для VR: {ok}")


if __name__ == "__main__":
    main()
