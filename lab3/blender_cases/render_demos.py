# -*- coding: utf-8 -*-
"""Демонстрационные рендеры для отчёта по лабораторной работе 3.

Запуск: blender -b -P render_demos.py
"""
import math
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "renders")


def setup_environment() -> None:
    """Пол, свет, камера и фон для наглядного рендера."""
    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
    ground = bpy.context.active_object
    mat = bpy.data.materials.new("Ground")
    mat.use_nodes = True
    mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.82, 0.8, 1)
    ground.data.materials.append(mat)

    bpy.ops.object.light_add(type='SUN', location=(4, -4, 8))
    sun = bpy.context.active_object
    sun.data.energy = 4.0
    sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(52), 0, math.radians(35))

    bpy.ops.object.light_add(type='AREA', location=(-6, -6, 5))
    fill = bpy.context.active_object
    fill.data.energy = 400
    fill.data.size = 8

    bpy.ops.object.camera_add(location=(8.0, -11.0, 7.5))
    cam = bpy.context.active_object
    cam.data.lens = 38
    target = bpy.data.objects.new("CamTarget", None)
    target.location = (0, 0, 0.6)
    bpy.context.collection.objects.link(target)
    track = cam.constraints.new('TRACK_TO')
    track.target = target
    track.track_axis = 'TRACK_NEGATIVE_Z'
    track.up_axis = 'UP_Y'
    bpy.context.scene.camera = cam

    world = bpy.data.worlds[0] if bpy.data.worlds else bpy.data.worlds.new("World")
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.85, 0.95, 1)


def render_to(path: str) -> None:
    """Рендер текущей сцены в PNG."""
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 1000
    scene.render.resolution_y = 750
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def demo_cube() -> None:
    """Кейсы 1–2: синий PBR-куб на высоте 1 м."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 1.0))
    cube = bpy.context.active_object
    cube.name = "VR_Cube"

    mat = bpy.data.materials.new("VR_Material")
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (0.05, 0.25, 0.85, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.3
    cube.data.materials.append(mat)

    setup_environment()
    bpy.data.objects["Camera"].location = (3.2, -4.6, 2.9)
    bpy.data.objects["CamTarget"].location = (0, 0, 0.95)
    render_to(os.path.join(OUT_DIR, "case01_cube.png"))


def demo_grid() -> None:
    """Кейс 5: сетка 5×5 кубов с шагом 2 м."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    colors = [(0.10, 0.35, 0.85, 1.0), (0.95, 0.55, 0.12, 1.0)]
    for row in range(5):
        for col in range(5):
            bpy.ops.mesh.primitive_cube_add(
                size=1.0, location=(col * 2.0 - 4.0, row * 2.0 - 4.0, 0.5),
            )
            tile = bpy.context.active_object
            tile.name = f"Tile_{row}_{col}"
            mat = bpy.data.materials.new(f"Tile_{row}_{col}")
            mat.use_nodes = True
            mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = colors[(row + col) % 2]
            mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.45
            tile.data.materials.append(mat)
    setup_environment()
    render_to(os.path.join(OUT_DIR, "case05_grid.png"))


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    demo_cube()
    demo_grid()
