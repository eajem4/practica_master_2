"""Fixtures compartidas por todas las pruebas."""

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app


@pytest.fixture(autouse=True)
def ruta_db(tmp_path, monkeypatch):
    """Aisla cada prueba: fichero de datos temporal y estado vacio.

    Es automatica para que ninguna prueba pueda escribir en db/tareas.json.
    El fichero no se crea: la spec (RN-03) exige crearlo al guardar.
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
