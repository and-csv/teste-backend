from datetime import date

import pytest
from fastapi.testclient import TestClient

from app.api.cart import get_today

EXEMPLO = {
    "items": [
        {"sku": "CAFE-500G", "unit_price": "R$ 34,90", "quantity": 3},
        {"sku": "MOEDOR-ELET", "unit_price": "R$ 1.299,00", "quantity": 1},
        {"sku": "FILTRO-103", "unit_price": "8,9", "quantity": 2},
    ],
    "coupon": "DEZ10",
}


@pytest.fixture(autouse=True)
def fixed_today(client: TestClient) -> None:
    client.app.dependency_overrides[get_today] = lambda: date(2026, 12, 11)


def cart(items: list[dict], coupon: str | None = None) -> dict:
    return {"items": items, "coupon": coupon}


def item(price: str, quantity: int = 1) -> dict:
    return {"sku": "X", "unit_price": price, "quantity": quantity}


def test_happy_path(client: TestClient) -> None:
    r = client.post("/cart/total", json=EXEMPLO)
    assert r.status_code == 200
    assert r.json() == {"subtotal_cents": 142150, "discount_cents": 14215, "total_cents": 127935}


def test_fixed_coupon(client: TestClient) -> None:
    r = client.post("/cart/total", json=cart([item("R$ 200,00")], "MENOS25"))
    assert r.status_code == 200
    assert r.json() == {"subtotal_cents": 20000, "discount_cents": 2500, "total_cents": 17500}


def test_expired_coupon_is_422(client: TestClient) -> None:
    r = client.post("/cart/total", json=cart([item("R$ 200,00")], "BLACK50"))
    assert r.status_code == 422
    assert "expirado" in r.json()["detail"]


def test_below_minimum_is_422(client: TestClient) -> None:
    r = client.post("/cart/total", json=cart([item("99,99")], "DEZ10"))
    assert r.status_code == 422
    assert "mínimo" in r.json()["detail"]


def test_unknown_coupon_is_404(client: TestClient) -> None:
    r = client.post("/cart/total", json=cart([item("10,00")], "NAOEXISTE"))
    assert r.status_code == 404


@pytest.mark.parametrize("coupon", [None, ""])
def test_without_coupon_discount_is_zero(client: TestClient, coupon: str | None) -> None:
    r = client.post("/cart/total", json=cart([item("8,9", 2)], coupon))
    assert r.status_code == 200
    assert r.json() == {"subtotal_cents": 1780, "discount_cents": 0, "total_cents": 1780}


@pytest.mark.parametrize(
    "body",
    [
        cart([]),
        cart([item("10,00", 0)]),
        cart([item("10,00", -1)]),
        cart([item("-10,00")]),
        cart([item("dez reais")]),
        cart([item("10,00", 1.5)]),
        {"items": [{"sku": "X", "unit_price": 10, "quantity": 1}]},
        {"coupon": "DEZ10"},
    ],
    ids=[
        "items-vazio",
        "quantity-0",
        "quantity-negativa",
        "preco-negativo",
        "preco-texto",
        "quantity-float",
        "preco-numero",
        "sem-items",
    ],
)
def test_invalid_request_is_400(client: TestClient, body: dict) -> None:
    assert client.post("/cart/total", json=body).status_code == 400
