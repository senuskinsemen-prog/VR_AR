# -*- coding: utf-8 -*-
"""Задание 8. Подбор устройства по бюджету (средний уровень)."""
from __future__ import annotations

from typing import Dict, List

PRICES: Dict[str, int] = {
    "Cardboard": 1500,
    "Quest 2": 29990,
    "PSVR 2": 54990,
    "Quest 3": 52990,
    "Vive Pro": 119990,
}


def affordable(budget: int) -> List[str]:
    """Возвращает список моделей не дороже бюджета."""
    return [name for name, price in PRICES.items() if price <= budget]


def main() -> None:
    """Проверка для бюджета 35 000 рублей."""
    budget = 35000
    print(f"До {budget} ₽: {affordable(budget)}")


if __name__ == "__main__":
    main()
