"""Datos y funciones de ayuda para las pruebas."""

import json
from contextlib import contextmanager
from urllib.parse import quote, urlencode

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
    "parent_id": None,
}

# Textos de los errores 409 (P-14, P-15, P-16, P-24 y P-25).
TIENE_SUBTAREAS = "La tarea tiene subtareas"
DEMASIADOS_NIVELES = "Se supera el máximo de 10 niveles"
FORMA_UN_CICLO = (
    "Una tarea no puede colgar de sí misma ni de sus descendientes"
)
TIENE_SIN_COMPLETAR = "La tarea tiene descendientes sin completar"
PADRE_COMPLETADO = "La tarea padre está completada"

# Texto del error 500 al guardar (P-06, P-09 y P-28).
NO_GUARDADA = "No se ha podido guardar la tarea"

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


# --- jerarquia


def tarea_esperada(id_tarea, titulo, padre=None):
    """Tarea con ese titulo y ese padre, y los demas valores por defecto."""
    return {
        "id": id_tarea,
        "title": titulo,
        **VALORES_POR_DEFECTO,
        "parent_id": padre,
    }


def pedir_subtarea(cliente, padre):
    """"Creo una subtarea de P" (seccion 7): devuelve la respuesta."""
    return cliente.post("/tasks", json={"title": "S", "parent_id": padre})


def crear_subtarea(cliente, padre):
    """Crea una subtarea, comprueba el 201 y devuelve el cuerpo."""
    return crear_tarea(cliente, {"title": "S", "parent_id": padre})


def pedir_mover(cliente, id_tarea, padre):
    """"Muevo la tarea N a P" (seccion 7): devuelve la respuesta."""
    return cliente.put(
        f"/tasks/{id_tarea}", json={"title": "T", "parent_id": padre}
    )


def mover_tarea(cliente, id_tarea, padre):
    """Mueve una tarea, comprueba el 200 y devuelve el cuerpo."""
    return modificar_tarea(
        cliente, id_tarea, {"title": "T", "parent_id": padre}
    )


def crear_cadena(cliente, niveles):
    """"Cadena de N niveles" (seccion 7), con las tareas 1 a N."""
    creadas = [crear_tarea(cliente, {"title": "A"})]
    for padre in range(1, niveles):
        creadas.append(crear_subtarea(cliente, padre))
    return creadas


def crear_arbol(cliente):
    """"Arbol de ejemplo" (seccion 7): devuelve las tareas 1 a 5."""
    return [
        crear_tarea(cliente, {"title": "A"}),
        crear_subtarea(cliente, 1),
        crear_subtarea(cliente, 1),
        crear_subtarea(cliente, 2),
        crear_tarea(cliente, {"title": "E"}),
    ]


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


def escribir_fichero_de_datos(ruta, tareas):
    """Escribe el fichero de datos con esas tareas y su ultimo id."""
    ultimo_id = max(tarea["id"] for tarea in tareas)
    ruta.write_text(
        json.dumps({"ultimo_id": ultimo_id, "tareas": tareas}),
        encoding="utf-8",
    )


def hacer_foto(cliente, ruta):
    """Contenido del fichero y del listado, para "Nada cambia" (seccion 7).

    Se hace una foto antes y otra despues de la peticion, y se comparan.
    """
    respuesta = cliente.get("/tasks")
    assert respuesta.status_code == 200, respuesta.text
    return ruta.read_bytes(), respuesta.json()


# --- filtros, progreso y resumen


# "Lista de ejemplo" de la seccion 7 de la spec: titulo, estado, prioridad,
# persona y padre de las tareas 1 a 8.
LISTA_DE_EJEMPLO = [
    ("Preparar informe", "pendiente", "alta", "Ana", None),
    ("Informe anual", "pendiente", "alta", "Ana", 1),
    ("Revisión", "en progreso", "baja", "Ana María", None),
    ("Comprar material", "en revisión", "bloqueante", None, 3),
    ("Preparar informe final", "completada", "alta", "ANA", None),
    ("Enviar informe", "pendiente", "alta", "Luis", None),
    ("Informe de gastos", "pendiente", "media", "Ana", None),
    ("Archivar", "pendiente", "alta", "Ana", None),
]

# "Trabajo de ejemplo" de la seccion 7: estado, horas y padre de las tareas
# 1 a 6.
TRABAJO_DE_EJEMPLO = [
    ("pendiente", 2, None),
    ("completada", 3, 1),
    ("en progreso", 1.5, 1),
    ("en revisión", 0.5, 2),
    ("pendiente", 1, 4),
    ("completada", 8, None),
]


def crear_lista_de_ejemplo(cliente):
    """"Lista de ejemplo" (seccion 7): devuelve las tareas 1 a 8."""
    campos = ("title", "status", "priority", "assigned_to", "parent_id")
    return [
        crear_tarea(cliente, dict(zip(campos, valores, strict=True)))
        for valores in LISTA_DE_EJEMPLO
    ]


