"""Clean reference file with zero intentional defects."""
from typing import Dict, List


def compute_total(items: List[Dict[str, float]]) -> float:
    total = 0.0
    for item in items:
        qty = float(item.get("qty", 0))
        price = float(item.get("price", 0))
        if qty < 0 or price < 0:
            raise ValueError("Negative quantity or price is not allowed")
        total += qty * price
    return round(total, 2)
