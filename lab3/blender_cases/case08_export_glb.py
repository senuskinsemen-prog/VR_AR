# -*- coding: utf-8 -*-
"""Кейс 8. Экспорт сцены в glTF (GLB) для VR-движка.

Запуск: blender -b -P case08_export_glb.py
"""
import os

import bpy

OUT_PATH = "/tmp/vr_scene.glb"


def build_scene() -> None:
    """Собирает минимальную VR-сцену: пол, куб, свет и камеру."""
    bpy.ops.wm.read_factory_settings(use_empty=True)

    bpy.ops.mesh.primitive_plane_add(size=10.0)
    bpy.context.active_object.name = "VR_Floor"

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.5))
    bpy.context.active_object.name = "VR_Cube"

    bpy.ops.object.light_add(type='SUN', location=(3.0, -3.0, 6.0))
    bpy.context.active_object.name = "VR_Sun"

    bpy.ops.object.camera_add(location=(3.0, -4.0, 2.5))
    bpy.context.active_object.name = "VR_Camera"


def main() -> None:
    """Экспортирует сцену в бинарный glTF (.glb)."""
    build_scene()

    bpy.ops.export_scene.gltf(
        filepath=OUT_PATH,
        export_format='GLB',
        export_apply=True,
    )

    size_kb = os.path.getsize(OUT_PATH) / 1024
    print(f"Экспортировано в: {OUT_PATH}")
    print(f"Размер файла: {size_kb:.1f} КБ")


if __name__ == "__main__":
    main()
