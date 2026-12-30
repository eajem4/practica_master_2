"""Pruebas de `POST /tasks/{id}/duplicate` (HU-23)."""

import pytest

from tests.test_arbol import nodo, pedir_arbol
from tests.utilidades import (
    NO_GUARDADA,
    PADRE_COMPLETADO,
    TODOS_LOS_DATOS,
    arrancar,
    comprobar_error,
    crear_cadena,
    crear_cadena_completada,
    crear_rama_de_ejemplo,
    crear_subtarea,
    crear_tarea,
    eliminar_tarea,
    guardado_que_admite,
    hacer_foto,
    leer_cuerpo,
    leer_lugares,
    pedir_duplicar,
    reiniciar,
    tarea_esperada,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")


def duplicar_tarea(cliente, id_tarea):
    """Duplica una tarea, comprueba el 201 y devuelve el arbol de la copia."""
    return leer_cuerpo(pedir_duplicar(cliente, id_tarea), 201)


def aplanar(arbol):
    """Devuelve todas las tareas de un arbol, en orden de `id`."""
    tareas = [arbol]
    for subtarea in arbol["subtasks"]:
        tareas += aplanar(subtarea)
    return sorted(tareas, key=lambda tarea: tarea["id"])


# --- estructura e identificadores


def test_ca348_copia_la_tarea_con_sus_descendientes(cliente):
    crear_rama_de_ejemplo(cliente)

    copia = duplicar_tarea(cliente, 1)

    assert copia == nodo(
        tarea_esperada(5, "A"),
        nodo(tarea_esperada(6, "B", 5), nodo(tarea_esperada(8, "C", 6))),
        nodo(tarea_esperada(7, "D", 5)),
    )


def test_ca349_en_cada_nivel_se_sigue_el_id_de_las_originales(cliente):
    for titulo, padre in (("A", None), ("B", 1), ("C", 1), ("D", 3), ("E", 2)):
        crear_tarea(cliente, {"title": titulo, "parent_id": padre})

    copia = duplicar_tarea(cliente, 1)

    assert copia == nodo(
        tarea_esperada(6, "A"),
        nodo(tarea_esperada(7, "B", 6), nodo(tarea_esperada(10, "E", 7))),
        nodo(tarea_esperada(8, "C", 6), nodo(tarea_esperada(9, "D", 8))),
    )


def test_ca354_la_copia_cuelga_del_mismo_padre(cliente):
    crear_rama_de_ejemplo(cliente)

    copia = duplicar_tarea(cliente, 2)

    assert copia == nodo(
        tarea_esperada(5, "B", 1), nodo(tarea_esperada(6, "C", 5))
    )


def test_ca355_se_duplica_una_rama_que_llega_al_nivel_10(cliente):
    crear_cadena(cliente, 10)

    copia = duplicar_tarea(cliente, 2)

    esperada = nodo(tarea_esperada(19, "S", 18))
    for id_tarea in range(18, 11, -1):
        esperada = nodo(tarea_esperada(id_tarea, "S", id_tarea - 1), esperada)
    assert copia == nodo(tarea_esperada(11, "S", 1), esperada)


def test_ca357_la_siguiente_tarea_sigue_a_las_copias(cliente):
    crear_rama_de_ejemplo(cliente)
    duplicar_tarea(cliente, 1)

    assert crear_tarea(cliente, {"title": "Z"})["id"] == 9


def test_ca369_no_se_reutiliza_el_id_de_una_eliminada(cliente):
    crear_tarea(cliente, {"title": "A"})
    crear_tarea(cliente, {"title": "B"})
    eliminar_tarea(cliente, 2)

    assert duplicar_tarea(cliente, 1)["id"] == 3


# --- datos de la copia


def test_ca352_las_copias_quedan_pendientes(cliente_con_trabajo):
    copias = aplanar(duplicar_tarea(cliente_con_trabajo, 1))

    assert [
        (tarea["id"], tarea["status"], tarea["effort_hours"])
        for tarea in copias
    ] == [
        (7, "pendiente", 2),
        (8, "pendiente", 3),
        (9, "pendiente", 1.5),
        (10, "pendiente", 0.5),
        (11, "pendiente", 1),
    ]


def test_ca353_los_demas_datos_se_copian_igual(cliente):
    crear_tarea(cliente, TODOS_LOS_DATOS)

    copia = duplicar_tarea(cliente, 1)

    assert copia == {
        **TODOS_LOS_DATOS,
        "id": 2,
        "status": "pendiente",
        "parent_id": None,
        "subtasks": [],
    }


def test_ca364_se_duplica_una_rama_completada(cliente):
    crear_cadena_completada(cliente, 2)

    copia = duplicar_tarea(cliente, 1)

    assert copia == nodo(
        tarea_esperada(3, "T"), nodo(tarea_esperada(4, "T", 3))
    )


# --- la copia se guarda y las originales no cambian


def test_ca350_la_respuesta_es_la_del_arbol(cliente):
    crear_rama_de_ejemplo(cliente)
    copia = duplicar_tarea(cliente, 1)

    assert pedir_arbol(cliente, 5) == copia


def test_ca351_las_originales_no_cambian(cliente):
    originales = crear_rama_de_ejemplo(cliente)
    duplicar_tarea(cliente, 1)

    listado = leer_cuerpo(cliente.get("/tasks"), 200)

    assert [tarea["id"] for tarea in listado] == list(range(1, 9))
    assert listado[:4] == originales


def test_ca356_la_copia_se_conserva_al_reiniciar():
    with arrancar() as cliente:
        crear_rama_de_ejemplo(cliente)
        copia = duplicar_tarea(cliente, 1)

    with reiniciar() as cliente:
        assert pedir_arbol(cliente, 5) == copia


# --- guardado fallido


def test_ca358_guardado_fallido_da_500_con_mensaje(
    cliente_sin_relanzar, ruta_db
):
    crear_rama_de_ejemplo(cliente_sin_relanzar)

    with guardado_que_admite(ruta_db, 0):
        respuesta = pedir_duplicar(cliente_sin_relanzar, 1)

    comprobar_error(respuesta, 500, NO_GUARDADA)


def test_ca359_si_no_caben_todas_no_se_copia_ninguna(
    cliente_sin_relanzar, ruta_db
):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_subtarea(cliente_sin_relanzar, 1)
    crear_tarea(
        cliente_sin_relanzar,
        {"title": "C", "parent_id": 2, "description": "a" * 10_000},
    )
    previa = hacer_foto(cliente_sin_relanzar, ruta_db)

    # Caben las dos primeras copias, pero no la tercera.
    with guardado_que_admite(ruta_db, 5000):
        respuesta = pedir_duplicar(cliente_sin_relanzar, 1)

    comprobar_error(respuesta, 500, NO_GUARDADA)
    assert hacer_foto(cliente_sin_relanzar, ruta_db) == previa


def test_ca360_guardado_fallido_no_consume_ids(cliente_sin_relanzar, ruta_db):
    crear_rama_de_ejemplo(cliente_sin_relanzar)
    with guardado_que_admite(ruta_db, 0):
        fallida = pedir_duplicar(cliente_sin_relanzar, 1)
    assert fallida.status_code == 500, fallida.text

    assert crear_tarea(cliente_sin_relanzar, {"title": "Z"})["id"] == 5


# --- errores


def test_ca361_duplicar_una_inexistente_da_404(cliente, ruta_db):
    crear_tarea(cliente, {"title": "A"})
    previa = hacer_foto(cliente, ruta_db)

    respuesta = pedir_duplicar(cliente, 999)

    comprobar_error(respuesta, 404, "Tarea no encontrada")
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca362_duplicar_con_id_no_entero_da_422(cliente):
    respuesta = pedir_duplicar(cliente, "abc")

    assert leer_lugares(respuesta) == {("path", "id")}


def test_ca363_no_se_duplica_dentro_de_un_padre_completado(cliente, ruta_db):
    crear_cadena_completada(cliente, 2)
    previa = hacer_foto(cliente, ruta_db)

    respuesta = pedir_duplicar(cliente, 2)

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca365_solo_se_mira_el_padre_directo(cliente_con_datos_anteriores):
    copia = duplicar_tarea(cliente_con_datos_anteriores, 3)

    assert copia == nodo(tarea_esperada(6, "T", 2))
