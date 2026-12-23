# -*- coding: utf-8 -*-
"""Задание 10. Самая популярная область применения (средний)."""
from __future__ import annotations

from typing import Iterable

from task09_counter import AREAS, count_areas


def most_common(items: Iterable[str]) -> str:
    """Возвращает наиболее часто встречающийся элемент."""
    counts = count_areas(items)
    return max(counts, key=counts.get)


def main() -> None:
    """Поиск самой популярной области."""
    print(f"Чаще всего: {most_common(AREAS)}")


if __name__ == "__main__":
    main()
