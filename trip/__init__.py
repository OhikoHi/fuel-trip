"""Пакет «Бензин: Владивосток → Новосибирск»: чтение чеков, расход на 100 км, стоимость бензина."""

from .volume import Volume
from .parser import parse_number, read_receipts
from .fuel import (
    price_per_liter,
    avg_consumption,
    total_cost,
    cost_per_100km,
    by_region,
)
from .storage import save_json
__all__ = [
    "Volume",
    "parse_number",
    "read_receipts",
    "price_per_liter",
    "avg_consumption",
    "total_cost",
    "cost_per_100km",
    "by_region",
    "save_json",
]
