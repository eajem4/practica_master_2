"""Datos y funciones de ayuda para las pruebas."""

import json
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient

from app import storage
from app.main import app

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

# Peticiones cuyo cuerpo entero no es valido: argumentos para el cliente.
PETICION_SIN_CUERPO = {}
PETICION_EN_TEXTO_PLANO = {
    "content": '{"title": "A"}',
    "headers": {"Content-Type": "text/plain"},
}


def peticion_json(contenido):
    """Argumentos para enviar ese contenido literal (str o bytes) como JSON."""
    return {
        "content": contenido,
        "headers": {"Content-Type": "application/json"},
    }


# El byte 0xFF no puede aparecer en un texto en UTF-8.
PETICION_NO_UTF8 = peticion_json(b'{"title": "\xff"}')


def crear_tarea(cliente, datos):
    """Crea una tarea, comprueba el 201 y devuelve el cuerpo de la respuesta."""
    respuesta = cliente.post("/tasks", json=datos)
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def modificar_tarea(cliente, id_tarea, datos):
    """Modifica una tarea, comprueba el 200 y devuelve el cuerpo."""
    respuesta = cliente.put(f"/tasks/{id_tarea}", json=datos)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def eliminar_tarea(cliente, id_tarea):
    """Elimina una tarea y comprueba el 204."""
    respuesta = cliente.delete(f"/tasks/{id_tarea}")
    assert respuesta.status_code == 204, respuesta.text


def enviar_texto(cliente, texto):
    """Envia un alta cuyo cuerpo es el texto JSON literal indicado."""
    return cliente.post(
        "/tasks",
        content=texto,
        headers={"Content-Type": "application/json"},
    )


def leer_fichero_de_datos(ruta):
    """Devuelve el objeto JSON completo del fichero de datos."""
    assert ruta.exists(), f"No se ha creado el fichero de datos {ruta}"
    return json.loads(ruta.read_text(encoding="utf-8"))


# --- errores 422


def leer_errores_422(respuesta):
    """Comprueba que es un 422 en JSON y devuelve su lista `detail`."""
    assert respuesta.status_code == 422, respuesta.text
    assert respuesta.headers["content-type"] == "application/json"
    errores = respuesta.json()["detail"]
    assert errores, "El 422 no contiene ningun error"
    return errores


def comprobar_campos_incorrectos(respuesta, *campos):
    """Comprueba que el 422 senala esos campos del cuerpo y ningun otro."""
    errores = leer_errores_422(respuesta)
    senalados = {tuple(error["loc"]) for error in errores}
    assert senalados == {("body", campo) for campo in campos}


def comprobar_formato_de_errores(respuesta):
    """Comprueba que es un 422 con el formato de P-10 y da sus errores."""
    errores = leer_errores_422(respuesta)
    for error in errores:
        assert set(error) == {"type", "loc", "msg"}
    return errores


# --- arranque


def arrancar():
    """Devuelve la aplicacion lista para arrancarla con `with`.

    Los fallos del servidor llegan como 500, sin relanzarse. Los del arranque
    si se lanzan, al entrar en el `with`.
    """
    return TestClient(app, raise_server_exceptions=False)


def reiniciar():
    """Como `arrancar`, tras vaciar la memoria (seccion 8 de la spec).

    Se llama con el cliente anterior ya cerrado.
    """
    storage.reset()
    return arrancar()


def error_al_arrancar():
    """Arranca y cierra la aplicacion; exige que falle y da el mensaje."""
    mensaje = None
    try:
        with arrancar():
            pass
    except Exception as error:
        mensaje = str(error)
    assert mensaje is not None, "La aplicacion ha arrancado y debia fallar"
    return mensaje


def error_al_cargar():
    """Llama a `storage.cargar()`; exige que falle y da el mensaje."""
    mensaje = None
    try:
        storage.cargar()
    except Exception as error:
        mensaje = str(error)
    assert mensaje is not None, "storage.cargar() debia lanzar un error"
    return mensaje


# --- fallo de guardado


@contextmanager
def limite_de_escritura(tamano):
    """Limita a `tamano` bytes los ficheros que puede escribir el proceso.

    Cambia solo el limite blando y lo restaura siempre. En Windows no existe
    `resource`: la prueba se omite.
    """
    resource = pytest.importorskip("resource")
    blando, duro = resource.getrlimit(resource.RLIMIT_FSIZE)
    resource.setrlimit(resource.RLIMIT_FSIZE, (tamano, duro))
    try:
        yield
    finally:
        resource.setrlimit(resource.RLIMIT_FSIZE, (blando, duro))


def enviar_con_guardado_fallido(cliente, ruta, datos):
    """Envia un alta cuyo guardado falla a mitad y devuelve la respuesta.

    El limite es el tamano actual del fichero de datos: guardar una tarea mas
    lo supera (seccion 8 de la spec).
    """
    with limite_de_escritura(ruta.stat().st_size):
        return cliente.post("/tasks", json=datos)


def modificar_con_guardado_fallido(cliente, id_tarea, datos):
    """Envia una modificacion cuyo guardado falla y devuelve la respuesta.

    El fichero nuevo puede ocupar menos que el actual: el limite es 1 byte.
    """
    with limite_de_escritura(1):
        return cliente.put(f"/tasks/{id_tarea}", json=datos)


def eliminar_con_guardado_fallido(cliente, id_tarea):
    """Pide una eliminacion cuyo guardado falla y devuelve la respuesta."""
    with limite_de_escritura(1):
        return cliente.delete(f"/tasks/{id_tarea}")
