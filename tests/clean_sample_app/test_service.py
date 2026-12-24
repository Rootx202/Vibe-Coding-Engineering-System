"""Unit test for clean sample service."""
from service import compute_total


def test_compute_total():
    assert compute_total([{"qty": 2, "price": 5.5}]) == 11.0
