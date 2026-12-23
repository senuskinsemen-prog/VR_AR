# -*- coding: utf-8 -*-
"""Кейс 1. Создание примитива для VR-сцены.

Запуск: blender -b -P case01_cube.py
"""
import bpy


def main() -> None:
    """Создаёт куб, переименовывает его и ставит на высоту 1 м."""
    bpy.ops.wm.read_factory_settings(use_empty=True)

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.0))
    obj = bpy.context.active_object
    obj.name = "VR_Cube"

    print(f"Создан объект: {obj.name}")
    print(f"Вершин: {len(obj.data.vertices)}")


if __name__ == "__main__":
    main()
