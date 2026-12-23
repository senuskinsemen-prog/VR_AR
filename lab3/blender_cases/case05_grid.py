# -*- coding: utf-8 -*-
"""Кейс 5. Инстансинг: расстановка объектов циклом.

Запуск: blender -b -P case05_grid.py
"""
import bpy

ROWS = 5
COLS = 5
STEP_M = 2.0


def main() -> None:
    """Строит сетку 5×5 из кубов оператором в цикле."""
    bpy.ops.wm.read_factory_settings(use_empty=True)

    created = 0
    for row in range(ROWS):
        for col in range(COLS):
            bpy.ops.mesh.primitive_cube_add(
                size=1.0,
                location=(col * STEP_M, row * STEP_M, 0.0),
            )
            tile = bpy.context.active_object
            tile.name = f"Tile_{row}_{col}"
            created += 1

    print(f"Создано объектов: {created}")


if __name__ == "__main__":
    main()
