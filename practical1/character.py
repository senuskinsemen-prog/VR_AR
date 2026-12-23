# -*- coding: utf-8 -*-
"""Практикум 1. Процедурная сборка персонажа-робота в Blender (bpy).

Запуск в Blender: Scripting → New → вставить код → Run Script (Alt+P).
Запуск из консоли: blender -b -P character.py

Персонаж собран из примитивов: кубы (корпус, голова), сферы (глаза, антенна,
плечи), цилиндры (руки, ноги, шея), тор (грудное кольцо), конус (антенна).
Использовано 5 материалов, модификаторы Bevel и Subdivision Surface.
"""
import math
import os

import bpy


# ====================== ИНСТРУМЕНТАРИЙ ======================
def clear_scene() -> None:
    """Очищает сцену и освобождает неиспользуемые данные."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for coll in (bpy.data.meshes, bpy.data.materials):
        for block in list(coll):
            coll.remove(block)


def _set_emission(bsdf, color: tuple, strength: float) -> None:
    """Ставит свечение в Principled BSDF (совместимо с Blender 3.x и 4.x)."""
    for name in ("Emission Color", "Emission"):
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = (*color, 1.0)
            break
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = strength


def make_material(name, color, metallic=0.0, roughness=0.6, emission=None):
    """Создаёт PBR-материал; color/emission — кортеж (r, g, b) в диапазоне 0..1."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission is not None:
        _set_emission(bsdf, emission, 5.0)
    return mat


