# -*- coding: utf-8 -*-
"""Кейс 6. Освещение VR-сцены (источник Sun).

Запуск: blender -b -P case06_sun.py
"""
import bpy

ENERGY = 4.0


def main() -> None:
    """Добавляет направленный источник света типа SUN."""
    bpy.ops.wm.read_factory_settings(use_empty=True)

    bpy.ops.object.light_add(type='SUN', location=(3.0, -3.0, 6.0))
    light = bpy.context.active_object
    light.name = "VR_Sun"
    light.data.energy = ENERGY
    light.rotation_euler = (0.6, 0.2, 0.4)

    print(f"Источник света: {light.name}")
    print(f"Тип: {light.data.type} | Мощность: {light.data.energy}")


if __name__ == "__main__":
    main()
