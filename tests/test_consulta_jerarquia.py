"""Pruebas de `/tasks/{id}/subtasks` y `/tasks/{id}/ancestors` (HU-14)."""

import pytest

from tests.utilidades import (
    comprobar_error,
    comprobar_formato_de_errores,
    crear_arbol,
    crear_tarea,
    mover_tarea,
    tarea_esperada,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")


def crear_tres(cliente):
    """Crea las tareas 1, 2 y 3, principales."""
    for titulo in ("A", "B", "C"):
        crear_tarea(cliente, {"title": titulo})


# --- subtareas


def test_ca187_subtareas_directas_en_orden_de_id(cliente):
    _, segunda, tercera, _, _ = crear_arbol(cliente)

    respuesta = cliente.get("/tasks/1/subtasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [segunda, tercera]


def test_ca188_el_orden_no_depende_de_cuando_se_mueven(cliente):
    crear_tres(cliente)
    mover_tarea(cliente, 3, 1)
    mover_tarea(cliente, 2, 1)

    respuesta = cliente.get("/tasks/1/subtasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        tarea_esperada(2, "T", padre=1),
        tarea_esperada(3, "T", padre=1),
    ]


def test_ca189_sin_subtareas_da_lista_vacia(cliente):
    crear_arbol(cliente)

    respuesta = cliente.get("/tasks/4/subtasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


# --- ruta


def test_ca190_la_ruta_va_de_la_principal_al_padre(cliente):
    primera, segunda, _, _, _ = crear_arbol(cliente)

    respuesta = cliente.get("/tasks/4/ancestors")

    assert respuesta.status_code == 200
    assert respuesta.json() == [primera, segunda]


def test_ca191_la_ruta_sigue_la_jerarquia_y_no_el_id(cliente):
    crear_tres(cliente)
    mover_tarea(cliente, 2, 3)
    mover_tarea(cliente, 1, 2)

    respuesta = cliente.get("/tasks/1/ancestors")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        tarea_esperada(3, "C"),
        tarea_esperada(2, "T", padre=3),
    ]


def test_ca192_la_ruta_de_una_principal_esta_vacia(cliente):
    crear_arbol(cliente)

    respuesta = cliente.get("/tasks/1/ancestors")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


# --- errores


@pytest.mark.parametrize("consulta", ["subtasks", "ancestors"])
def test_ca193_tarea_inexistente_da_404(cliente, consulta):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.get(f"/tasks/999/{consulta}")

    comprobar_error(respuesta, 404, "Tarea no encontrada")


@pytest.mark.parametrize("consulta", ["subtasks", "ancestors"])
def test_ca194_id_no_entero_da_422(cliente, consulta):
    respuesta = cliente.get(f"/tasks/abc/{consulta}")

    errores = comprobar_formato_de_errores(respuesta)
    assert [error["loc"] for error in errores] == [["path", "id"]]
