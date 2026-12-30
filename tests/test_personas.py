"""Pruebas de como se guarda el nombre de la persona asignada (HU-16)."""

import pytest

from tests.utilidades import (
    TODOS_LOS_DATOS,
    arrancar,
    crear_tarea,
    leer_fichero_de_datos,
    modificar_tarea,
    tarea_esperada,
)

# Fichero guardado antes del sprint 4, cuando los nombres no se recortaban.
# Es literal, sin generarlo con los modelos: `\t` y `\n` son escapes de JSON.
NOMBRES_SIN_RECORTAR = r"""{"ultimo_id": 4, "tareas": [
  {"id": 1, "title": " A ", "description": "", "priority": "media",
   "effort_hours": 0.0, "status": "pendiente", "assigned_to": " Ana ",
   "parent_id": null},
  {"id": 2, "title": "B", "description": "", "priority": "media",
   "effort_hours": 0.0, "status": "pendiente", "assigned_to": "",
   "parent_id": null},
  {"id": 3, "title": "C", "description": "", "priority": "media",
   "effort_hours": 0.0, "status": "pendiente", "assigned_to": "   ",
   "parent_id": null},
  {"id": 4, "title": "D", "description": "", "priority": "media",
   "effort_hours": 0.0, "status": "pendiente", "assigned_to": "\tLuis\n",
   "parent_id": null}
]}"""


def leer_personas_guardadas(ruta):
    """Devuelve la persona de cada tarea del fichero de datos, por id."""
    tareas = leer_fichero_de_datos(ruta)["tareas"]
    return {tarea["id"]: tarea["assigned_to"] for tarea in tareas}


# --- alta


@pytest.mark.parametrize(
    ("enviado", "guardado"),
    [
        pytest.param("\t Ana \n", "Ana", id="tabulador y salto"),
        pytest.param(" Ana María ", "Ana María", id="nombre y apellido"),
        pytest.param(" José  Luis ", "José  Luis", id="dos interiores"),
    ],
)
def test_ca206_crear_quita_los_espacios_de_alrededor(
    cliente, enviado, guardado
):
    tarea = crear_tarea(cliente, {"title": "A", "assigned_to": enviado})

    assert tarea["assigned_to"] == guardado


@pytest.mark.parametrize(
    "enviado",
    [
        pytest.param("", id="vacio"),
        pytest.param("   ", id="espacios"),
        pytest.param("\t\n", id="tabulador y salto"),
    ],
)
def test_ca207_crear_con_nombre_en_blanco_deja_sin_asignar(cliente, enviado):
    tarea = crear_tarea(cliente, {"title": "A", "assigned_to": enviado})

    assert tarea["assigned_to"] is None


def test_ca208_crear_guarda_el_nombre_corregido_en_el_fichero(
    cliente, ruta_db
):
    crear_tarea(cliente, {"title": "A", "assigned_to": " Ana "})
    crear_tarea(cliente, {"title": "B", "assigned_to": "   "})

    assert leer_personas_guardadas(ruta_db) == {1: "Ana", 2: None}


# --- modificacion


@pytest.mark.parametrize(
    ("enviado", "guardado"),
    [
        pytest.param(" Luis ", "Luis", id="un nombre"),
        pytest.param(" Ana María ", "Ana María", id="nombre y apellido"),
        pytest.param("", None, id="vacio"),
        pytest.param("   ", None, id="espacios"),
        pytest.param("\t\n", None, id="tabulador y salto"),
    ],
)
def test_ca209_modificar_solo_corrige_la_persona(cliente, enviado, guardado):
    crear_tarea(cliente, TODOS_LOS_DATOS)
    datos = {"title": " A ", "description": " B ", "assigned_to": enviado}

    tarea = modificar_tarea(cliente, 1, datos)

    assert {campo: tarea[campo] for campo in datos} == {
        "title": " A ",
        "description": " B ",
        "assigned_to": guardado,
    }


@pytest.mark.parametrize(
    ("enviado", "guardado"),
    [
        pytest.param(" Luis ", "Luis", id="un nombre"),
        pytest.param("   ", None, id="espacios"),
    ],
)
def test_ca210_modificar_guarda_el_nombre_corregido_en_el_fichero(
    cliente, ruta_db, enviado, guardado
):
    crear_tarea(cliente, TODOS_LOS_DATOS)

    modificar_tarea(cliente, 1, {"title": "A", "assigned_to": enviado})

    assert leer_personas_guardadas(ruta_db) == {1: guardado}


# --- carga del fichero


def test_ca211_cargar_corrige_los_nombres(ruta_db):
    ruta_db.write_text(NOMBRES_SIN_RECORTAR, encoding="utf-8")

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        {**tarea_esperada(1, " A "), "assigned_to": "Ana"},
        tarea_esperada(2, "B"),
        tarea_esperada(3, "C"),
        {**tarea_esperada(4, "D"), "assigned_to": "Luis"},
    ]


def test_ca212_cargar_no_escribe_en_el_fichero(ruta_db):
    ruta_db.write_text(NOMBRES_SIN_RECORTAR, encoding="utf-8")
    contenido_previo = ruta_db.read_bytes()

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert ruta_db.read_bytes() == contenido_previo


def test_ca213_el_siguiente_cambio_guarda_los_nombres_corregidos(ruta_db):
    ruta_db.write_text(NOMBRES_SIN_RECORTAR, encoding="utf-8")

    with arrancar() as cliente:
        crear_tarea(cliente, {"title": "B"})

    assert leer_personas_guardadas(ruta_db) == {
        1: "Ana",
        2: None,
        3: None,
        4: "Luis",
        5: None,
    }
