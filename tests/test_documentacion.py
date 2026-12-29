"""Pruebas de lo que muestra `/docs` (seccion 5.9 de la spec).

Se comprueban en `GET /openapi.json`, el esquema del que sale esa pagina.
"""

import json

import pytest

from tests.utilidades import (
    DEMASIADOS_NIVELES,
    FORMA_UN_CICLO,
    TIENE_SUBTAREAS,
)

CAMPOS_DE_ENTRADA = {
    "title",
    "description",
    "priority",
    "effort_hours",
    "status",
    "assigned_to",
    "parent_id",
}
CAMPOS_DE_SALIDA = CAMPOS_DE_ENTRADA | {"id"}

CODIGOS_POR_RUTA = {
    "/tasks": {
        "post": {"201", "400", "409", "422", "500"},
        "get": {"200"},
    },
    "/tasks/{id}": {
        "get": {"200", "404", "422"},
        "put": {"200", "400", "404", "409", "422", "500"},
        "delete": {"204", "404", "409", "422", "500"},
    },
    "/tasks/{id}/subtasks": {"get": {"200", "404", "422"}},
    "/tasks/{id}/ancestors": {"get": {"200", "404", "422"}},
}


@pytest.fixture
def esquema(cliente):
    """Esquema OpenAPI de la aplicacion."""
    respuesta = cliente.get("/openapi.json")
    assert respuesta.status_code == 200
    return respuesta.json()


def leer_ejemplo(esquema, nombre):
    """Devuelve el ejemplo de un esquema de datos."""
    ejemplos = esquema["components"]["schemas"][nombre].get("examples")
    assert ejemplos, f"{nombre} no tiene ejemplo"
    return ejemplos[0]


# --- operaciones


@pytest.mark.parametrize("ruta", CODIGOS_POR_RUTA)
def test_ca195_cada_operacion_documenta_sus_codigos(esquema, ruta):
    operaciones = esquema["paths"].get(ruta, {})

    assert {
        metodo: set(operacion["responses"])
        for metodo, operacion in operaciones.items()
    } == CODIGOS_POR_RUTA[ruta]


@pytest.mark.parametrize(
    ("metodo", "ruta", "textos"),
    [
        pytest.param("post", "/tasks", [DEMASIADOS_NIVELES], id="post"),
        pytest.param(
            "put",
            "/tasks/{id}",
            [DEMASIADOS_NIVELES, FORMA_UN_CICLO],
            id="put",
        ),
        pytest.param("delete", "/tasks/{id}", [TIENE_SUBTAREAS], id="delete"),
    ],
)
def test_ca197_el_409_muestra_todos_sus_textos(esquema, metodo, ruta, textos):
    respuestas = esquema["paths"][ruta][metodo]["responses"]

    # La spec no fija en que parte de la respuesta aparecen.
    conflicto = json.dumps(respuestas.get("409"), ensure_ascii=False)
    assert [texto for texto in textos if texto not in conflicto] == []


def test_ca199_delete_documenta_el_parametro_cascade(esquema):
    operacion = esquema["paths"]["/tasks/{id}"]["delete"]

    cascade = [
        parametro
        for parametro in operacion["parameters"]
        if parametro["name"] == "cascade"
    ]
    assert len(cascade) == 1, "DELETE no documenta `cascade`"
    assert cascade[0]["in"] == "query"
    assert cascade[0].get("required", False) is False
    assert cascade[0]["schema"].get("type") == "boolean"
    assert cascade[0]["schema"].get("default") is False


# --- esquemas de datos


@pytest.mark.parametrize(
    ("nombre", "campos"),
    [("TaskCreate", CAMPOS_DE_ENTRADA), ("Task", CAMPOS_DE_SALIDA)],
)
def test_ca196_los_esquemas_tienen_todos_los_campos(esquema, nombre, campos):
    propiedades = esquema["components"]["schemas"][nombre]["properties"]

    assert set(propiedades) == campos


def test_ca198_el_ejemplo_de_entrada_tiene_todos_los_campos(esquema):
    ejemplo = leer_ejemplo(esquema, "TaskCreate")

    assert set(ejemplo) == CAMPOS_DE_ENTRADA
    assert ejemplo["parent_id"] is None


def test_ca198_el_ejemplo_de_salida_tiene_todos_los_campos(esquema):
    assert set(leer_ejemplo(esquema, "Task")) == CAMPOS_DE_SALIDA
