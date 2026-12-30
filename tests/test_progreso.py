"""Pruebas de `GET /tasks/{id}/progress` (HU-17)."""

import json

import pytest

from tests.utilidades import (
    arrancar,
    comprobar_error,
    comprobar_formato_de_errores,
    comprobar_veo,
    crear_tarea,
    crear_trabajo_de_ejemplo,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")

ESTADOS = [
    "pendiente",
    "en progreso",
    pytest.param("en revisión", id="en revision"),
    "completada",
]


def pedir_progreso(cliente, id_tarea):
    """Pide el progreso, comprueba el 200 y devuelve el cuerpo."""
    respuesta = cliente.get(f"/tasks/{id_tarea}/progress")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def crear_con_horas(cliente, estado, horas, padre=None):
    """Crea una tarea con ese estado, esas horas y ese padre."""
    return crear_tarea(
        cliente,
        {
            "title": "T",
            "status": estado,
            "effort_hours": horas,
            "parent_id": padre,
        },
    )


def fichero_con_subtareas(completadas, total):
    """Fichero con la tarea 1 y sus subtareas, las primeras completadas."""
    subtareas = [
        {
            "id": numero + 1,
            "title": "S",
            "status": "completada" if numero <= completadas else "pendiente",
            "parent_id": 1,
        }
        for numero in range(1, total + 1)
    ]
    principal = {"id": 1, "title": "A", "status": "pendiente"}
    return json.dumps(
        {"ultimo_id": total + 1, "tareas": [principal, *subtareas]}
    )


# --- recuento


def test_ca245_progreso_de_una_tarea_con_descendientes(cliente):
    crear_trabajo_de_ejemplo(cliente)

    assert pedir_progreso(cliente, 1) == {
        "total_descendants": 4,
        "descendants_by_status": {
            "pendiente": 1,
            "en progreso": 1,
            "en revisión": 1,
            "completada": 1,
        },
        "completed_percentage": 25.0,
        "total_hours": 8.0,
        "pending_hours": 5.0,
    }


def test_ca246_la_propia_tarea_no_cuenta_en_el_porcentaje(cliente):
    crear_trabajo_de_ejemplo(cliente)

    assert pedir_progreso(cliente, 2) == {
        "total_descendants": 2,
        "descendants_by_status": {
            "pendiente": 1,
            "en progreso": 0,
            "en revisión": 1,
            "completada": 0,
        },
        "completed_percentage": 0.0,
        "total_hours": 4.5,
        "pending_hours": 1.5,
    }


# --- horas


def test_ca247_las_horas_incluyen_las_de_la_tarea(cliente):
    crear_con_horas(cliente, "pendiente", 2)
    crear_con_horas(cliente, "completada", 3, padre=1)
    crear_con_horas(cliente, "pendiente", 1.5, padre=1)

    progreso = pedir_progreso(cliente, 1)

    assert progreso["total_hours"] == 6.5
    assert progreso["pending_hours"] == 3.5


def test_ca248_la_suma_de_horas_es_exacta(cliente):
    crear_con_horas(cliente, "pendiente", 0.1)
    crear_con_horas(cliente, "pendiente", 0.2, padre=1)

    progreso = pedir_progreso(cliente, 1)

    # Sin tolerancia: 0.1 + 0.2 en binario da 0.30000000000000004.
    assert progreso["total_hours"] == 0.3
    assert progreso["pending_hours"] == 0.3


@pytest.mark.parametrize("estado", ESTADOS)
def test_ca251_horas_de_una_tarea_sin_subtareas(cliente, estado):
    crear_con_horas(cliente, estado, 2.5)

    progreso = pedir_progreso(cliente, 1)

    assert progreso["total_hours"] == 2.5
    assert progreso["pending_hours"] == (0 if estado == "completada" else 2.5)


# --- porcentaje


@pytest.mark.parametrize(
    ("completadas", "total", "porcentaje"),
    [
        (1, 2, 50.0),
        (1, 3, 33.3),
        (2, 3, 66.7),
        (1, 16, 6.3),
        (1, 3000, 0.0),
        (1999, 2000, 99.9),
        (2000, 2000, 100.0),
    ],
)
def test_ca249_el_porcentaje_se_redondea_a_un_decimal(
    ruta_db, completadas, total, porcentaje
):
    ruta_db.write_text(
        fichero_con_subtareas(completadas, total), encoding="utf-8"
    )

    with arrancar() as cliente:
        progreso = pedir_progreso(cliente, 1)

    assert progreso["completed_percentage"] == porcentaje


@pytest.mark.parametrize("estado", ESTADOS)
def test_ca250_sin_subtareas_depende_de_su_estado(cliente, estado):
    crear_tarea(cliente, {"title": "A", "status": estado})

    progreso = pedir_progreso(cliente, 1)

    assert progreso["total_descendants"] == 0
    assert progreso["descendants_by_status"] == {
        "pendiente": 0,
        "en progreso": 0,
        "en revisión": 0,
        "completada": 0,
    }
    assert progreso["completed_percentage"] == (
        100 if estado == "completada" else 0
    )


def test_ca252_puede_estar_al_100_con_horas_pendientes(cliente):
    crear_con_horas(cliente, "pendiente", 2)
    crear_con_horas(cliente, "completada", 3, padre=1)

    progreso = pedir_progreso(cliente, 1)

    assert progreso["completed_percentage"] == 100
    assert progreso["pending_hours"] == 2


# --- sin efectos y errores


def test_ca253_ver_el_progreso_no_cambia_ningun_dato(cliente, ruta_db):
    creadas = crear_trabajo_de_ejemplo(cliente)
    contenido_previo = ruta_db.read_bytes()
    pedir_progreso(cliente, 1)

    respuesta = cliente.get("/tasks")

    comprobar_veo(respuesta, creadas, *range(1, 7))
    assert [tarea["effort_hours"] for tarea in respuesta.json()] == [
        2,
        3,
        1.5,
        0.5,
        1,
        8,
    ]
    assert ruta_db.read_bytes() == contenido_previo


def test_ca254_progreso_de_una_tarea_inexistente_da_404(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.get("/tasks/999/progress")

    comprobar_error(respuesta, 404, "Tarea no encontrada")


def test_ca255_progreso_con_id_no_entero_da_422(cliente):
    respuesta = cliente.get("/tasks/abc/progress")

    errores = comprobar_formato_de_errores(respuesta)
    assert [error["loc"] for error in errores] == [["path", "id"]]