def trabajo_de_ejemplo():
    """"Trabajo de ejemplo" (seccion 7): devuelve las tareas 1 a 6.

    Se cargan desde el fichero: la API no permite crearlas (RN-24).
    """
    return [
        {
            **tarea_esperada(id_tarea, "T", padre),
            "status": estado,
            "effort_hours": horas,
        }
        for id_tarea, (estado, horas, padre) in enumerate(
            TRABAJO_DE_EJEMPLO, start=1
        )
    ]


def crear_tareas_de(cliente, *personas):
    """Crea una "tarea de N" (seccion 7) por persona, en ese orden."""
    return [
        crear_tarea(cliente, {"title": "T", "assigned_to": persona})
        for persona in personas
    ]


def filtrar(cliente, *filtros):
    """"Filtro con X" (seccion 7): cada filtro es un par (nombre, valor).

    Los valores van sin codificar: aqui se codifican para la URL, en UTF-8 y
    sin cambiar sus caracteres. Un filtro repetido se envia varias veces.
    """
    return cliente.get(f"/tasks?{urlencode(filtros, quote_via=quote)}")


def comprobar_veo(respuesta, creadas, *ids):
    """"Veo las tareas N y M" (seccion 7): justo esas, en ese orden.

    `creadas` son las respuestas recibidas al crear las tareas 1, 2, 3...
    """
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json() == [creadas[id_tarea - 1] for id_tarea in ids]


# --- estado completado y operaciones con varias tareas


# "Datos anteriores" de la seccion 7: estado y padre de las tareas 1 a 5.
DATOS_ANTERIORES = [
    ("completada", None),
    ("pendiente", 1),
    ("completada", 2),
    ("completada", None),
    ("pendiente", None),
]


def datos_anteriores():
    """"Datos anteriores" (seccion 7): devuelve las tareas 1 a 5."""
    return [
        {**tarea_esperada(id_tarea, "T", padre), "status": estado}
        for id_tarea, (estado, padre) in enumerate(DATOS_ANTERIORES, start=1)
    ]


def crear_con_estado(cliente, estado, padre=None):
    """Crea una tarea con ese estado y ese padre, y devuelve el cuerpo."""
    return crear_tarea(
        cliente, {"title": "T", "status": estado, "parent_id": padre}
    )


def crear_cadena_completada(cliente, niveles):
    """"Cadena completada de N niveles" (seccion 7), con las tareas 1 a N."""
    creadas = [crear_con_estado(cliente, "completada")]
    for padre in range(1, niveles):
        creadas.append(crear_con_estado(cliente, "completada", padre))
    return creadas


def crear_rama_de_ejemplo(cliente):
    """"Rama de ejemplo" (seccion 7): devuelve las tareas 1 a 4."""
    return [
        crear_tarea(cliente, {"title": titulo, "parent_id": padre})
        for titulo, padre in (("A", None), ("B", 1), ("C", 2), ("D", 1))
    ]


def pedir_completar(cliente, id_tarea):
    """"Completo todo en N" (seccion 7): devuelve la respuesta."""
    return cliente.post(f"/tasks/{id_tarea}/complete")


def enviar_lista(cliente, padre, lista):
    """"Envio a N la lista L" (seccion 7): devuelve la respuesta."""
    return cliente.post(f"/tasks/{padre}/subtasks", json=lista)


def pedir_duplicar(cliente, id_tarea):
    """"Duplico la tarea N" (seccion 7): devuelve la respuesta."""
    return cliente.post(f"/tasks/{id_tarea}/duplicate")


def leer_cuerpo(respuesta, codigo):
    """Comprueba el codigo de la respuesta y devuelve su cuerpo."""
    assert respuesta.status_code == codigo, respuesta.text
    return respuesta.json()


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


def leer_lugares(respuesta):
    """Comprueba el 422 con el formato de P-10 y da los `loc` distintos."""
    errores = comprobar_formato_de_errores(respuesta)
    return {tuple(error["loc"]) for error in errores}


def comprobar_filtros_incorrectos(respuesta, *filtros):
    """Comprueba el 422 con el formato de P-10 y que senala esos filtros."""
    errores = comprobar_formato_de_errores(respuesta)
    senalados = {tuple(error["loc"]) for error in errores}
    assert senalados == {("query", filtro) for filtro in filtros}


def comprobar_padre_inexistente(respuesta):
    """Comprueba el "error de padre inexistente": el cuerpo exacto de P-13."""
    assert respuesta.status_code == 422, respuesta.text
    assert respuesta.json() == {
        "detail": [
            {
                "type": "value_error",
                "loc": ["body", "parent_id"],
                "msg": "La tarea padre no existe",
            }
        ]
    }


def comprobar_error(respuesta, codigo, mensaje):
    """Comprueba el codigo y que el cuerpo es solo ese `detail`."""
    assert respuesta.status_code == codigo, respuesta.text
    assert respuesta.json() == {"detail": mensaje}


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


def guardado_que_admite(ruta, bytes_de_mas):
    """"El guardado admite N bytes mas" (seccion 7), para usar con `with`.

    El fichero tiene que haberlo escrito antes la propia aplicacion.
    """
    return limite_de_escritura(ruta.stat().st_size + bytes_de_mas)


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
