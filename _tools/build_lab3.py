# -*- coding: utf-8 -*-
"""Сборка отчёта по лабораторной работе 3 (Blender + Python)."""
from __future__ import annotations

import glob
import html
import os
import re
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import docgen as dg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(ROOT, "lab3")


def read(path: str) -> str:
    """Читает текстовый файл."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def clean(lines) -> str:
    """Склеивает строки в один абзац."""
    return html.unescape(" ".join(line.strip() for line in lines if line.strip()))


def parse_cases(text: str):
    """Разбирает методичку на кейсы."""
    matches = list(re.finditer(r"(?m)^\s*Кейс\s+(\d+)\.\s*(.+?)\s*$", text))
    cases = []
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[start:end]
        lines = body.split("\n")

        def section(name: str, stops) -> str:
            try:
                begin = next(i for i, line in enumerate(lines) if line.strip() == name)
            except StopIteration:
                return ""
            collected = []
            for line in lines[begin + 1:]:
                if any(line.strip() == stop for stop in stops):
                    break
                collected.append(line)
            return clean(collected)

        cases.append({
            "number": int(match.group(1)),
            "name": match.group(2).strip(),
            "task": section("Условие", ["Подсказки", "Решение (скрипт bpy)", "Решение", "Результат в Blender", "Ответ (вывод программы)"]),
            "hint": section("Подсказки", ["Решение (скрипт bpy)", "Решение", "Результат в Blender", "Ответ (вывод программы)"]),
        })
    return cases


def main() -> None:
    """Собирает DOCX с решениями кейсов и результатами запусков."""
    cases = parse_cases(read(os.path.join(LAB, "zadanie.txt")))
    blender_cases = [case for case in cases if case["number"] <= 8]
    python_cases = [case for case in cases if case["number"] > 8]

    doc = dg.new_document()
    dg.title_page(doc, "Лабораторный практикум 3", "Отчёт по лабораторной работе № 3")

    dg.h1(doc, "Цель работы")
    dg.para(
        doc,
        "Освоить программирование для VR-сцен: процедурное создание объектов через "
        "Python API Blender (bpy) и расчёты параметров виртуальной реальности на Python.",
    )

    dg.h1(doc, "Среда выполнения")
    dg.table(
        doc,
        ["Компонент", "Версия", "Назначение"],
        [
            ["Blender", "3.0.0", "Выполнение скриптов bpy, рендер сцен"],
            ["Python (внутри Blender)", "3.9", "Часть 1, кейсы 1–8"],
            ["Python (системный) + NumPy", "3.9 / 1.26", "Часть 2, кейсы 9–15"],
            ["ОС", "macOS", "Запуск blender -b -P скрипт"],
        ],
        widths=[5.5, 4.0, 7.0],
    )

    dg.h1(doc, "Часть 1. Работа с Blender (Python API bpy)")
    dg.para(
        doc,
        "Каждый кейс реализован отдельным самостоятельным скриптом. Скрипты запускались "
        "в фоновом режиме Blender (blender -b -P caseNN_*.py), поэтому приведённые выводы — "
        "это реальный результат выполнения, а не пересказ методички.",
    )

    for case in blender_cases:
        number = f"{case['number']:02d}"
        dg.h2(doc, f"Кейс {case['number']}. {case['name']}")
        dg.para(doc, f"**Условие.** {case['task']}")
        if case["hint"]:
            dg.para(doc, f"**Подсказки.** {case['hint']}")

        code_path = glob.glob(os.path.join(LAB, "blender_cases", f"case{number}_*.py"))[0]
        dg.code(doc, read(code_path), caption=f"Листинг — lab3/blender_cases/{os.path.basename(code_path)}")

        out_path = os.path.join(LAB, "outputs", f"case{number}.txt")
        if os.path.exists(out_path):
            dg.output(doc, read(out_path), caption="Вывод в консоли Blender")

        if case["number"] == 2:
            dg.picture(
                doc,
                os.path.join(LAB, "renders", "case01_cube.png"),
                13.5,
                "Рис. 1. Результат кейсов 1–2: куб VR_Cube с PBR-материалом VR_Material",
            )
        if case["number"] == 5:
            dg.picture(
                doc,
                os.path.join(LAB, "renders", "case05_grid.png"),
                13.5,
                "Рис. 2. Результат кейса 5: сетка 5×5 из объектов Tile_i_j",
            )

    dg.h1(doc, "Часть 2. Программирование для VR (расчёты на Python)")
    dg.para(
        doc,
        "Кейсы 9–15 не требуют Blender: это расчётные задачи на NumPy и стандартную "
        "математику. Все выводы получены запуском скриптов и совпадают с эталонными "
        "значениями методички.",
    )

    for case in python_cases:
        number = f"{case['number']:02d}"
        dg.h2(doc, f"Кейс {case['number']}. {case['name']}")
        dg.para(doc, f"**Условие.** {case['task']}")
        if case["hint"]:
            dg.para(doc, f"**Подсказки.** {case['hint']}")

        code_path = glob.glob(os.path.join(LAB, "python_cases", f"case{number}_*.py"))[0]
        dg.code(doc, read(code_path), caption=f"Листинг — lab3/python_cases/{os.path.basename(code_path)}")

        out_path = os.path.join(LAB, "outputs", f"case{number}.txt")
        if os.path.exists(out_path):
            dg.output(doc, read(out_path), caption="Вывод программы")

    dg.h1(doc, "Вывод")
    dg.para(
        doc,
        "В первой части освоены ключевые операции bpy: создание и переименование "
        "примитивов, PBR-материалы на основе Principled BSDF, стереокамера с "
        "межзрачковым расстоянием, оптимизация меша модификатором Decimate, инстансинг "
        "циклом, освещение Sun, анимация по ключевым кадрам и экспорт сцены в GLB. "
        "Во второй части рассчитаны позиции стереокамер, поле зрения, поворот вектора "
        "кватернионом, бюджет кадра, уровни LOD, полигональный бюджет и задержка "
        "motion-to-photon.",
    )

    out_docx = os.path.join(LAB, "lab3_otchet.docx")
    doc.save(out_docx)
    print("saved:", out_docx, "кейсов:", len(cases))


if __name__ == "__main__":
    main()
