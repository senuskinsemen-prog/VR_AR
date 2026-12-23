# -*- coding: utf-8 -*-
"""Сборка отчёта по практикуму 1 (персонаж в Blender)."""
from __future__ import annotations

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import docgen as dg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(ROOT, "practical1")


def read(path: str) -> str:
    """Читает текстовый файл."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main() -> None:
    """Собирает DOCX по практикуму 1."""
    doc = dg.new_document()
    dg.title_page(doc, "Моделирование персонажа в Blender на Python", "Практикум 1")

    dg.h1(doc, "Цель работы")
    dg.para(
        doc,
        "Научиться строить сложные фигуры и персонажей в Blender средствами Python (bpy): "
        "из примитивов, с материалами, модификаторами, освещением, камерой и рендером "
        "итогового изображения.",
    )

    dg.h1(doc, "Задание")
    dg.para(
        doc,
        "Написать скрипт для Blender, который процедурно строит собственного персонажа "
        "(зайчик, кот, мишка, снеговик, робот, гриб — на выбор) из примитивов, назначает "
        "материалы, настраивает свет и камеру и выполняет рендер.",
    )
    dg.para(doc, "**Требования к работе:**")
    dg.numbered(doc, [
        "персонаж собран не менее чем из 8 объектов-примитивов (сферы, кубы, цилиндры, конусы, торы);",
        "использованы не менее 3 разных материалов с разными цветами и свойствами;",
        "применены преобразования: масштаб (scale), поворот (rotation_euler), позиция (location);",
        "включено сглаживание (shade_smooth) и хотя бы один модификатор (Bevel или Subdivision Surface);",
        "настроены свет, камера и выполнен рендер в файл-изображение;",
        "код структурирован: вынесены функции-помощники, а не «простыня» из операторов.",
    ])

    dg.h1(doc, "Выбранный персонаж")
    dg.para(
        doc,
        "Выбран робот: механический персонаж хорошо показывает работу с кубами и "
        "модификаторами скругления, металлическими PBR-материалами и свечением "
        "(emission) — теми приёмами, которые перечислены в методичке для примера robot.py.",
    )

    dg.h1(doc, "Выполнение требований")
    dg.table(
        doc,
        ["Требование", "Как выполнено"],
        [
            ["Не менее 8 примитивов",
             "22 объекта-примитива: Body, Head, Neck, Chest_Panel, Visor, Antenna_Rod, "
             "Antenna_Ball, Eye_L, Eye_R, Chest_Ring, Core, Shoulder_L/R, Arm_L/R, "
             "Hand_L/R, Leg_L/R, Foot_L/R, Back_Vent"],
            ["Не менее 3 материалов",
             "6 материалов: Robot_White, Robot_Metal (metallic=1.0), Robot_Accent, "
             "Robot_Dark, Robot_Glow (emission), Ground"],
            ["Преобразования",
             "Для каждого объекта заданы location и scale; Visor и Chest_Ring "
             "повёрнуты через rotation_euler"],
            ["Сглаживание и модификаторы",
             "shade_smooth на всех объектах; Bevel (width 0.08, segments 3) и "
             "Subdivision Surface (levels 1) на кубах"],
            ["Свет, камера, рендер",
             "Два источника AREA (900 и 300 Вт), камера с фокусным 52 мм, "
             "рендер EEVEE 900×900 в render.png"],
            ["Структура кода",
             "Функции clear_scene, make_material, add_sphere/add_cube/add_cylinder/"
             "add_cone/add_torus, setup_scene, render, build_robot, turn_character"],
        ],
        widths=[4.5, 11.5],
    )

    dg.h1(doc, "Листинг скрипта")
    dg.code(doc, read(os.path.join(LAB, "character.py")), caption="character.py")

    dg.h1(doc, "Результат рендера")
    dg.picture(
        doc,
        os.path.join(LAB, "render.png"),
        14.0,
        "Рис. 1. Персонаж-робот, собранный процедурно (рендер EEVEE, 900×900)",
    )
    console = read(os.path.join(LAB, "output.txt")).replace(ROOT + os.sep, "…/")
    dg.output(doc, console, caption="Вывод в консоли Blender")

    dg.h1(doc, "Вывод")
    dg.para(
        doc,
        "Персонаж собран полностью процедурно: 22 примитива объединены в фигуру робота, "
        "назначены 6 материалов, применены модификаторы Bevel и Subdivision Surface, "
        "настроены свет и камера, выполнен рендер. Скрипт разбит на функции-помощники, "
        "поэтому добавление новых деталей сводится к одному вызову add_* без изменения "
        "остального кода. Полученную модель можно экспортировать в FBX и использовать "
        "в AR-приложении (см. практикум 2).",
    )

    out_docx = os.path.join(LAB, "practical1_otchet.docx")
    doc.save(out_docx)
    print("saved:", out_docx)


if __name__ == "__main__":
    main()
