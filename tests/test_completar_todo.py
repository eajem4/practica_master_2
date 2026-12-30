"""Pruebas de `POST /tasks/{id}/complete` (HU-21)."""

import pytest

from tests.test_arbol import nodo, pedir_arbol
from tests.utilidades import (
    NO_GUARDADA,
    TODOS_LOS_DATOS,
    arrancar,
    comprobar_error,
    crear_arbol,
    crear_cadena,
    crear_subtarea,
    crear_tarea,
    datos_anteriores,
    eliminar_tarea,
    escribir_fichero_de_datos,
    guardado_que_admite,
    hacer_foto,
    leer_cuerpo,
    leer_lugares,
    limite_de_escritura,
    pedir_completar,
    reiniciar,
    tarea_esperada,
    trabajo_de_ejemplo,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")


def completada(tarea):
    """La misma tarea, en estado `completada`."""
    return {**tarea, "status": "completada"}


# --- respuesta


def test_ca310_responde_con_el_arbol_completado(cliente_con_trabajo):
    primera, segunda, tercera, cuarta, quinta = map(
        completada, trabajo_de_ejemplo()[:5]
    )

    respuesta = pedir_completar(cliente_con_trabajo, 1)

    assert leer_cuerpo(respuesta, 200) == nodo(
        primera, nodo(segunda, nodo(cuarta, nodo(quinta))), nodo(tercera)
    )


def test_ca311_la_respuesta_es_la_del_arbol(cliente):
    crear_arbol(cliente)
    completado = leer_cuerpo(pedir_completar(cliente, 1), 200)

    assert pedir_arbol(cliente, 1) == completado


def test_ca318_completa_aunque_el_padre_este_completado(ruta_db):
    tareas = [*datos_anteriores(), tarea_esperada(6, "T", 3)]
    escribir_fichero_de_datos(ruta_db, tareas)

    with arrancar() as cliente:
        respuesta = pedir_completar(cliente, 2)

    segunda, tercera, sexta = (completada(tareas[n - 1]) for n in (2, 3, 6))
    assert leer_cuerpo(respuesta, 200) == nodo(
        segunda, nodo(tercera, nodo(sexta))
    )


def test_ca319_completa_lo_que_falte_de_una_completada(
    cliente_con_datos_anteriores,
):
    primera, segunda, tercera = map(completada, datos_anteriores()[:3])

    respuesta = pedir_completar(cliente_con_datos_anteriores, 1)

    assert leer_cuerpo(respuesta, 200) == nodo(
        primera, nodo(segunda, nodo(tercera))
    )


# --- que cambia y que no


def test_ca312_solo_cambia_el_estado_de_la_rama(cliente):
    primera = crear_tarea(cliente, {"title": "A"})
    segunda = crear_tarea(cliente, {**TODOS_LOS_DATOS, "parent_id": 1})
    tercera = crear_subtarea(cliente, 2)
    cuarta = crear_tarea(cliente, {"title": "D"})
    leer_cuerpo(pedir_completar(cliente, 2), 200)

    respuesta = cliente.get("/tasks")

    assert leer_cuerpo(respuesta, 200) == [
        primera,
        completada(segunda),
        completada(tercera),
        cuarta,
    ]


def test_ca313_se_conserva_al_reiniciar():
    with arrancar() as cliente:
        creadas = crear_cadena(cliente, 3)
        leer_cuerpo(pedir_completar(cliente, 1), 200)

    with reiniciar() as cliente:
        respuesta = cliente.get("/tasks")

    assert leer_cuerpo(respuesta, 200) == [
        completada(tarea) for tarea in creadas
    ]


def test_ca320_si_ya_estaba_todo_completado_nada_cambia(ruta_db):
    # Sin `ultimo_id`: si se guardara, el fichero cambiaria.
    ruta_db.write_text(
        '{"tareas": [{"id": 1, "title": "A", "status": "completada"}, '
        '{"id": 2, "title": "B", "status": "completada", "parent_id": 1}]}',
        encoding="utf-8",
    )

    with arrancar() as cliente:
        previa = hacer_foto(cliente, ruta_db)
        respuesta = pedir_completar(cliente, 1)
        posterior = hacer_foto(cliente, ruta_db)

    assert leer_cuerpo(respuesta, 200) == nodo(
        completada(tarea_esperada(1, "A")),
        nodo(completada(tarea_esperada(2, "B", 1))),
    )
    assert posterior == previa


def test_ca370_no_se_reutiliza_el_id_de_una_eliminada():
    with arrancar() as cliente:
        crear_tarea(cliente, {"title": "A"})
        crear_tarea(cliente, {"title": "B"})
        eliminar_tarea(cliente, 2)
        leer_cuerpo(pedir_completar(cliente, 1), 200)

    with reiniciar() as cliente:
        tarea = crear_tarea(cliente, {"title": "Z"})

    assert tarea["id"] == 3


# --- guardado fallido


def test_ca314_guardado_fallido_da_500_con_mensaje(cliente_sin_relanzar):
    crear_cadena(cliente_sin_relanzar, 3)

    with limite_de_escritura(1):
        respuesta = pedir_completar(cliente_sin_relanzar, 1)

    comprobar_error(respuesta, 500, NO_GUARDADA)


def test_ca315_si_no_caben_todas_no_se_completa_ninguna(
    cliente_sin_relanzar, ruta_db
):
    crear_cadena(cliente_sin_relanzar, 3)
    previa = hacer_foto(cliente_sin_relanzar, ruta_db)

    # `completada` ocupa 1 byte mas que `pendiente`: solo cabe una.
    with guardado_que_admite(ruta_db, 1):
        respuesta = pedir_completar(cliente_sin_relanzar, 1)

    comprobar_error(respuesta, 500, NO_GUARDADA)
    assert hacer_foto(cliente_sin_relanzar, ruta_db) == previa


# --- errores


def test_ca316_completar_una_inexistente_da_404(cliente, ruta_db):
    crear_tarea(cliente, {"title": "A"})
    previa = hacer_foto(cliente, ruta_db)

    respuesta = pedir_completar(cliente, 999)

    comprobar_error(respuesta, 404, "Tarea no encontrada")
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca317_completar_con_id_no_entero_da_422(cliente):
    respuesta = pedir_completar(cliente, "abc")

    assert leer_lugares(respuesta) == {("path", "id")}
