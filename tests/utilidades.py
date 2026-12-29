"""Datos y funciones de ayuda para las pruebas."""

import json

import pytest

# "Todos los datos" de la seccion 7 de la spec.
TODOS_LOS_DATOS = {
    "title": "Revisar contrato",
    "description": "Leer las cláusulas",
    "priority": "alta",
    "effort_hours": 2.5,
    "status": "en progreso",
    "assigned_to": "Ana",
}

# Valores por defecto de la seccion 4 de la spec.
VALORES_POR_DEFECTO = {
    "description": "",
    "priority": "media",
    "effort_hours": 0,
    "status": "pendiente",
    "assigned_to": None,
}


def crear_tarea(cliente, datos):
    """Crea una tarea, comprueba el 201 y devuelve el cuerpo de la respuesta."""
    respuesta = cliente.post("/tasks", json=datos)
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def leer_tareas_guardadas(ruta):
    """Devuelve el array `tareas` del fichero de datos."""
    assert ruta.exists(), f"No se ha creado el fichero de datos {ruta}"
    contenido = json.loads(ruta.read_text(encoding="utf-8"))
    assert list(contenido) == ["tareas"]
    return contenido["tareas"]


def enviar_con_guardado_fallido(cliente, ruta, datos):
    """Envia un alta cuyo guardado falla a mitad y devuelve la respuesta.

    Limita el tamano de los ficheros que escribe el proceso al que tiene ahora
    el fichero de datos (seccion 8 de la spec). El limite solo dura lo que dura
    la peticion. En Windows no existe `resource`: la prueba se omite.
    """
    resource = pytest.importorskip("resource")
    tamano = ruta.stat().st_size
    blando, duro = resource.getrlimit(resource.RLIMIT_FSIZE)
    resource.setrlimit(resource.RLIMIT_FSIZE, (tamano, duro))
    try:
        return cliente.post("/tasks", json=datos)
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, (blando, duro))
