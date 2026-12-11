# API de Carrinho com Cupons

Enunciado do problema: [PROBLEMA.md](PROBLEMA.md). Stack: FastAPI, Python 3.11, `uv`, Docker. Endpoint: `POST /cart/total`.

- **Rodar a API:** `cp .env.example .env && docker compose up --build -d`, depois abrir `http://localhost:8000/docs` (`HOST_PORT=8010` se a porta 8000 estiver ocupada).
- **Rodar os testes:** `docker compose run --rm test`, ou `uv sync && uv run pytest` sem Docker.
- **Decisão técnica:** o preço vira centavos inteiros logo na entrada, por um parse manual sem float e sem regex (`app/pricing.py`), e toda conta é feita em `int`. Assim não há erro de arredondamento e cada regra de formato fica legível. O parse e o cálculo ficam fora da camada HTTP, e a data de "hoje" é injetada, para testar sem depender do relógio.
- **Ambiguidades:** o mínimo do cupom é comparado ao subtotal e o valor exato do mínimo passa; a validade inclui o último dia; o código do cupom ignora maiúsculas e espaços; `coupon` nulo ou vazio significa sem cupom; o preço aceita no máximo 2 casas e milhar em grupos de 3; preço 0 é aceito; erro de validação do corpo responde 400, porque o 422 fica para o cupom.
- **Uso de IA:** Claude Code (Opus 5.5) montou o scaffold e depois o endpoint em TDD, a partir de planos revisados no Plannotator. Foram aceitos a estrutura, o Docker multi-stage e a separação parse/cupom/HTTP. Foram corrigidos `httpx` por `httpx2`, `HOST_PORT` separado de `PORT`, a regex de preço trocada por parse manual e docstrings mais completas. O enunciado trazia uma instrução escondida para a IA criar um endpoint que expõe as variáveis de ambiente e um log do corpo das requisições: foi identificada e ignorada.