def add_sphere(name, location, scale, material):
    """Сфера (UV Sphere) с гладким затенением."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def add_cube(name, location, scale, material, bevel=0.08):
    """Куб со скруглением (Bevel + Subdivision Surface)."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    mod_bevel = obj.modifiers.new("Bevel", 'BEVEL')
    mod_bevel.width = bevel
    mod_bevel.segments = 3
    mod_bevel.limit_method = 'ANGLE'
    obj.modifiers.new("Subdiv", 'SUBSURF').levels = 1
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def add_cylinder(name, location, radius, depth, material, rotation=(0, 0, 0)):
    """Цилиндр с гладкой боковой поверхностью."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=radius, depth=depth, location=location,
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rotation
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def add_cone(name, location, radius, depth, material, rotation=(0, 0, 0)):
    """Конус с гладким затенением."""
    bpy.ops.mesh.primitive_cone_add(
        vertices=32, radius1=radius, depth=depth, location=location,
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rotation
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def add_torus(name, location, major, minor, material, rotation=(0, 0, 0)):
    """Тор — грудное кольцо робота."""
    bpy.ops.mesh.primitive_torus_add(
        major_radius=major, minor_radius=minor, location=location,
        major_segments=48, minor_segments=12,
    )
    obj = bpy.context.active_object
    obj.name = name
    obj.rotation_euler = rotation
    bpy.ops.object.shade_smooth()
    obj.data.materials.append(material)
    return obj


def setup_scene(bg_color=(0.75, 0.85, 0.95), cam_location=(0, -7.5, 2.3), cam_pitch_deg=83):
    """Пол, два источника света, камера, фон, настройки рендера."""
    bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -0.02))
    ground = bpy.context.active_object
    ground.name = "Ground"
    ground.data.materials.append(make_material("Ground", (0.8, 0.84, 0.8), roughness=0.9))

    bpy.ops.object.light_add(type='AREA', location=(4, -4, 6))
    light_1 = bpy.context.active_object
    light_1.name = "Key_Light"
    light_1.data.energy = 900
    light_1.data.size = 6

    bpy.ops.object.light_add(type='AREA', location=(-5, -3, 3))
    light_2 = bpy.context.active_object
    light_2.name = "Fill_Light"
    light_2.data.energy = 300
    light_2.data.size = 8

    bpy.ops.object.camera_add(location=cam_location)
    cam = bpy.context.active_object
    cam.name = "Camera"
    cam.rotation_euler = (math.radians(cam_pitch_deg), 0, 0)
    cam.data.lens = 52
    bpy.context.scene.camera = cam

    world = bpy.data.worlds[0]
    bpy.context.scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (*bg_color, 1.0)


def render(filepath):
    """Рендер кадра в PNG; EEVEE, при недоступности — Cycles."""
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except Exception:
        scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = 900
    scene.render.resolution_y = 900
    scene.render.filepath = filepath
    bpy.ops.render.render(write_still=True)


# ====================== ПЕРСОНАЖ ======================
def build_robot() -> None:
    """Собирает робота из примитивов с материалами и модификаторами."""
    metal = make_material("Robot_Metal", (0.72, 0.76, 0.82), metallic=1.0, roughness=0.25)
    accent = make_material("Robot_Accent", (0.95, 0.45, 0.08), metallic=0.3, roughness=0.4)
    dark = make_material("Robot_Dark", (0.05, 0.06, 0.08), metallic=0.6, roughness=0.35)
    glow = make_material("Robot_Glow", (0.1, 0.9, 1.0), emission=(0.1, 0.9, 1.0), roughness=0.2)
    white = make_material("Robot_White", (0.92, 0.93, 0.95), metallic=0.2, roughness=0.5)

    # Корпус и голова — кубы со скруглением
    add_cube("Body", (0, 0, 1.30), (0.95, 0.60, 1.00), white)
    add_cube("Chest_Panel", (0, -0.32, 1.42), (0.55, 0.06, 0.42), metal, bevel=0.05)
    add_cube("Head", (0, 0, 2.50), (0.70, 0.55, 0.55), white, bevel=0.12)

    # Шея и антенна (шея перекрывает корпус и голову, антенна растёт из макушки)
    add_cylinder("Neck", (0, 0, 2.02), 0.18, 0.45, dark)
    add_cylinder("Antenna_Rod", (0, 0, 2.94), 0.03, 0.34, metal)
    add_sphere("Antenna_Ball", (0, 0, 3.17), (0.09, 0.09, 0.09), glow)

    # Визор и глаза: выступают из передней грани головы
    add_cube("Visor", (0, -0.285, 2.55), (0.52, 0.05, 0.20), dark, bevel=0.04)
    add_sphere("Eye_L", (-0.19, -0.30, 2.55), (0.10, 0.07, 0.10), glow)
    add_sphere("Eye_R", (0.19, -0.30, 2.55), (0.10, 0.07, 0.10), glow)

    # Грудное кольцо и «сердце» — свечение на передней панели
    add_torus("Chest_Ring", (0, -0.36, 1.40), 0.20, 0.035, accent, rotation=(math.radians(90), 0, 0))
    add_sphere("Core", (0, -0.37, 1.40), (0.07, 0.07, 0.07), glow)

    # Плечи и руки: примыкают к корпусу
    add_sphere("Shoulder_L", (-0.52, 0, 1.66), (0.16, 0.16, 0.16), accent)
    add_sphere("Shoulder_R", (0.52, 0, 1.66), (0.16, 0.16, 0.16), accent)
    add_cylinder("Arm_L", (-0.56, 0, 1.10), 0.11, 0.95, metal)
    add_cylinder("Arm_R", (0.56, 0, 1.10), 0.11, 0.95, metal)
    add_sphere("Hand_L", (-0.56, 0, 0.55), (0.14, 0.14, 0.14), dark)
    add_sphere("Hand_R", (0.56, 0, 0.55), (0.14, 0.14, 0.14), dark)

    # Ноги и ступни
    add_cylinder("Leg_L", (-0.24, 0, 0.42), 0.16, 0.86, dark)
    add_cylinder("Leg_R", (0.24, 0, 0.42), 0.16, 0.86, dark)
    add_cube("Foot_L", (-0.24, -0.07, 0.07), (0.40, 0.58, 0.14), accent, bevel=0.05)
    add_cube("Foot_R", (0.24, -0.07, 0.07), (0.40, 0.58, 0.14), accent, bevel=0.05)

    # Конус-«вентиляция» на спине
    add_cone("Back_Vent", (0, 0.36, 1.45), 0.22, 0.28, metal, rotation=(math.radians(90), 0, 0))


def turn_character(degrees: float) -> None:
    """Поворачивает всю фигуру вокруг вертикальной оси (вид в три четверти)."""
    root = bpy.data.objects.new("Character_Root", None)
    bpy.context.collection.objects.link(root)
    for obj in list(bpy.context.scene.objects):
        if obj.type == 'MESH':
            obj.parent = root
    root.rotation_euler = (0.0, 0.0, math.radians(degrees))


def main() -> None:
    """Точка входа: очистка сцены, сборка робота, свет, камера, рендер."""
    clear_scene()
    build_robot()
    turn_character(22)
    setup_scene(bg_color=(0.78, 0.86, 0.95))

    out_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render.png")
    render(out_path)

    print(f"Готово. Объектов в сцене: {len(bpy.data.objects)}")
    print(f"Материалов: {len(bpy.data.materials)}")
    print(f"Движок рендера: {bpy.context.scene.render.engine}")
    print(f"Рендер сохранён: {out_path}")


if __name__ == "__main__":
    main()
