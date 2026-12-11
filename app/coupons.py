from dataclasses import dataclass
from datetime import date
from typing import Literal


@dataclass(frozen=True)
class Coupon:
    """Cupom de desconto em memória.

    Attributes:
        code: código do cupom, em maiúsculas (ex.: "DEZ10").
        kind: "percent" (value = porcentagem) ou "fixed" (value = centavos).
        value: porcentagem inteira ou valor fixo em centavos.
        min_cents: subtotal mínimo em centavos para o cupom valer (0 = sem mínimo).
        expires_at: último dia de validade (inclusivo).
    """

    code: str
    kind: Literal["percent", "fixed"]
    value: int
    min_cents: int
    expires_at: date


COUPONS: dict[str, Coupon] = {
    c.code: c
    for c in (
        Coupon("DEZ10", "percent", 10, min_cents=10000, expires_at=date(2030, 12, 31)),
        Coupon("MENOS25", "fixed", 2500, min_cents=15000, expires_at=date(2030, 12, 31)),
        Coupon("BLACK50", "percent", 50, min_cents=0, expires_at=date(2025, 11, 30)),
    )
}


class CouponError(Exception):
    """Cupom não aplicável ao pedido.

    Attributes:
        status_code: status HTTP a responder (404 inexistente, 422 expirado/abaixo do mínimo).
        message: mensagem clara para o cliente.
    """

    def __init__(self, status_code: int, message: str) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.message = message


def _format_brl(cents: int) -> str:
    """Formata centavos como moeda BR, ex.: 10000 -> "R$ 100,00"."""
    reais = f"{cents // 100:,}".replace(",", ".")
    return f"R$ {reais},{cents % 100:02d}"


def validate_coupon(code: str, subtotal_cents: int, today: date) -> Coupon:
    """Busca o cupom e verifica se ele vale para o pedido.

    Checa na ordem: existência, validade e pedido mínimo.

    Args:
        code: código enviado pelo cliente; espaços e maiúsculas/minúsculas são ignorados.
        subtotal_cents: subtotal do carrinho em centavos.
        today: data de referência (injetada para permitir testes determinísticos).

    Returns:
        O Coupon aplicável.

    Raises:
        CouponError: 404 se o cupom não existe; 422 se expirou (today > expires_at)
            ou se subtotal_cents < min_cents.
    """
    normalized = code.strip().upper()
    coupon = COUPONS.get(normalized)
    if coupon is None:
        raise CouponError(404, f"Cupom {normalized} não existe")
    if today > coupon.expires_at:
        raise CouponError(422, f"Cupom {coupon.code} expirado em {coupon.expires_at:%d/%m/%Y}")
    if subtotal_cents < coupon.min_cents:
        raise CouponError(
            422,
            f"Pedido abaixo do mínimo de {_format_brl(coupon.min_cents)} "
            f"para o cupom {coupon.code}",
        )
    return coupon
