"""Pruebas de `GET /tasks/{id}/tree` (HU-18)."""

import pytest

from tests.utilidades import (
    comprobar_error,
    comprobar_formato_de_errores,
    crear_arbol,
    crear_cadena,
    crear_tarea,
    mover_tarea,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")


def pedir_arbol(cliente, id_tarea):
    """Pide el arbol, comprueba el 200 y devuelve el cuerpo."""
    respuesta = cliente.get(f"/tasks/{id_tarea}/tree")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def nodo(tarea, *subtareas):
    """Tarea tal como debe verse en el arbol, con esas subtareas dentro."""
    return {**tarea, "subtasks": list(subtareas)}


# --- contenido


def test_ca257_el_arbol_anida_todas_las_descendientes(cliente):
    primera, segunda, tercera, cuarta, _ = crear_arbol(cliente)

    assert pedir_arbol(cliente, 1) == nodo(
        primera, nodo(segunda, nodo(cuarta)), nodo(tercera)
    )


def test_ca258_las_subtareas_van_en_orden_de_id(cliente):
    for titulo in ("A", "B", "C", "D", "E"):
        crear_tarea(cliente, {"title": titulo})
    mover_tarea(cliente, 2, 1)
    for id_tarea in (5, 3, 4):
        mover_tarea(cliente, id_tarea, 2)

    arbol = pedir_arbol(cliente, 1)

    assert [tarea["id"] for tarea in arbol["subtasks"]] == [2]
    segunda = arbol["subtasks"][0]
    assert [tarea["id"] for tarea in segunda["subtasks"]] == [3, 4, 5]


def test_ca259_una_tarea_sin_subtareas_lleva_la_lista_vacia(cliente):
    quinta = crear_arbol(cliente)[4]

    assert pedir_arbol(cliente, 5) == nodo(quinta)


def test_ca260_el_arbol_de_una_subtarea_empieza_en_ella(cliente):
    _, segunda, _, cuarta, _ = crear_arbol(cliente)

    arbol = pedir_arbol(cliente, 2)

    assert arbol == nodo(segunda, nodo(cuarta))
    assert arbol["parent_id"] == 1
    assert arbol["subtasks"][0]["parent_id"] == 2


def test_ca261_el_arbol_llega_hasta_el_nivel_10(cliente):
    cadena = crear_cadena(cliente, 10)
    esperado = nodo(cadena[-1])
    for tarea in reversed(cadena[:-1]):
        esperado = nodo(tarea, esperado)

    assert pedir_arbol(cliente, 1) == esperado


# --- sin efectos y errores


def test_ca262_ver_el_arbol_no_cambia_el_fichero(cliente, ruta_db):
    crear_arbol(cliente)
    contenido_previo = ruta_db.read_bytes()

    pedir_arbol(cliente, 1)

    assert ruta_db.read_bytes() == contenido_previo


def test_ca263_arbol_de_una_tarea_inexistente_da_404(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.get("/tasks/999/tree")

    comprobar_error(respuesta, 404, "Tarea no encontrada")


def test_ca264_arbol_con_id_no_entero_da_422(cliente):
    respuesta = cliente.get("/tasks/abc/tree")

    errores = comprobar_formato_de_errores(respuesta)
    assert [error["loc"] for error in errores] == [["path", "id"]]
