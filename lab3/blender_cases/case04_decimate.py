# -*- coding: utf-8 -*-
"""Кейс 4. Оптимизация меша под 90 FPS (модификатор Decimate).

Запуск: blender -b -P case04_decimate.py
"""
import bpy

SUBDIVISIONS = 4
RATIO = 0.25


def main() -> None:
    """Упрощает икосферу (20·4³ = 1280 треугольников) до 25% модификатором Decimate."""
    bpy.ops.wm.read_factory_settings(use_empty=True)

    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=SUBDIVISIONS, radius=1.0)
    obj = bpy.context.active_object
    obj.name = "VR_IcoSphere"

    before = len(obj.data.polygons)
    target = int(before * RATIO)

    mod = obj.modifiers.new(name="Decimate", type='DECIMATE')
    mod.ratio = RATIO

    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.modifier_apply(modifier=mod.name)

    print(f"Было треугольников: {before}")
    print(f"Целевое число (ratio {RATIO}): {target}")
    print(f"Стало треугольников: {len(obj.data.polygons)}")


if __name__ == "__main__":
    main()
