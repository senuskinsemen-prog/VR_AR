# -*- coding: utf-8 -*-
"""Кейс 3. Настройка стереокамеры для VR (multiview).

Запуск: blender -b -P case03_stereo_camera.py
"""
import bpy

IPD_M = 0.065   # межзрачковое расстояние, метры


def main() -> None:
    """Включает стереоскопический рендер и задаёт IPD камеры."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene

    bpy.ops.object.camera_add(location=(0.0, -3.0, 1.6))
    cam = bpy.context.active_object
    cam.name = "VR_Camera"
    scene.camera = cam

    # Стереорежим сцены: кадр формируется отдельно для каждого глаза
    scene.render.use_multiview = True
    scene.render.views_format = 'STEREO_3D'

    # Если стереопары ещё нет — создаём её
    if len(scene.render.views) == 0:
        scene.render.views.new("left")
        scene.render.views.new("right")

    cam.data.stereo.interocular_distance = IPD_M

    print(f"Стерео включено: {scene.render.use_multiview}")
    print(f"Межзрачковое расстояние, м: {cam.data.stereo.interocular_distance:.3f}")


if __name__ == "__main__":
    main()
