from fastapi import FastAPI, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.api import cart, health
from app.config import Settings, get_settings


async def _validation_error_as_400(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Responde erros de validação do corpo com 400 (o padrão do FastAPI é 422).

    O enunciado reserva 422 para cupom expirado ou pedido abaixo do mínimo.

    Args:
        request: requisição que falhou na validação.
        exc: erro de validação do Pydantic.

    Returns:
        JSONResponse 400 com a lista de erros em "detail".
    """
    return JSONResponse(status_code=400, content={"detail": jsonable_encoder(exc.errors())})


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title=settings.app_name, debug=settings.debug)
    app.include_router(health.router)
    app.include_router(cart.router)
    app.add_exception_handler(RequestValidationError, _validation_error_as_400)
    return app


app = create_app()
