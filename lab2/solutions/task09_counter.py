# -*- coding: utf-8 -*-
"""Задание 9. Подсчёт применений VR по областям (средний уровень)."""
from __future__ import annotations

from typing import Dict, Iterable

AREAS = ["игры", "медицина", "игры", "образование", "медицина", "игры"]


def count_areas(areas: Iterable[str]) -> Dict[str, int]:
    """Строит словарь-счётчик: сколько раз встретилась каждая область."""
    counts: Dict[str, int] = {}
    for area in areas:
        counts[area] = counts.get(area, 0) + 1
    return counts


def main() -> None:
    """Подсчёт по списку областей применения."""
    print(count_areas(AREAS))


if __name__ == "__main__":
    main()
