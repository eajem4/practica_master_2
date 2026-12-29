"""Pruebas de la carga de la jerarquia al arrancar (HU-13).

Como en `test_persistencia.py`, cada prueba prepara el fichero de datos y
arranca la aplicacion cuando le toca.
"""

import json

import pytest

from tests.utilidades import (
    TODOS_LOS_DATOS,
    arrancar,
    crear_cadena,
    error_al_arrancar,
    reiniciar,
    tarea_esperada,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")

# Los ficheros se escriben literales, sin generarlos con los modelos.
FORMATO_SPRINT_2 = """{
  "ultimo_id": 2,
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null},
    {"id": 2, "title": "Revisar contrato",
     "description": "Leer las cláusulas", "priority": "alta",
     "effort_hours": 2.5, "status": "en progreso", "assigned_to": "Ana"}
  ]
}"""

PADRE_INEXISTENTE = '{"tareas": [{"id": 1, "title": "A", "parent_id": 999}]}'

CICLO_DE_DOS = """{"tareas": [
  {"id": 1, "title": "A", "parent_id": 2},
  {"id": 2, "title": "B", "parent_id": 1}
]}"""

CICLO_DE_UNA = '{"tareas": [{"id": 1, "title": "A", "parent_id": 1}]}'

# La tarea 1 cuelga del ciclo, pero no esta dentro de el.
CICLO_CON_UNA_TAREA_COLGADA = """{"tareas": [
  {"id": 1, "title": "A", "parent_id": 2},
  {"id": 2, "title": "B", "parent_id": 3},
  {"id": 3, "title": "C", "parent_id": 2}
]}"""

CICLO_Y_PADRE_INEXISTENTE = """{"tareas": [
  {"id": 1, "title": "A", "parent_id": 2},
  {"id": 2, "title": "B", "parent_id": 1},
  {"id": 3, "title": "C", "parent_id": 999}
]}"""

PADRE_POSTERIOR = """{"tareas": [
  {"id": 1, "title": "A", "parent_id": 2},
  {"id": 2, "title": "B"}
]}"""


def cadena_en_json(niveles, *otras):
    """Fichero con una cadena de N niveles y, despues, las tareas `otras`."""
    cadena = [{"id": 1, "title": "S"}] + [
        {"id": id_tarea, "title": "S", "parent_id": id_tarea - 1}
        for id_tarea in range(2, niveles + 1)
    ]
    return json.dumps({"tareas": [*cadena, *otras]})


def motivo_al_arrancar(ruta, texto):
    """Escribe el fichero, exige que el arranque falle y da el motivo."""
    ruta.write_text(texto, encoding="utf-8")
    mensaje = error_al_arrancar()
    prefijo = f"No se ha podido cargar {ruta}: "
    assert mensaje.startswith(prefijo)
    return mensaje.removeprefix(prefijo)


def motivos_de_ciclo(*ids):
    """Motivos admitidos: basta con senalar una tarea del ciclo (P-19)."""
    return {
        f"parent_id: la tarea {id_tarea} forma parte de un ciclo"
        for id_tarea in ids
    }


# --- jerarquia valida


def test_ca135_reiniciar_conserva_la_jerarquia():
    with arrancar() as cliente:
        crear_cadena(cliente, 3)

    with reiniciar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        tarea_esperada(1, "A"),
        tarea_esperada(2, "S", padre=1),
        tarea_esperada(3, "S", padre=2),
    ]


def test_ca136_carga_el_formato_del_sprint_2(ruta_db):
    ruta_db.write_text(FORMATO_SPRINT_2, encoding="utf-8")

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        tarea_esperada(1, "A"),
        {"id": 2, **TODOS_LOS_DATOS, "parent_id": None},
    ]


def test_ca142_carga_una_cadena_de_10_niveles(ruta_db):
    ruta_db.write_text(cadena_en_json(10), encoding="utf-8")

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [tarea_esperada(1, "S")] + [
        tarea_esperada(id_tarea, "S", padre=id_tarea - 1)
        for id_tarea in range(2, 11)
    ]


def test_ca143_el_padre_puede_ir_despues_que_la_subtarea(ruta_db):
    ruta_db.write_text(PADRE_POSTERIOR, encoding="utf-8")

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        tarea_esperada(1, "A", padre=2),
        tarea_esperada(2, "B"),
    ]


# --- jerarquia no valida


def test_ca137_padre_inexistente_impide_arrancar(ruta_db):
    motivo = motivo_al_arrancar(ruta_db, PADRE_INEXISTENTE)

    assert motivo == "parent_id: la tarea 1 tiene un padre que no existe"


def test_ca138_un_ciclo_impide_arrancar(ruta_db):
    motivo = motivo_al_arrancar(ruta_db, CICLO_DE_DOS)

    assert motivo in motivos_de_ciclo(1, 2)


def test_ca139_colgar_de_si_misma_impide_arrancar(ruta_db):
    motivo = motivo_al_arrancar(ruta_db, CICLO_DE_UNA)

    assert motivo in motivos_de_ciclo(1)


def test_ca201_el_motivo_senala_una_tarea_de_dentro_del_ciclo(ruta_db):
    motivo = motivo_al_arrancar(ruta_db, CICLO_CON_UNA_TAREA_COLGADA)

    assert motivo in motivos_de_ciclo(2, 3)


def test_ca140_once_niveles_impiden_arrancar(ruta_db):
    motivo = motivo_al_arrancar(ruta_db, cadena_en_json(11))

    assert motivo == "parent_id: la tarea 11 supera el máximo de 10 niveles"


@pytest.mark.parametrize(
    "contenido",
    [
        pytest.param(PADRE_INEXISTENTE, id="padre inexistente"),
        pytest.param(CICLO_DE_DOS, id="ciclo"),
        pytest.param(cadena_en_json(11), id="demasiados niveles"),
    ],
)
def test_ca141_el_fichero_no_valido_queda_como_estaba(ruta_db, contenido):
    ruta_db.write_text(contenido, encoding="utf-8")
    contenido_previo = ruta_db.read_bytes()

    error_al_arrancar()

    assert ruta_db.read_bytes() == contenido_previo


@pytest.mark.parametrize("padre", ['"1"', "0", "true"])
def test_ca144_padre_de_tipo_no_valido_impide_arrancar(ruta_db, padre):
    motivo = motivo_al_arrancar(
        ruta_db,
        '{"tareas": [{"id": 1, "title": "A"}, '
        f'{{"id": 2, "title": "B", "parent_id": {padre}}}]}}',
    )

    assert "parent_id" in motivo


# --- orden de los motivos


def test_ca203_el_padre_inexistente_va_antes_que_el_ciclo(ruta_db):
    motivo = motivo_al_arrancar(ruta_db, CICLO_Y_PADRE_INEXISTENTE)

    assert motivo == "parent_id: la tarea 3 tiene un padre que no existe"


def test_ca204_el_padre_inexistente_va_antes_que_los_niveles(ruta_db):
    contenido = cadena_en_json(
        11, {"id": 12, "title": "S", "parent_id": 999}
    )

    motivo = motivo_al_arrancar(ruta_db, contenido)

    assert motivo == "parent_id: la tarea 12 tiene un padre que no existe"


def test_ca205_el_ciclo_va_antes_que_los_niveles(ruta_db):
    contenido = cadena_en_json(
        11,
        {"id": 12, "title": "S", "parent_id": 13},
        {"id": 13, "title": "S", "parent_id": 12},
    )

    motivo = motivo_al_arrancar(ruta_db, contenido)

    assert motivo in motivos_de_ciclo(12, 13)
