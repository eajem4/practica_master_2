"""Pruebas de la carga de las tareas al arrancar la aplicacion (HU-05).

No usan las fixtures de cliente: cada prueba prepara el fichero de datos y
arranca la aplicacion cuando le toca. La ruta temporal ya esta fijada por la
fixture automatica `ruta_db`.
"""

import pytest

from tests.utilidades import (
    TODOS_LOS_DATOS,
    VALORES_POR_DEFECTO,
    arrancar,
    crear_tarea,
    error_al_arrancar,
    error_al_cargar,
    reiniciar,
)

# Los ficheros se escriben literales, sin generarlos con los modelos.
JSON_CORTADO = '{"tareas": ['

HORAS_INFINITAS = """{
  "ultimo_id": 2,
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": 0, "status": "pendiente", "assigned_to": null},
    {"id": 2, "title": "B", "description": "", "priority": "media",
     "effort_hours": Infinity, "status": "pendiente", "assigned_to": null}
  ]
}"""

FORMATO_SPRINT_1 = """{
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null},
    {"id": 2, "title": "Revisar contrato",
     "description": "Leer las cláusulas", "priority": "alta",
     "effort_hours": 2.5, "status": "en progreso", "assigned_to": "Ana"},
    {"id": 3, "title": "C"}
  ]
}"""

SPRINT_1_CON_TAREAS_1_Y_4 = """{
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null},
    {"id": 4, "title": "B", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null}
  ]
}"""

ULTIMO_ID_MENOR_QUE_EL_MAYOR = """{
  "ultimo_id": 1,
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null},
    {"id": 4, "title": "B", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null}
  ]
}"""

HORAS_EN_TEXTO = """{
  "ultimo_id": 1,
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": "2.5", "status": "pendiente", "assigned_to": null}
  ]
}"""


def escribir(ruta, texto):
    """Deja `texto` como contenido del fichero de datos."""
    ruta.write_text(texto, encoding="utf-8")


# --- reinicio


def test_ca37_reiniciar_conserva_las_tareas():
    with arrancar() as cliente:
        creadas = [
            crear_tarea(cliente, {"title": "Preparar informe"}),
            crear_tarea(cliente, TODOS_LOS_DATOS),
        ]

    with reiniciar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == creadas


def test_ca38_reiniciar_continua_la_numeracion():
    with arrancar() as cliente:
        crear_tarea(cliente, {"title": "A"})
        crear_tarea(cliente, {"title": "B"})

    with reiniciar() as cliente:
        nueva = crear_tarea(cliente, {"title": "C"})

    assert nueva["id"] == 3


# --- arranque sin fichero


def test_ca39_arrancar_sin_fichero_da_lista_vacia(ruta_db):
    assert not ruta_db.exists()

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_ca40_arrancar_sin_fichero_permite_crear(ruta_db):
    assert not ruta_db.exists()

    with arrancar() as cliente:
        tarea = crear_tarea(cliente, {"title": "A"})

    assert tarea["id"] == 1


# --- fichero danado o con tareas no validas


def test_ca41_json_cortado_impide_arrancar(ruta_db):
    escribir(ruta_db, JSON_CORTADO)

    mensaje = error_al_arrancar()

    assert mensaje.startswith(f"No se ha podido cargar {ruta_db}: ")


def test_ca42_json_cortado_queda_como_estaba(ruta_db):
    escribir(ruta_db, JSON_CORTADO)
    contenido_previo = ruta_db.read_bytes()

    error_al_arrancar()

    assert ruta_db.read_bytes() == contenido_previo


def test_ca43_cargar_json_cortado_explica_el_motivo(ruta_db):
    escribir(ruta_db, JSON_CORTADO)

    mensaje = error_al_cargar()

    prefijo = f"No se ha podido cargar {ruta_db}: "
    assert mensaje.startswith(prefijo)
    assert mensaje.removeprefix(prefijo).strip()


def test_ca44_tarea_no_valida_impide_arrancar(ruta_db):
    escribir(ruta_db, HORAS_INFINITAS)

    mensaje = error_al_arrancar()

    assert mensaje.startswith(f"No se ha podido cargar {ruta_db}: ")


def test_ca45_fichero_con_tarea_no_valida_queda_como_estaba(ruta_db):
    escribir(ruta_db, HORAS_INFINITAS)
    contenido_previo = ruta_db.read_bytes()

    error_al_arrancar()

    assert ruta_db.read_bytes() == contenido_previo


def test_ca46_cargar_tarea_no_valida_nombra_el_campo(ruta_db):
    escribir(ruta_db, HORAS_INFINITAS)

    mensaje = error_al_cargar()

    prefijo = f"No se ha podido cargar {ruta_db}: "
    assert mensaje.startswith(prefijo)
    assert "effort_hours" in mensaje.removeprefix(prefijo)


@pytest.mark.parametrize(
    "contenido",
    [
        pytest.param("[]", id="lista"),
        pytest.param("{}", id="sin tareas"),
        pytest.param(
            '{"ultimo_id": "x", "tareas": []}', id="ultimo_id no entero"
        ),
        pytest.param(
            '{"tareas": [{"id": 1, "title": "A"}, {"id": 1, "title": "B"}]}',
            id="id repetido",
        ),
        pytest.param('{"tareas": [{"id": "1", "title": "A"}]}', id="id texto"),
        pytest.param('{"tareas": [{"id": 0, "title": "A"}]}', id="id cero"),
    ],
)
def test_ca47_contenido_no_valido_impide_arrancar(ruta_db, contenido):
    escribir(ruta_db, contenido)

    mensaje = error_al_arrancar()

    # Seccion 8: el fallo es el de storage.cargar(), no uno sin controlar.
    assert mensaje.startswith(f"No se ha podido cargar {ruta_db}: ")


# --- formatos anteriores y datos que se adaptan


def test_ca48_carga_el_formato_del_sprint_1(ruta_db):
    escribir(ruta_db, FORMATO_SPRINT_1)

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        {"id": 1, "title": "A", **VALORES_POR_DEFECTO},
        {"id": 2, **TODOS_LOS_DATOS},
        {"id": 3, "title": "C", **VALORES_POR_DEFECTO},
    ]


def test_ca49_sin_ultimo_id_continua_desde_el_mayor_id(ruta_db):
    escribir(ruta_db, SPRINT_1_CON_TAREAS_1_Y_4)

    with arrancar() as cliente:
        nueva = crear_tarea(cliente, {"title": "C"})

    assert nueva["id"] == 5


def test_ca88_horas_en_texto_se_cargan_como_numero(ruta_db):
    escribir(ruta_db, HORAS_EN_TEXTO)

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json()["effort_hours"] == 2.5


def test_ca89_ultimo_id_atrasado_continua_desde_el_mayor_id(ruta_db):
    escribir(ruta_db, ULTIMO_ID_MENOR_QUE_EL_MAYOR)

    with arrancar() as cliente:
        nueva = crear_tarea(cliente, {"title": "C"})

    assert nueva["id"] == 5
