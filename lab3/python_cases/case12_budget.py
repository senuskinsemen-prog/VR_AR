# -*- coding: utf-8 -*-
"""Кейс 12. Бюджет кадра для частоты VR-дисплея."""
from __future__ import annotations

REFRESH_RATES = (72, 90, 120)
RENDER_MS = 9.5


def frame_budget_ms(hz: float) -> float:
    """Бюджет времени на кадр в миллисекундах: 1000 / частота."""
    return 1000.0 / hz


def main() -> None:
    """Бюджеты для 72/90/120 Гц и проверка рендера 9.5 мс при 90 Гц."""
    for hz in REFRESH_RATES:
        print(f"{hz} Гц -> бюджет кадра {frame_budget_ms(hz):.2f} мс")

    budget = frame_budget_ms(90)
    verdict = "успеваем" if RENDER_MS <= budget else "не успеваем"
    print(f"Рендер {RENDER_MS} мс при 90 Гц ({budget:.2f} мс): {verdict}")


if __name__ == "__main__":
    main()
