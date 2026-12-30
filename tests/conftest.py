"""Fixtures compartidas por todas las pruebas."""

import faulthandler
import os

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app
from tests.utilidades import (
    arrancar,
    datos_anteriores,
    escribir_fichero_de_datos,
    trabajo_de_ejemplo,
)

SEGUNDOS_POR_PRUEBA = 20


@pytest.fixture(scope="session")
def salida_de_errores(pytestconfig):
    """Copia de la salida de errores real, sin la captura de pytest."""
    captura = pytestconfig.pluginmanager.getplugin("capturemanager")
    with captura.global_and_fixture_disabled():
        descriptor = os.dup(2)
    yield descriptor
    os.close(descriptor)


@pytest.fixture
def limite_de_tiempo(salida_de_errores):
    """Corta la ejecucion si una prueba se queda colgada, p. ej. en un ciclo.

    Un bucle o un bloqueo dentro de la aplicacion no se puede interrumpir
    desde la prueba: se termina pytest entero, mostrando en que linea estaba.
    """
    faulthandler.dump_traceback_later(
        SEGUNDOS_POR_PRUEBA, exit=True, file=salida_de_errores
    )
    yield
    faulthandler.cancel_dump_traceback_later()


@pytest.fixture(autouse=True)
def ruta_db(tmp_path, monkeypatch):
    """Aisla cada prueba: fichero de datos temporal y estado vacio.

    Es automatica para que ninguna prueba pueda escribir en db/tareas.json.
    El fichero no se crea: la spec (RN-06) exige crearlo al guardar.
    """
    ruta = tmp_path / "tareas.json"
    monkeypatch.setattr(storage, "RUTA_DB", ruta)
    storage.reset()
    yield ruta
    storage.reset()


@pytest.fixture
def cliente(ruta_db):
    """Cliente HTTP de la API, con el estado ya aislado."""
    with TestClient(app) as cliente_http:
        yield cliente_http


@pytest.fixture
def cliente_sin_relanzar(ruta_db):
    """Cliente que devuelve los fallos del servidor como 500, sin relanzarlos."""
    with TestClient(app, raise_server_exceptions=False) as cliente_http:
        yield cliente_http


@pytest.fixture
def cliente_con_trabajo(ruta_db):
    """Cliente de la API arrancada con el "Trabajo de ejemplo" (seccion 7)."""
    escribir_fichero_de_datos(ruta_db, trabajo_de_ejemplo())
    with arrancar() as cliente_http:
        yield cliente_http


@pytest.fixture
def cliente_con_datos_anteriores(ruta_db):
    """Cliente de la API arrancada con los "Datos anteriores" (seccion 7)."""
    escribir_fichero_de_datos(ruta_db, datos_anteriores())
    with arrancar() as cliente_http:
        yield cliente_http
