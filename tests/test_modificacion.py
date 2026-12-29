"""Pruebas de `PUT /tasks/{id}` (HU-06)."""

import pytest

from tests.utilidades import (
    PETICION_EN_TEXTO_PLANO,
    PETICION_NO_UTF8,
    PETICION_SIN_CUERPO,
    TODOS_LOS_DATOS,
    VALORES_POR_DEFECTO,
    arrancar,
    comprobar_campos_incorrectos,
    comprobar_formato_de_errores,
    crear_tarea,
    modificar_con_guardado_fallido,
    modificar_tarea,
    peticion_json,
    reiniciar,
)

DATOS_COMPLETADA = {**TODOS_LOS_DATOS, "status": "completada"}


# --- modificacion correcta


def test_ca50_modificar_un_dato_devuelve_la_tarea_nueva(cliente):
    crear_tarea(cliente, TODOS_LOS_DATOS)

    respuesta = cliente.put("/tasks/1", json=DATOS_COMPLETADA)

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "id": 1,
        **DATOS_COMPLETADA,
        "parent_id": None,
    }


def test_ca51_la_modificacion_se_ve_al_consultar(cliente):
    crear_tarea(cliente, TODOS_LOS_DATOS)
    modificar_tarea(cliente, 1, DATOS_COMPLETADA)

    respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "id": 1,
        **DATOS_COMPLETADA,
        "parent_id": None,
    }


def test_ca52_modificar_todos_los_datos(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.put("/tasks/1", json=TODOS_LOS_DATOS)

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "id": 1,
        **TODOS_LOS_DATOS,
        "parent_id": None,
    }


def test_ca53_modificar_no_cambia_las_demas_ni_el_orden(cliente):
    primera, _, tercera = [
        crear_tarea(cliente, {"title": titulo}) for titulo in ("A", "B", "C")
    ]
    modificar_tarea(cliente, 2, TODOS_LOS_DATOS)

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        primera,
        {"id": 2, **TODOS_LOS_DATOS, "parent_id": None},
        tercera,
    ]


def test_ca58_la_modificacion_se_conserva_al_reiniciar():
    with arrancar() as cliente:
        crear_tarea(cliente, {"title": "A"})
        modificar_tarea(cliente, 1, TODOS_LOS_DATOS)

    with reiniciar() as cliente:
        respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "id": 1,
        **TODOS_LOS_DATOS,
        "parent_id": None,
    }


def test_ca59_los_datos_no_enviados_vuelven_a_su_valor_por_defecto(cliente):
    crear_tarea(cliente, TODOS_LOS_DATOS)

    respuesta = cliente.put("/tasks/1", json={"title": "B"})

    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": 1, "title": "B", **VALORES_POR_DEFECTO}


def test_ca60_id_enviado_al_modificar_se_ignora(cliente):
    crear_tarea(cliente, {"title": "A"})
    modificar_tarea(cliente, 1, {"id": 50, "title": "B"})

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        {"id": 1, "title": "B", **VALORES_POR_DEFECTO}
    ]


def test_ca87_horas_en_texto_se_devuelven_como_numero(cliente):
    crear_tarea(cliente, {"title": "A"})

    tarea = modificar_tarea(
        cliente, 1, {"title": "B", "effort_hours": "2.5"}
    )

    assert tarea["effort_hours"] == 2.5


# --- tarea inexistente y datos no validos


