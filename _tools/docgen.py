# -*- coding: utf-8 -*-
"""Общие функции оформления документов Word для отчётов по VR/AR."""
from __future__ import annotations

import re
from typing import Iterable, List

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

DISCIPLINE = "Технологии виртуальной и дополненной реальности"
AUTHOR = "Сенюшкин Семён"
GROUP = "ОКБП-401итмп"
YEAR = "2026"

MONO = "Consolas"
BODY_FONT = "Times New Roman"


def _set_font(run, name: str) -> None:
    """Задаёт шрифт для латиницы и кириллицы."""
    run.font.name = name
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), name)


def _shade(paragraph, fill: str) -> None:
    """Заливает фон абзаца."""
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def new_document() -> Document:
    """Создаёт документ с настройками страницы и стилями."""
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(section, side, Cm(2.5))
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)

    normal = doc.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(12)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 12)):
        style = doc.styles[name]
        style.font.name = BODY_FONT
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        style.paragraph_format.keep_with_next = True

    code = doc.styles.add_style("Code", 1)
    code.font.name = MONO
    code.font.size = Pt(9)
    code.paragraph_format.line_spacing = 1.0
    code.paragraph_format.space_before = Pt(4)
    code.paragraph_format.space_after = Pt(8)
    code.paragraph_format.left_indent = Cm(0.5)
    code.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return doc


def _add_inline(paragraph, text: str, base_bold: bool = False) -> None:
    """Добавляет текст с поддержкой **жирного** и `кода`."""
    for chunk in re.split(r"(\*\*.+?\*\*|`[^`]+`)", text):
        if not chunk:
            continue
        if chunk.startswith("**") and chunk.endswith("**") and len(chunk) > 4:
            run = paragraph.add_run(chunk[2:-2])
            run.bold = True
        elif chunk.startswith("`") and chunk.endswith("`") and len(chunk) > 2:
            run = paragraph.add_run(chunk[1:-1])
            _set_font(run, MONO)
            run.font.size = Pt(10.5)
        else:
            run = paragraph.add_run(chunk)
            run.bold = base_bold


def title_page(doc: Document, title: str, subtitle: str = "Отчёт по лабораторной работе") -> None:
    """Титульный лист."""
    for _ in range(3):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ РФ")
    run.font.size = Pt(11)
    run.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run("Московский технологический институт").font.size = Pt(12)

    for _ in range(2):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"Дисциплина: «{DISCIPLINE}»")
    run.font.size = Pt(12)

    for _ in range(3):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(subtitle.upper())
    run.bold = True
    run.font.size = Pt(14)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(title)
    run.bold = True
    run.font.size = Pt(18)

    for _ in range(6):
        doc.add_paragraph()

    for line in (
        f"Выполнил: {AUTHOR}",
        f"Группа: {GROUP}",
        f"Проверил: Красильников А. В.",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.add_run(line).font.size = Pt(12)

    for _ in range(4):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run(f"Москва, {YEAR}").font.size = Pt(12)
    doc.add_page_break()


def h1(doc: Document, text: str) -> None:
    """Заголовок первого уровня."""
    doc.add_heading(text, level=1)


def h2(doc: Document, text: str) -> None:
    """Заголовок второго уровня."""
    doc.add_heading(text, level=2)


def h3(doc: Document, text: str) -> None:
    """Заголовок третьего уровня."""
    doc.add_heading(text, level=3)


def para(doc: Document, text: str) -> None:
    """Обычный абзац с разметкой."""
    p = doc.add_paragraph()
    _add_inline(p, text)


def bullets(doc: Document, items: Iterable[str]) -> None:
    """Маркированный список."""
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        _add_inline(p, item)


def numbered(doc: Document, items: Iterable[str]) -> None:
    """Нумерованный список с явной нумерацией (без сквозного счётчика Word)."""
    for index, item in enumerate(items, start=1):
        p = doc.add_paragraph()
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-0.6)
        _add_inline(p, f"{index}. {item}")


def code(doc: Document, text: str, caption: str | None = None) -> None:
    """Листинг кода моноширинным шрифтом на сером фоне."""
    if caption:
        p = doc.add_paragraph()
        run = p.add_run(caption)
        run.italic = True
        run.font.size = Pt(10.5)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True

    lines = text.rstrip("\n").split("\n")
    p = doc.add_paragraph(style="Code")
    _shade(p, "F2F2F2")
    p.paragraph_format.keep_together = False
    for index, line in enumerate(lines):
        run = p.add_run(line if line else " ")
        _set_font(run, MONO)
        run.font.size = Pt(9)
        if index < len(lines) - 1:
            run.add_break()


def output(doc: Document, text: str, caption: str = "Вывод программы") -> None:
    """Блок вывода программы."""
    p = doc.add_paragraph()
    run = p.add_run(caption)
    run.italic = True
    run.font.size = Pt(10.5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True

    lines = text.rstrip("\n").split("\n")
    p = doc.add_paragraph(style="Code")
    _shade(p, "E8F0E8")
    for index, line in enumerate(lines):
        run = p.add_run(line if line else " ")
        _set_font(run, MONO)
        run.font.size = Pt(9)
        if index < len(lines) - 1:
            run.add_break()


def picture(doc: Document, path: str, width_cm: float = 14.0, caption: str | None = None) -> None:
    """Вставляет изображение с подписью."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(width_cm))
    if caption:
        cap = doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = cap.add_run(caption)
        run.italic = True
        run.font.size = Pt(10)


def table(doc: Document, header: List[str], rows: List[List[str]], widths: List[float] | None = None) -> None:
    """Таблица с заголовком и рамками."""
    tbl = doc.add_table(rows=1, cols=len(header))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(header):
        cell = tbl.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(10.5)
        _set_font(run, BODY_FONT)
    for row in rows:
        cells = tbl.add_row().cells
        for i, text in enumerate(row):
            p = cells[i].paragraphs[0]
            run = p.add_run(text)
            run.font.size = Pt(10.5)
            _set_font(run, BODY_FONT)
    if widths:
        for row in tbl.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Cm(width)
    doc.add_paragraph()


def note(doc: Document, text: str) -> None:
    """Выделенная вставка (например, место для скриншота)."""
    p = doc.add_paragraph()
    _shade(p, "FFF4D6")
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(10.5)
    p.paragraph_format.left_indent = Cm(0.5)


def add_markdown(doc: Document, text: str) -> None:
    """Переносит markdown-разметку отчёта в документ Word."""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            i += 1
            block = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                block.append(lines[i])
                i += 1
            i += 1
            code(doc, "\n".join(block))
            continue

        if stripped.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
            header = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            table(doc, header, rows)
            continue

        if stripped.startswith("[МЕСТО ДЛЯ СКРИНШОТА"):
            note(doc, stripped)
            i += 1
            continue

        if stripped.startswith("#### "):
            h3(doc, stripped[5:])
        elif stripped.startswith("### "):
            h3(doc, stripped[4:])
        elif stripped.startswith("## "):
            h2(doc, stripped[3:])
        elif stripped.startswith("# "):
            h1(doc, stripped[2:])
        elif re.match(r"^[-*] ", stripped):
            item = stripped[2:]
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            _add_inline(p, item)
        elif re.match(r"^\d+\.\s", stripped):
            match = re.match(r"^(\d+)\.\s+(.*)$", stripped)
            p = doc.add_paragraph()
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            _add_inline(p, f"{match.group(1)}. {match.group(2)}")
        elif stripped:
            para(doc, stripped)
        i += 1
