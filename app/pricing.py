from app.coupons import Coupon


def parse_price_cents(text: str) -> int:
    """Converte um preço em texto no formato brasileiro para centavos inteiros.

    Aceita prefixo opcional "R$", ponto como separador de milhar (grupos de 3)
    e vírgula decimal com 0 a 2 casas. Não usa float em nenhum momento.

    Args:
        text: preço como veio na requisição, ex.: "R$ 1.299,00", "34,90", "8,9", "10".

    Returns:
        Valor em centavos (int >= 0). Ex.: "R$ 1.299,00" -> 129900, "8,9" -> 890.

    Raises:
        ValueError: texto vazio, sinal negativo, caracteres não numéricos
            (inclusive dígitos Unicode como "²"), mais de 2 casas decimais,
            vírgula sem decimais ou agrupamento de milhar inválido.
    """
    erro = ValueError(f"preço inválido: {text!r}")

    s = text.strip()
    if s[:2].upper() == "R$":
        s = s[2:].strip()

    inteiro, sep, dec = s.partition(",")
    if sep and not dec:  # "8,"
        raise erro
    if len(dec) > 2:  # "1,999"
        raise erro

    if "." in inteiro:  # ponto de milhar
        grupos = inteiro.split(".")
        if not 1 <= len(grupos[0]) <= 3 or any(len(g) != 3 for g in grupos[1:]):
            raise erro  # "1.29", "12.34.5"
        inteiro = "".join(grupos)

    if not inteiro:  # "", ",50"
        raise erro
    for parte in (inteiro, dec):
        if parte and not (parte.isascii() and parte.isdigit()):
            raise erro  # "-1,00", "abc", "²"

    return int(inteiro) * 100 + int(dec.ljust(2, "0"))


def compute_discount(subtotal_cents: int, coupon: Coupon | None) -> int:
    """Calcula o desconto de um cupom sobre o subtotal.

    Args:
        subtotal_cents: subtotal do carrinho em centavos (int >= 0).
        coupon: cupom já validado, ou None quando o pedido não tem cupom.

    Returns:
        Desconto em centavos. Percentual arredonda para baixo
        (10% de 12255 -> 1225); fixo usa o valor do cupom. Em ambos os casos o
        desconto é limitado ao subtotal, então o total nunca fica negativo.
        Sem cupom, retorna 0.
    """
    if coupon is None:
        return 0
    if coupon.kind == "percent":
        discount = subtotal_cents * coupon.value // 100
    else:
        discount = coupon.value
    return min(discount, subtotal_cents)
