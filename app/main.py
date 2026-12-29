"""Punto de entrada de la API: crea la aplicación y registra las rutas.

También carga las tareas al arrancar y define el formato de los errores 422.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app import storage
from app.routers import tareas


@asynccontextmanager
async def ciclo_de_vida(app):
    storage.cargar()
    yield


app: FastAPI = FastAPI(title="Gestor de tareas", lifespan=ciclo_de_vida)
app.include_router(tareas.router)


@app.exception_handler(RequestValidationError)
def responder_datos_no_validos(request, error):
    # El dato recibido no se repite: puede no ser representable en JSON.
    errores = [
        {"type": e["type"], "loc": e["loc"], "msg": e["msg"]}
        for e in error.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": errores},
    )
