"""Pruebas de crear subtareas y verlas en el listado (HU-11)."""

import pytest

from tests.utilidades import (
    DEMASIADOS_NIVELES,
    comprobar_campos_incorrectos,
    comprobar_error,
    comprobar_padre_inexistente,
    crear_cadena,
    crear_subtarea,
    crear_tarea,
    leer_fichero_de_datos,
    pedir_subtarea,
    tarea_esperada,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")


# --- alta


def test_ca121_crear_subtarea_da_201_con_su_padre(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.post("/tasks", json={"title": "B", "parent_id": 1})

    assert respuesta.status_code == 201
    assert respuesta.json() == tarea_esperada(2, "B", padre=1)


def test_ca122_el_padre_se_guarda_en_el_fichero(cliente, ruta_db):
    crear_tarea(cliente, {"title": "A"})

    crear_subtarea(cliente, 1)

    guardadas = leer_fichero_de_datos(ruta_db)["tareas"]
    # La spec no fija el orden dentro del fichero: se compara por id.
    assert sorted(guardadas, key=lambda tarea: tarea["id"]) == [
        tarea_esperada(1, "A"),
        tarea_esperada(2, "S", padre=1),
    ]


def test_ca123_crear_subtarea_no_cambia_el_padre(cliente):
    padre = crear_tarea(cliente, {"title": "A"})
    subtarea = crear_subtarea(cliente, 1)
    assert subtarea.get("parent_id") == 1

    respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == padre


def test_ca124_padre_nulo_crea_una_tarea_principal(cliente):
    respuesta = cliente.post("/tasks", json={"title": "A", "parent_id": None})

    assert respuesta.status_code == 201
    assert respuesta.json() == tarea_esperada(1, "A")


# --- padre inexistente


def test_ca125_padre_inexistente_da_422(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = pedir_subtarea(cliente, 999)

    comprobar_padre_inexistente(respuesta)


def test_ca126_padre_inexistente_no_cambia_el_fichero(cliente, ruta_db):
    crear_tarea(cliente, {"title": "A"})
    contenido_previo = ruta_db.read_bytes()

    respuesta = pedir_subtarea(cliente, 999)

    assert respuesta.status_code == 422
    assert ruta_db.read_bytes() == contenido_previo


def test_ca127_padre_inexistente_no_consume_id(cliente):
    crear_tarea(cliente, {"title": "A"})
    rechazada = pedir_subtarea(cliente, 999)
    assert rechazada.status_code == 422

    nueva = crear_tarea(cliente, {"title": "B"})

    assert nueva["id"] == 2


def test_ca128_una_tarea_nueva_no_puede_ser_su_propio_padre(cliente):
    respuesta = pedir_subtarea(cliente, 1)

    comprobar_padre_inexistente(respuesta)


# --- maximo de niveles


def test_ca129_se_puede_crear_en_el_nivel_10(cliente):
    crear_cadena(cliente, 9)

    respuesta = pedir_subtarea(cliente, 9)

    assert respuesta.status_code == 201
    assert respuesta.json() == tarea_esperada(10, "S", padre=9)


def test_ca130_crear_en_el_nivel_11_da_409(cliente):
    crear_cadena(cliente, 10)

    respuesta = pedir_subtarea(cliente, 10)

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)


def test_ca131_superar_los_niveles_no_cambia_el_fichero(cliente, ruta_db):
    crear_cadena(cliente, 10)
    contenido_previo = ruta_db.read_bytes()

    respuesta = pedir_subtarea(cliente, 10)

    assert respuesta.status_code == 409
    assert ruta_db.read_bytes() == contenido_previo


def test_ca132_superar_los_niveles_no_consume_id(cliente):
    crear_cadena(cliente, 10)
    rechazada = pedir_subtarea(cliente, 10)
    assert rechazada.status_code == 409

    nueva = crear_tarea(cliente, {"title": "B"})

    assert nueva["id"] == 11


# --- validacion


@pytest.mark.parametrize("padre", ["1", 1.5, 1.0, True, 0, -1], ids=repr)
def test_ca133_padre_no_valido_da_422(cliente_sin_relanzar, padre):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})

    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "B", "parent_id": padre}
    )

    comprobar_campos_incorrectos(respuesta, "parent_id")


def test_ca134_el_padre_no_se_comprueba_si_hay_otro_error(
    cliente_sin_relanzar,
):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "priority": "urgente", "parent_id": 999}
    )

    comprobar_campos_incorrectos(respuesta, "priority")


# --- listado


def test_ca186_listar_da_una_lista_plana_por_id(cliente):
    crear_tarea(cliente, {"title": "A"})
    crear_tarea(cliente, {"title": "B"})
    crear_subtarea(cliente, 1)
    crear_tarea(cliente, {"title": "D"})

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        tarea_esperada(1, "A"),
        tarea_esperada(2, "B"),
        tarea_esperada(3, "S", padre=1),
        tarea_esperada(4, "D"),
    ]
