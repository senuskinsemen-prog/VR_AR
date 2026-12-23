# -*- coding: utf-8 -*-
"""Задание 14. Суммарная задержка облачного VR (продвинутый)."""
from __future__ import annotations

LATENCY_BUDGET_MS = 20.0


def total_latency(network: float, render: float, display: float) -> float:
    """Складывает сетевую задержку, задержку рендеринга и вывода."""
    return network + render + display


def main() -> None:
    """Проверка пригодности для VR при задержках 8, 6 и 4 мс."""
    total = total_latency(8, 6, 4)
    print(f"Суммарная задержка: {total:g} мс")
    print(f"Пригодно для VR: {total <= LATENCY_BUDGET_MS}")


if __name__ == "__main__":
    main()