def test_ca54_modificar_tarea_inexistente_da_404(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.put("/tasks/999", json={"title": "B"})

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Tarea no encontrada"}


def test_ca55_modificar_tarea_inexistente_no_cambia_nada(cliente):
    tarea = crear_tarea(cliente, {"title": "A"})
    rechazada = cliente.put("/tasks/999", json={"title": "B"})
    assert rechazada.status_code == 404

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [tarea]


@pytest.mark.parametrize(
    ("datos", "campo"),
    [
        pytest.param(
            {"description": "Sin título"}, "title", id="sin title"
        ),
        pytest.param({"title": "   "}, "title", id="title en blanco"),
        pytest.param(
            {"title": "B", "priority": "urgente"}, "priority", id="priority"
        ),
        pytest.param(
            {"title": "B", "status": "cancelada"}, "status", id="status"
        ),
        pytest.param(
            {"title": "B", "effort_hours": -1},
            "effort_hours",
            id="effort_hours",
        ),
    ],
)
def test_ca56_modificar_con_dato_no_valido_da_422(cliente, datos, campo):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.put("/tasks/1", json=datos)

    comprobar_campos_incorrectos(respuesta, campo)


def test_ca57_modificacion_rechazada_no_cambia_la_tarea(cliente):
    tarea = crear_tarea(cliente, TODOS_LOS_DATOS)
    rechazada = cliente.put(
        "/tasks/1", json={"title": "B", "priority": "urgente"}
    )
    assert rechazada.status_code == 422

    respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea


def test_ca91_modificar_con_id_no_entero_da_422(cliente):
    respuesta = cliente.put("/tasks/abc", json={"title": "B"})

    assert respuesta.status_code == 422


def test_ca92_dato_no_valido_en_tarea_inexistente_da_422(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.put(
        "/tasks/999", json={"title": "B", "priority": "urgente"}
    )

    comprobar_campos_incorrectos(respuesta, "priority")


def test_ca117_cuerpo_que_no_es_utf8_da_400(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.put("/tasks/1", **PETICION_NO_UTF8)

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "detail": "There was an error parsing the body"
    }


@pytest.mark.parametrize(
    "peticion",
    [
        pytest.param(peticion_json('{"title": '), id="json mal escrito"),
        pytest.param(peticion_json("[]"), id="lista"),
        pytest.param(PETICION_SIN_CUERPO, id="sin cuerpo"),
        pytest.param(PETICION_EN_TEXTO_PLANO, id="texto plano"),
    ],
)
def test_ca118_cuerpo_entero_no_valido_da_422(cliente, peticion):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.put("/tasks/1", **peticion)

    for error in comprobar_formato_de_errores(respuesta):
        assert error["loc"][0] == "body"


@pytest.mark.parametrize(
    ("id_tarea", "datos", "codigo"),
    [
        pytest.param(
            1, {"title": "B", "priority": "urgente"}, 422, id="no valida"
        ),
        pytest.param(999, {"title": "B"}, 404, id="inexistente"),
    ],
)
def test_ca119_modificacion_rechazada_no_cambia_el_fichero(
    cliente, ruta_db, id_tarea, datos, codigo
):
    crear_tarea(cliente, {"title": "A"})
    contenido_previo = ruta_db.read_bytes()

    respuesta = cliente.put(f"/tasks/{id_tarea}", json=datos)

    assert respuesta.status_code == codigo
    assert ruta_db.read_bytes() == contenido_previo


# --- guardado fallido


def test_ca61_guardado_fallido_da_500_con_mensaje(cliente_sin_relanzar):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})

    respuesta = modificar_con_guardado_fallido(
        cliente_sin_relanzar, 1, {"title": "C"}
    )

    assert respuesta.status_code == 500
    # Un error no controlado tambien da 500, pero en texto plano.
    assert respuesta.headers["content-type"] == "application/json"
    assert respuesta.json() == {"detail": "No se ha podido guardar la tarea"}


def test_ca62_guardado_fallido_no_cambia_la_tarea(cliente_sin_relanzar):
    tarea = crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})
    fallida = modificar_con_guardado_fallido(
        cliente_sin_relanzar, 1, {"title": "C"}
    )
    assert fallida.status_code == 500

    respuesta = cliente_sin_relanzar.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea


def test_ca63_guardado_fallido_no_cambia_el_fichero(
    cliente_sin_relanzar, ruta_db
):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})
    contenido_previo = ruta_db.read_bytes()

    fallida = modificar_con_guardado_fallido(
        cliente_sin_relanzar, 1, {"title": "C"}
    )

    assert fallida.status_code == 500
    assert ruta_db.read_bytes() == contenido_previo
