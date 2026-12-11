# API de Carrinho com Cupons

Enunciado do problema: [PROBLEMA.md](PROBLEMA.md). Stack: FastAPI, Python 3.11, `uv`, Docker.

- **Rodar a API:** `cp .env.example .env && docker compose up --build -d`, depois abrir `http://localhost:8000/docs` (`HOST_PORT=8010` se a porta 8000 estiver ocupada).
- **Rodar os testes:** `docker compose run --rm test`, ou `uv sync && uv run pytest` sem Docker.
- **Decisão técnica:** a configuração fica só em `app/config.py` (pydantic-settings). A ordem de prioridade é variável do processo, depois `.env`, depois o default. O `.env` nunca entra na imagem, e um teste garante que o `.env.example` tem as mesmas chaves que o `Settings`.
- **Uso de IA:** Claude Code (Opus 5.5) montou o scaffold, o Docker e os testes a partir de um plano revisado no Plannotator. Foram aceitos a estrutura e o Docker multi-stage. Foram corrigidos a troca de `httpx` por `httpx2` (por causa de um aviso de deprecação) e a separação entre `HOST_PORT` e `PORT`, por conflito de porta no host.
