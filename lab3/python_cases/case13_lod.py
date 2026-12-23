# -*- coding: utf-8 -*-
"""Кейс 13. Выбор уровня детализации (LOD) по расстоянию."""
from __future__ import annotations

LOD1_LIMIT_M = 5.0
LOD2_LIMIT_M = 20.0
CULL_LIMIT_M = 50.0


def pick_lod(distance_m: float) -> str:
    """Возвращает уровень детализации для объекта на заданном расстоянии."""
    if distance_m <= LOD1_LIMIT_M:
        return "LOD0 (высокая детализация)"
    if distance_m <= LOD2_LIMIT_M:
        return "LOD1 (средняя)"
    if distance_m <= CULL_LIMIT_M:
        return "LOD2 (низкая)"
    return "culled (не рендерится)"


def main() -> None:
    """Проверка порогов на расстояниях 2, 10, 35 и 80 м."""
    for distance_m in (2, 10, 35, 80):
        print(f"{distance_m:3d} м -> {pick_lod(distance_m)}")


if __name__ == "__main__":
    main()
