from datetime import date

import pytest

from app.coupons import Coupon
from app.pricing import compute_discount, parse_price_cents

FIM = date(2030, 12, 31)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("10", 1000),
        ("34,90", 3490),
        ("8,9", 890),
        ("R$ 1.299,00", 129900),
        ("1.299", 129900),
    ],
)
def test_parse_price_cents_valid(text: str, expected: int) -> None:
    assert parse_price_cents(text) == expected


@pytest.mark.parametrize("text", ["", "-1,00", "abc", "²", "1,999", "8,", "1.29"])
def test_parse_price_cents_invalid(text: str) -> None:
    with pytest.raises(ValueError, match="preço inválido"):
        parse_price_cents(text)


def test_discount_without_coupon_is_zero() -> None:
    assert compute_discount(12255, None) == 0


def test_percent_discount_rounds_down() -> None:
    coupon = Coupon("DEZ10", "percent", 10, min_cents=0, expires_at=FIM)
    assert compute_discount(12255, coupon) == 1225


def test_fixed_discount() -> None:
    coupon = Coupon("MENOS25", "fixed", 2500, min_cents=0, expires_at=FIM)
    assert compute_discount(20000, coupon) == 2500


def test_fixed_discount_never_exceeds_subtotal() -> None:
    coupon = Coupon("MENOS25", "fixed", 2500, min_cents=0, expires_at=FIM)
    assert compute_discount(1000, coupon) == 1000
