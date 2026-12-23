# -*- coding: utf-8 -*-
"""Кейс 2. PBR-материал для объекта (Principled BSDF).

Запуск: blender -b -P case02_material.py
"""
import bpy

BASE_COLOR = (0.05, 0.25, 0.85, 1.0)   # синий
ROUGHNESS = 0.3


def make_pbr_material(name: str, color: tuple, roughness: float):
    """Создаёт материал на основе узла Principled BSDF."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def main() -> None:
    """Назначает кубу VR_Cube синий PBR-материал."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 1.0))
    obj = bpy.context.active_object
    obj.name = "VR_Cube"

    mat = make_pbr_material("VR_Material", BASE_COLOR, ROUGHNESS)
    obj.data.materials.append(mat)

    print(f"Материал назначен: {mat.name}")
    print(f"Материалов на объекте: {len(obj.data.materials)}")


if __name__ == "__main__":
    main()
