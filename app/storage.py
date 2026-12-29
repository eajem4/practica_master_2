import json
from pathlib import Path
from threading import Lock

from app.models import Task

RUTA_DB = Path("db/tareas.json")

tareas = {}
siguiente_id = 1
cerrojo = Lock()


def reset():
    global siguiente_id
    tareas.clear()
    siguiente_id = 1


def cargar():
    pass


def guardar(lista):
    contenido = {"tareas": [tarea.model_dump() for tarea in lista]}
    texto = json.dumps(contenido, ensure_ascii=False, indent=2)
    RUTA_DB.write_text(texto, encoding="utf-8")


def crear(datos):
    global siguiente_id
    with cerrojo:
        tarea = Task(id=siguiente_id, **datos.model_dump())
        guardar([*tareas.values(), tarea])
        tareas[tarea.id] = tarea
        siguiente_id += 1
    return tarea
