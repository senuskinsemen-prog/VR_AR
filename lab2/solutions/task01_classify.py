# -*- coding: utf-8 -*-
"""Задание 1. Классификация VR / AR / MR (базовый уровень)."""
from __future__ import annotations


def classify(immersion: str, sees_real: bool) -> str:
    """Определяет тип технологии по степени погружения и видимости мира.

    Args:
        immersion: "полное" или "частичное" погружение.
        sees_real: видит ли пользователь реальный мир.

    Returns:
        "VR", "AR" или "MR".
    """
    if immersion == "полное" and not sees_real:
        return "VR"
    if immersion == "частичное" and sees_real:
        return "AR"
    return "MR"


def main() -> None:
    """Проверка функции на трёх наборах данных."""
    print(classify("полное", False))      # VR
    print(classify("частичное", True))    # AR
    print(classify("частичное", False))   # MR


if __name__ == "__main__":
    main()
