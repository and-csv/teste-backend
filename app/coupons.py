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
