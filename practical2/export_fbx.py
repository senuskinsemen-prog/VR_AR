# -*- coding: utf-8 -*-
"""Экспорт модели персонажа из Blender в FBX для Unreal Engine.

Запуск: blender -b -P export_fbx.py
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "practical1"))

import character  # noqa: E402  (импорт после настройки sys.path)


def apply_all_transforms() -> None:
    """Применяет масштаб и поворот ко всем выделенным объектам."""
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)


def export_fbx(path: str) -> None:
    """Сохраняет выделенные объекты в FBX с настройками под Unreal."""
    bpy.ops.export_scene.fbx(
        filepath=path,
        use_selection=True,
        apply_scale_options='FBX_SCALE_ALL',
        axis_forward='-Z',
        axis_up='Y',
        mesh_smooth_type='FACE',
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        path_mode='COPY',
        embed_textures=True,
    )


def main() -> None:
    """Собирает персонажа и экспортирует его в FBX."""
    character.clear_scene()
    character.build_robot()

    apply_all_transforms()
    out_path = os.path.join(HERE, "MyCharacter.fbx")
    export_fbx(out_path)

    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"Экспортировано в: {out_path}")
    print(f"Размер файла: {size_mb:.2f} МБ")


if __name__ == "__main__":
    main()
