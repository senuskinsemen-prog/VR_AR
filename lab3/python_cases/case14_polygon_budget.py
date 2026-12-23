# -*- coding: utf-8 -*-
"""Кейс 14. Полигональный бюджет VR-сцены."""
from __future__ import annotations

SCENE_BUDGET = 1_000_000
TRIANGLES_PER_OBJECT = 8_000
SCENE_OBJECTS = 150


def max_objects(budget: int, per_object: int) -> int:
    """Максимум объектов, которые укладываются в бюджет."""
    return budget // per_object


def main() -> None:
    """Расчёт максимума объектов и проверка сцены из 150 объектов."""
    limit = max_objects(SCENE_BUDGET, TRIANGLES_PER_OBJECT)
    total = SCENE_OBJECTS * TRIANGLES_PER_OBJECT
    over_budget = total > SCENE_BUDGET

    print(f"Бюджет сцены: {SCENE_BUDGET:,} тр., на объект: {TRIANGLES_PER_OBJECT:,} тр.")
    print(f"Максимум объектов в бюджете: {limit}")
    verdict = "ПРЕВЫШЕН бюджет" if over_budget else "в бюджете"
    print(f"Сцена из {SCENE_OBJECTS} объектов = {total:,} тр. -> {verdict}")


if __name__ == "__main__":
    main()
