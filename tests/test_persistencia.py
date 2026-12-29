"""Pruebas de la carga de las tareas al arrancar la aplicacion (HU-05).

No usan las fixtures de cliente: cada prueba prepara el fichero de datos y
arranca la aplicacion cuando le toca. La ruta temporal ya esta fijada por la
fixture automatica `ruta_db`.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from app import storage
from tests.utilidades import (
    TODOS_LOS_DATOS,
    VALORES_POR_DEFECTO,
    arrancar,
    crear_tarea,
    error_al_arrancar,
    error_al_cargar,
    leer_fichero_de_datos,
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

SPRINT_1_CON_UNA_TAREA = """{
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null}
  ]
}"""

TAREAS_DESORDENADAS = """{
  "ultimo_id": 3,
  "tareas": [
    {"id": 3, "title": "C"},
    {"id": 1, "title": "A"},
    {"id": 2, "title": "B"}
  ]
}"""

CAMPO_DESCONOCIDO = """{
  "ultimo_id": 1,
  "tareas": [
    {"id": 1, "title": "A", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null,
     "color": "rojo"}
  ]
}"""

SOLO_LA_TAREA_7 = """{
  "ultimo_id": 7,
  "tareas": [
    {"id": 7, "title": "G", "description": "", "priority": "media",
     "effort_hours": 0.0, "status": "pendiente", "assigned_to": null}
  ]
}"""

RAIZ_DEL_PROYECTO = Path(__file__).resolve().parent.parent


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


def test_ca111_arrancar_sin_fichero_no_lo_crea(ruta_db):
    assert not ruta_db.exists()

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert not ruta_db.exists()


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


def test_ca106_fichero_que_no_es_utf8_impide_arrancar(ruta_db):
    # El byte 0xFF no puede aparecer en un texto en UTF-8.
    ruta_db.write_bytes(b'{"tareas": [{"id": 1, "title": "\xff"}]}')

    mensaje = error_al_arrancar()

    assert mensaje.startswith(f"No se ha podido cargar {ruta_db}: ")


def test_ca107_ruta_que_es_una_carpeta_impide_arrancar(ruta_db):
    ruta_db.mkdir()

    mensaje = error_al_arrancar()

    assert mensaje.startswith(f"No se ha podido cargar {ruta_db}: ")


@pytest.mark.parametrize("ultimo_id", ["-1", "1.5", "true", "null"])
def test_ca108_ultimo_id_no_valido_impide_arrancar(ruta_db, ultimo_id):
    escribir(ruta_db, f'{{"ultimo_id": {ultimo_id}, "tareas": []}}')

    mensaje = error_al_arrancar()

    assert mensaje.startswith(f"No se ha podido cargar {ruta_db}: ")


@pytest.mark.parametrize(
    "contenido",
    [
        pytest.param('{"tareas": {}}', id="tareas no es lista"),
        pytest.param('{"tareas": [1]}', id="tarea no es objeto"),
        pytest.param('{"tareas": [{"title": "A"}]}', id="sin id"),
        pytest.param(
            '{"tareas": [{"id": true, "title": "A"}]}', id="id booleano"
        ),
    ],
)
def test_ca109_estructura_no_valida_impide_arrancar(ruta_db, contenido):
    escribir(ruta_db, contenido)

    mensaje = error_al_arrancar()

    assert mensaje.startswith(f"No se ha podido cargar {ruta_db}: ")


@pytest.mark.parametrize(
    ("tarea", "campo"),
    [
        pytest.param('{"id": 1}', "title", id="sin title"),
        pytest.param(
            '{"id": 1, "title": "   "}', "title", id="title en blanco"
        ),
        pytest.param(
            '{"id": 1, "title": "A", "priority": "urgente"}',
            "priority",
            id="priority",
        ),
        pytest.param(
            '{"id": 1, "title": "A", "status": "cancelada"}',
            "status",
            id="status",
        ),
        pytest.param(
            '{"id": 1, "title": "A", "effort_hours": -1}',
            "effort_hours",
            id="effort_hours",
        ),
        pytest.param(
            r'{"id": 1, "title": "A", "description": "\ud800"}',
            "description",
            id="description",
        ),
    ],
)
def test_ca110_el_error_nombra_el_campo(ruta_db, tarea, campo):
    escribir(ruta_db, f'{{"tareas": [{tarea}]}}')

    mensaje = error_al_arrancar()

    prefijo = f"No se ha podido cargar {ruta_db}: "
    assert mensaje.startswith(prefijo)
    # Solo en el motivo: la ruta temporal lleva el nombre de la prueba.
    assert campo in mensaje.removeprefix(prefijo)


# --- formatos anteriores y datos que se adaptan


def test_ca48_carga_el_formato_del_sprint_1(ruta_db):
    escribir(ruta_db, FORMATO_SPRINT_1)

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        {"id": 1, "title": "A", **VALORES_POR_DEFECTO},
        {"id": 2, **TODOS_LOS_DATOS, "parent_id": None},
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


def test_ca105_las_tareas_desordenadas_se_listan_por_id(ruta_db):
    escribir(ruta_db, TAREAS_DESORDENADAS)

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert [(tarea["id"], tarea["title"]) for tarea in respuesta.json()] == [
        (1, "A"),
        (2, "B"),
        (3, "C"),
    ]


def test_ca112_arrancar_y_listar_no_cambia_el_fichero(ruta_db):
    escribir(ruta_db, SPRINT_1_CON_UNA_TAREA)
    contenido_previo = ruta_db.read_bytes()

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    # Sin esto, la prueba pasaria aunque no se cargara nada.
    assert respuesta.json() == [{"id": 1, "title": "A", **VALORES_POR_DEFECTO}]
    assert ruta_db.read_bytes() == contenido_previo


def test_ca113_sin_tareas_continua_desde_ultimo_id(ruta_db):
    escribir(ruta_db, '{"ultimo_id": 3, "tareas": []}')

    with arrancar() as cliente:
        nueva = crear_tarea(cliente, {"title": "D"})

    assert nueva["id"] == 4


def test_ca114_campo_desconocido_del_fichero_no_se_conserva(ruta_db):
    escribir(ruta_db, CAMPO_DESCONOCIDO)

    with arrancar() as cliente:
        crear_tarea(cliente, {"title": "B"})

    guardadas = leer_fichero_de_datos(ruta_db)["tareas"]
    # La spec no fija el orden dentro del fichero: se compara por id.
    assert sorted(guardadas, key=lambda tarea: tarea["id"]) == [
        {"id": 1, "title": "A", **VALORES_POR_DEFECTO},
        {"id": 2, "title": "B", **VALORES_POR_DEFECTO},
    ]


# --- carga e importacion


def test_ca115_cargar_sustituye_las_tareas_en_memoria(ruta_db):
    with arrancar() as cliente:
        crear_tarea(cliente, {"title": "A"})
        escribir(ruta_db, SOLO_LA_TAREA_7)
        storage.cargar()

        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [{"id": 7, "title": "G", **VALORES_POR_DEFECTO}]


def test_ca116_importar_la_aplicacion_no_lee_ni_escribe_el_fichero(tmp_path):
    ruta = tmp_path / "db" / "tareas.json"
    ruta.parent.mkdir()
    escribir(ruta, JSON_CORTADO)
    contenido_previo = ruta.read_bytes()
    rutas = [str(RAIZ_DEL_PROYECTO), os.environ.get("PYTHONPATH", "")]
    entorno = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(filter(None, rutas)),
    }

    proceso = subprocess.run(
        [sys.executable, "-c", "import app.main"],
        cwd=tmp_path,
        env=entorno,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert proceso.returncode == 0, proceso.stderr
    assert ruta.read_bytes() == contenido_previo
