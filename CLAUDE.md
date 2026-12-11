# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Documentos

- `PROBLEMA.md` — enunciado original do teste técnico (fonte da especificação; não editar).
- `README.md` — README de entrega, **limite de 10 linhas** (ver Entregáveis). Atualizar quando mudar como rodar, a decisão técnica ou o uso de IA.

## Stack e comandos

FastAPI em Python **3.11** (fixado em `.python-version` / `requires-python`), deps via `uv` (`uv.lock` commitado). Docker é o caminho principal; `uv` local é alternativa.

```sh
cp .env.example .env
docker compose up --build -d                 # API em localhost:${HOST_PORT:-8000}
docker compose run --rm test                 # todos os testes no container (profile "test")
docker compose run --rm test pytest tests/test_health.py::test_health_ok   # teste isolado
docker compose down                          # sem -v / --remove-orphans

uv sync                                      # local (uv python install 3.11 se faltar)
uv run uvicorn app.main:app --reload
uv run pytest                                # ou: uv run pytest tests/test_x.py::test_y
uv run ruff check . && uv run ruff format --check .
```

Após mudar `pyproject.toml`/`uv.lock` ou `tests/`, rebuildar a imagem de teste (`docker compose --profile test build test`) — ela copia código no build, não monta volume.

## Arquitetura

- `app/config.py` é o **único** ponto que lê ambiente: `Settings` (pydantic-settings) com precedência env do processo > `.env` > defaults; `get_settings()` com `lru_cache`. Código consome via `Depends(get_settings)`, nunca `os.environ`.
- `app/main.py`: `create_app(settings)` monta o app e registra routers de `app/api/`; `app = create_app()` é o alvo do uvicorn.
- Testes (`tests/conftest.py`): fixture `client` cria app com `Settings(_env_file=None, ...)` e override de `get_settings`, então testes não dependem do `.env` da máquina.
- Nova variável de config: adicionar em `Settings` **e** em `.env.example` — `test_env_example_matches_settings_fields` falha se divergirem (linhas comentadas são ignoradas).
- `Dockerfile` multi-stage: `base` (deps runtime em `/opt/venv`) → `dev` (deps dev + `tests/`, usado pelo serviço `test`) e `runtime` (usuário não-root, porta 8000). `.env` fica fora da imagem (`.dockerignore`); compose injeta via `env_file` opcional.
- `HOST_PORT` só afeta o mapeamento de porta do compose; o container escuta sempre em 8000 e o compose publica em `0.0.0.0:${HOST_PORT}`. `PORT`/`HOST` do `Settings` não controlam o uvicorn do container (CMD fixo). Nesta máquina a 8000 está ocupada (`open-notebook-surrealdb-1`) — usar `HOST_PORT=8010 docker compose up -d`.
- Endpoints atuais: só `GET /health` (`{"status","app","env"}`) e `/docs`. `POST /cart/total` ainda não implementado.

Teste técnico com limite de **45 minutos**: priorizar código simples e correto, sem banco (dados em memória).

## O que construir

Um único endpoint `POST /cart/total` que recebe `items` (`sku`, `unit_price` em texto, `quantity`) e `coupon` opcional, e responde `{ subtotal_cents, discount_cents, total_cents }`.

Cupons em memória:

| Código | Tipo | Valor | Mínimo | Validade |
| --- | --- | --- | --- | --- |
| DEZ10 | percentual | 10% | R$ 100,00 | 31/12/2030 |
| MENOS25 | fixo | R$ 25,00 | R$ 150,00 | 31/12/2030 |
| BLACK50 | percentual | 50% | — | 30/11/2025 (expirado) |

Regras que mais quebram:

- Preço em formato BR, com ou sem `R$`, ponto de milhar e vírgula decimal, casas decimais variáveis (`"R$ 1.299,00"`, `"8,9"` → 890). Converter para **centavos inteiros antes de qualquer conta** — nunca usar float para dinheiro.
- Desconto percentual arredonda **para baixo** (10% de 12255 = 1225).
- Desconto nunca deixa total negativo (limitar ao subtotal).
- Códigos de status: itens vazios / `quantity <= 0` / preço negativo ou inválido → **400**; cupom inexistente → **404**; cupom expirado ou pedido abaixo do mínimo → **422** com mensagem clara. Sem cupom → desconto 0.
- Exemplo do enunciado deve bater exatamente: subtotal 142150, desconto 14215, total 127935 (com `DEZ10`). Bom candidato a teste do caso feliz.

Separar o parsing de preço e o cálculo de desconto da camada HTTP facilita testá-los diretamente; validade do cupom depende da data atual, então tornar "hoje" injetável nos testes.

## Entregáveis

- Mínimo 5 testes automatizados: caso feliz, cupom fixo, cupom expirado, pedido abaixo do mínimo, conversão de preço texto → centavos.
- `README.md` de **até 10 linhas** com: como rodar API e testes; uma decisão técnica e o porquê; como IA foi usada (ferramenta, o que foi pedido, aceito e corrigido). Ambiguidades do enunciado devem ser decididas e registradas nele. Se a implementação do carrinho trouxer decisão mais relevante que a de config, trocar a linha de decisão.
