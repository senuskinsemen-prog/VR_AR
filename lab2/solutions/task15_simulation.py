# -*- coding: utf-8 -*-
"""Задание 15. Мини-симуляция движения объекта (продвинутый)."""
from __future__ import annotations

SPEED = 2.0          # единиц в секунду
FPS = 90             # частота кадров
FRAMES = 3


def simulate(speed: float = SPEED, fps: int = FPS, frames: int = FRAMES) -> None:
    """Обновляет позицию объекта на каждом кадре игрового цикла."""
    dt = 1.0 / fps
    position = 0.0
    for frame in range(1, frames + 1):
        position += speed * dt
        print(f"Кадр {frame}: позиция = {position:.4f}")


def main() -> None:
    """Вывод позиции после первых трёх кадров."""
    simulate()


if __name__ == "__main__":
    main()
