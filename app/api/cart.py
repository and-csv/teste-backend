from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, StrictInt

from app.coupons import CouponError, validate_coupon
from app.pricing import compute_discount, parse_price_cents

router = APIRouter(tags=["cart"])


class CartItem(BaseModel):
    sku: str
    unit_price: str
    quantity: Annotated[StrictInt, Field(gt=0)]


class CartRequest(BaseModel):
    items: Annotated[list[CartItem], Field(min_length=1)]
    coupon: str | None = None


class CartTotal(BaseModel):
    subtotal_cents: int
    discount_cents: int
    total_cents: int


def get_today() -> date:
    """Data de referência para validade de cupons.

    Returns:
        A data atual. Testes sobrescrevem via `app.dependency_overrides[get_today]`.
    """
    return date.today()


@router.post("/cart/total")
def cart_total(body: CartRequest, today: Annotated[date, Depends(get_today)]) -> CartTotal:
    """Calcula subtotal, desconto e total do carrinho, tudo em centavos.

    Args:
        body: itens (sku, unit_price em texto BR, quantity > 0) e cupom opcional.
        today: data de referência para a validade do cupom.

    Returns:
        CartTotal com subtotal_cents, discount_cents e total_cents.

    Raises:
        HTTPException: 400 se algum preço é inválido; 404 se o cupom não existe;
            422 se o cupom expirou ou o pedido está abaixo do mínimo.
    """
    try:
        subtotal = sum(parse_price_cents(i.unit_price) * i.quantity for i in body.items)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    coupon = None
    if body.coupon and body.coupon.strip():
        try:
            coupon = validate_coupon(body.coupon, subtotal, today)
        except CouponError as exc:
            raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    discount = compute_discount(subtotal, coupon)
    return CartTotal(
        subtotal_cents=subtotal, discount_cents=discount, total_cents=subtotal - discount
    )
