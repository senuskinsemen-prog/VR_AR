# -*- coding: utf-8 -*-
"""Кейс 7. Анимация вращения (ключевые кадры).

Запуск: blender -b -P case07_keyframes.py
"""
import math

import bpy

START_FRAME = 1
END_FRAME = 60
TURNS = 1.0


def main() -> None:
    """Анимирует полный оборот куба вокруг оси Z за 60 кадров."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.0))
    obj = bpy.context.active_object
    obj.name = "VR_Cube"

    scene.frame_start = START_FRAME
    scene.frame_end = END_FRAME

    obj.rotation_euler = (0.0, 0.0, 0.0)
    obj.keyframe_insert(data_path="rotation_euler", frame=START_FRAME)

    obj.rotation_euler = (0.0, 0.0, TURNS * 2.0 * math.pi)
    obj.keyframe_insert(data_path="rotation_euler", frame=END_FRAME)

    action = obj.animation_data.action
    frames = {
        kp.co[0]
        for fcurve in action.fcurves
        for kp in fcurve.keyframe_points
    }
    keys = len(frames)

    print(f"Анимация: кадры {scene.frame_start} - {scene.frame_end}")
    print(f"Ключевых кадров вставлено: {keys}")


if __name__ == "__main__":
    main()
