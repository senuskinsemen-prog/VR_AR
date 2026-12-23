# -*- coding: utf-8 -*-
"""Задание 13. Фильтр каталога устройств по типу (средний)."""
from __future__ import annotations

from typing import Dict, List

CATALOG: List[Dict[str, str]] = [
    {"name": "Quest 3", "type": "VR"},
    {"name": "Vision Pro", "type": "AR"},
    {"name": "Vive Pro", "type": "VR"},
]


def vr_devices(catalog: List[Dict[str, str]]) -> List[str]:
    """Отбирает названия только VR-устройств."""
    return [item["name"] for item in catalog if item["type"] == "VR"]


def main() -> None:
    """Фильтрация каталога."""
    print(f"VR-устройства: {vr_devices(CATALOG)}")


if __name__ == "__main__":
    main()
