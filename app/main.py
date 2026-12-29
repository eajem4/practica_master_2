"""Punto de entrada de la API: crea la aplicación y registra las rutas.

También carga las tareas al arrancar, define el formato de los errores 422 y
completa el esquema OpenAPI.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import storage
from app.models import TaskCreate
from app.routers import tareas


@asynccontextmanager
async def ciclo_de_vida(app: FastAPI) -> AsyncIterator[None]:
    """Carga las tareas al arrancar, antes de atender peticiones.

    Args:
        app: Aplicación que arranca; FastAPI la pasa siempre.

    Yields:
        El control a la aplicación mientras está en marcha.

    Raises:
        ErrorCarga: Si no se puede cargar el fichero; la API no arranca.
    """
    storage.cargar()
    yield


app: FastAPI = FastAPI(title="Gestor de tareas", lifespan=ciclo_de_vida)
app.include_router(tareas.router)


@app.exception_handler(RequestValidationError)
def responder_datos_no_validos(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """Responde 422 solo con `type`, `loc` y `msg` de cada error.

    Args:
        request: Petición rechazada; FastAPI la pasa siempre.
        error: Errores de validación de la petición.

    Returns:
        La respuesta 422 en JSON.
    """
    # El dato recibido no se repite: puede no ser representable en JSON.
    errores = [
        {"type": e["type"], "loc": e["loc"], "msg": e["msg"]}
        for e in error.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": errores},
    )


def generar_esquema() -> dict[str, Any]:
    """Genera el esquema OpenAPI con el ejemplo completo de `TaskCreate`.

    FastAPI quita los valores `null` de los ejemplos, así que el de
    `TaskCreate` perdería `parent_id` (CA-198). Aquí se repone el original.

    Returns:
        El esquema que se publica en `/openapi.json` y usa `/docs`.
    """
    esquema = FastAPI.openapi(app)
    entrada = esquema["components"]["schemas"]["TaskCreate"]
    entrada["examples"] = TaskCreate.model_json_schema()["examples"]
    return esquema


app.openapi = generar_esquema  # type: ignore[method-assign]
