# -*- coding: utf-8 -*-
"""Сборка отчёта по лабораторной работе 1 (ответы на вопросы)."""
from __future__ import annotations

import os
import re
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import docgen as dg  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LAB = os.path.join(ROOT, "lab1")


def parse_answers(text: str):
    """Разбирает answers.md на пары (номер, заголовок, ответ)."""
    blocks = re.split(r"^##\s+", text, flags=re.MULTILINE)[1:]
    result = []
    for block in blocks:
        head, _, body = block.partition("\n")
        match = re.match(r"(\d+)\.\s*(.+)", head.strip())
        if not match:
            continue
        body = body.replace("**Ответ.**", "").strip()
        result.append((int(match.group(1)), match.group(2).strip(), body))
    return result


def main() -> None:
    """Создаёт DOCX и TXT с ответами."""
    raw = open(os.path.join(LAB, "answers.md"), encoding="utf-8").read()
    answers = parse_answers(raw)

    doc = dg.new_document()
    dg.title_page(doc, "Лабораторный практикум 1", "Отчёт по лабораторной работе № 1")

    dg.h1(doc, "Ответы на вопросы")
    dg.para(
        doc,
        "Работа охватывает три уровня сложности: базовый (вопросы 1–8), средний (9–16) "
        "и повышенный (17–24). Ответы даны по существу задания: с указанием правильных "
        "вариантов, конкретных моделей оборудования и версий программного обеспечения.",
    )

    for number, title, body in answers:
        dg.h2(doc, f"Вопрос {number}. {title}")
        dg.para(doc, body)

    dg.h1(doc, "Вывод")
    dg.para(
        doc,
        "В ходе работы систематизированы принципы устройства VR- и AR-гарнитур, "
        "различия систем отслеживания, назначение SDK и движков, а также подходы к выбору "
        "оборудования под конкретные задачи и бюджет. Отдельно разобраны практические "
        "сценарии: комплектация VR-класса, удалённая поддержка на производстве и "
        "медицинский симулятор.",
    )

    out_docx = os.path.join(LAB, "lab1_otvety.docx")
    doc.save(out_docx)

    lines = []
    for number, title, body in answers:
        clean = body.replace("**", "").replace("`", "")
        lines.append(f"{number}. {title}\n{clean}\n")
    with open(os.path.join(LAB, "answers_plain.txt"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))

    print("saved:", out_docx, "вопросов:", len(answers))


if __name__ == "__main__":
    main()
