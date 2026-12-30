"""Pruebas de `GET /tasks/summary` (HU-19).

Los caracteres descompuestos (letra y marca por separado) se escriben con
escapes, para que ningun editor los convierta en uno solo.
"""

from collections import Counter

import pytest

from tests.utilidades import (
    crear_tarea,
    crear_tareas_de,
    crear_trabajo_de_ejemplo,
    modificar_tarea,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")


def pedir_resumen(cliente):
    """Pide el resumen, comprueba el 200 y devuelve el cuerpo."""
    respuesta = cliente.get("/tasks/summary")
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def leer_personas(resumen):
    """Devuelve el `assigned_to` de cada grupo, en el orden recibido."""
    return [grupo["assigned_to"] for grupo in resumen["by_person"]]


def leer_tareas_por_persona(resumen):
    """Devuelve pares (persona, numero de tareas), en el orden recibido."""
    return [
        (grupo["assigned_to"], grupo["tasks"])
        for grupo in resumen["by_person"]
    ]


# --- por estado


def test_ca266_sin_tareas_todo_esta_a_cero(cliente):
    assert pedir_resumen(cliente) == {
        "by_status": {
            "pendiente": {"tasks": 0, "hours": 0},
            "en progreso": {"tasks": 0, "hours": 0},
            "en revisión": {"tasks": 0, "hours": 0},
            "completada": {"tasks": 0, "hours": 0},
        },
        "by_person": [{"assigned_to": None, "tasks": 0, "hours": 0}],
    }


def test_ca267_tareas_y_horas_por_estado(cliente):
    crear_trabajo_de_ejemplo(cliente)

    assert pedir_resumen(cliente)["by_status"] == {
        "pendiente": {"tasks": 2, "hours": 3},
        "en progreso": {"tasks": 1, "hours": 1.5},
        "en revisión": {"tasks": 1, "hours": 0.5},
        "completada": {"tasks": 2, "hours": 11},
    }


# --- por persona


def test_ca268_la_misma_persona_aparece_una_sola_vez(cliente):
    crear_tarea(
        cliente, {"title": "T", "assigned_to": "José", "effort_hours": 2}
    )
    crear_tarea(
        cliente, {"title": "T", "assigned_to": "JOSE", "effort_hours": 3}
    )

    assert pedir_resumen(cliente)["by_person"] == [
        {"assigned_to": "José", "tasks": 2, "hours": 5},
        {"assigned_to": None, "tasks": 0, "hours": 0},
    ]


def test_ca269_cuentan_las_subtareas_y_las_completadas(cliente):
    crear_tarea(
        cliente, {"title": "T", "assigned_to": "Ana", "effort_hours": 2}
    )
    crear_tarea(cliente, {"title": "T", "effort_hours": 1.5, "parent_id": 1})
    crear_tarea(
        cliente,
        {
            "title": "T",
            "assigned_to": "Ana",
            "effort_hours": 1,
            "status": "completada",
        },
    )

    assert pedir_resumen(cliente)["by_person"] == [
        {"assigned_to": "Ana", "tasks": 2, "hours": 3},
        {"assigned_to": None, "tasks": 1, "hours": 1.5},
    ]


def test_ca270_la_suma_de_horas_es_exacta(cliente):
    for horas in (0.1, 0.2):
        crear_tarea(
            cliente,
            {"title": "T", "assigned_to": "Ana", "effort_hours": horas},
        )

    resumen = pedir_resumen(cliente)

    # Sin tolerancia: 0.1 + 0.2 en binario da 0.30000000000000004.
    assert resumen["by_status"]["pendiente"]["hours"] == 0.3
    assert resumen["by_person"][0]["assigned_to"] == "Ana"
    assert resumen["by_person"][0]["hours"] == 0.3


def test_ca271_el_nombre_es_el_de_la_tarea_de_id_mas_bajo(cliente):
    crear_tareas_de(cliente, "Ana", "JOSE", "José")
    modificar_tarea(cliente, 1, {"title": "T", "assigned_to": "jose"})

    resumen = pedir_resumen(cliente)

    assert leer_tareas_por_persona(resumen) == [("jose", 3), (None, 0)]


def test_ca272_las_personas_se_agrupan_como_en_el_filtro(cliente):
    crear_tareas_de(
        cliente,
        "Peña",
        "Pena",
        "PEN\u0303A",
        "Ana",
        "Ana ",
        "José",
        "José Luis",
        "Conceição",
        "Conceicao",
    )

    resumen = pedir_resumen(cliente)

    # Aqui no se comprueba el orden: es de CA-274 a CA-277.
    assert Counter(leer_tareas_por_persona(resumen)) == Counter(
        [
            ("Ana", 2),
            ("Conceição", 2),
            ("José", 1),
            ("José Luis", 1),
            ("Pena", 1),
            ("Peña", 2),
            (None, 0),
        ]
    )


def test_ca273_ver_el_resumen_no_cambia_ningun_dato(cliente, ruta_db):
    crear_tareas_de(cliente, "José", "JOSE")
    contenido_previo = ruta_db.read_bytes()
    pedir_resumen(cliente)

    respuesta = cliente.get("/tasks/2")

    assert respuesta.status_code == 200
    assert respuesta.json()["assigned_to"] == "JOSE"
    assert ruta_db.read_bytes() == contenido_previo


# --- orden de las personas


@pytest.mark.parametrize(
    ("personas", "orden"),
    [
        pytest.param(
            ["Luis", None, "Ana"],
            ["Ana", "Luis", None],
            id="ca274 sin asignar al final",
        ),
        pytest.param(
            ["Peoria", "Peña", "Penzo", "Penka"],
            ["Penka", "Penzo", "Peña", "Peoria", None],
            id="ca275 enie entre n y o",
        ),
        pytest.param(
            ["Zoe", "beto", "Ángel"],
            ["Ángel", "beto", "Zoe", None],
            id="ca276 sin mayusculas ni marcas",
        ),
        pytest.param(
            ["Anabel", "Ana María", "Ana"],
            ["Ana", "Ana María", "Anabel", None],
            id="ca277 espacio antes que las letras",
        ),
    ],
)
def test_ca274_275_276_277_orden_alfabetico(cliente, personas, orden):
    crear_tareas_de(cliente, *personas)

    assert leer_personas(pedir_resumen(cliente)) == orden
