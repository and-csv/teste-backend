from datetime import date

import pytest

from app.coupons import CouponError, validate_coupon

HOJE = date(2026, 12, 11)


def test_unknown_coupon_is_404() -> None:
    with pytest.raises(CouponError) as exc:
        validate_coupon("NAOEXISTE", 50000, HOJE)
    assert exc.value.status_code == 404


def test_expired_coupon_is_422() -> None:
    with pytest.raises(CouponError) as exc:
        validate_coupon("BLACK50", 50000, HOJE)
    assert exc.value.status_code == 422
    assert "expirado" in exc.value.message


def test_below_minimum_is_422() -> None:
    with pytest.raises(CouponError) as exc:
        validate_coupon("DEZ10", 9999, HOJE)
    assert exc.value.status_code == 422
    assert "R$ 100,00" in exc.value.message


def test_subtotal_equal_to_minimum_is_accepted() -> None:
    assert validate_coupon("DEZ10", 10000, HOJE).code == "DEZ10"


def test_coupon_valid_on_last_day() -> None:
    assert validate_coupon("DEZ10", 10000, date(2030, 12, 31)).code == "DEZ10"


def test_coupon_code_is_case_insensitive() -> None:
    assert validate_coupon(" menos25 ", 15000, HOJE).code == "MENOS25"
