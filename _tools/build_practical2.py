# -*- coding: utf-8 -*-
"""Сборка отчёта по практикуму 2 (AR на Unreal Engine)."""
from __future__ import annotations

import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import docgen as dg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(ROOT, "practical2")
PRACTICAL1 = os.path.join(ROOT, "practical1")


def read(path: str) -> str:
    """Читает текстовый файл."""
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main() -> None:
    """Собирает DOCX по практикуму 2."""
    content = read(os.path.join(LAB, "report_content.md"))
    content = content.replace("Blender | 4.x (4.0–4.2)", "Blender | 3.0.0")
    lines = content.split("\n")
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    content = "\n".join(lines)

    doc = dg.new_document()
    dg.title_page(doc, "Blender-модель в дополненной реальности на Unreal Engine", "Практикум 2")

    dg.add_markdown(doc, content)

    dg.h1(doc, "12. Артефакты выполнения")
    dg.table(
        doc,
        ["Артефакт", "Файл", "Назначение"],
        [
            ["Модель для Unreal", "practical2/MyCharacter.fbx (393 КБ)", "FBX 7.4, экспортирован из Blender"],
            ["Скрипт экспорта", "practical2/export_fbx.py", "Применение трансформаций и выгрузка FBX"],
            ["Исходная модель", "practical1/character.py", "Процедурная сборка персонажа"],
            ["Рендер модели", "practical1/render.png", "Внешний вид персонажа до экспорта"],
        ],
        widths=[4.5, 6.0, 6.0],
    )
    dg.picture(
        doc,
        os.path.join(PRACTICAL1, "render.png"),
        12.0,
        "Рис. 1. Модель робота, подготовленная к экспорту в FBX",
    )
    dg.para(
        doc,
        "Файл MyCharacter.fbx получен реальным запуском скрипта export_fbx.py в Blender 3.0.0 "
        "и содержит 22 объекта персонажа с материалами. Дальнейшие шаги (импорт в Unreal, "
        "сборка APK, проверка на устройстве) требуют установленного Unreal Engine и "
        "Android-смартфона с ARCore, поэтому в отчёте они описаны как воспроизводимая "
        "инструкция с точными настройками и кодом.",
    )

    out_docx = os.path.join(LAB, "practical2_otchet.docx")
    doc.save(out_docx)
    print("saved:", out_docx)


if __name__ == "__main__":
    main()
