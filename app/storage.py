"""Almacén de tareas: estado en memoria y guardado en un fichero JSON.

La carga del fichero al arrancar aún no está implementada: la aplicación
empieza sin tareas y la primera que se crea sustituye su contenido.
"""

import json
from pathlib import Path
from threading import Lock

from app.models import Task, TaskCreate

RUTA_DB: Path = Path("db/tareas.json")

tareas: dict[int, Task] = {}
siguiente_id: int = 1
cerrojo: Lock = Lock()


def reset() -> None:
    """Vacía las tareas en memoria y reinicia el siguiente id a 1.

    No lee ni modifica el fichero de datos.
    """
    global siguiente_id
    tareas.clear()
    siguiente_id = 1


def cargar() -> None:
    """Reserva la carga desde `RUTA_DB`; por ahora no hace nada."""


def guardar(lista: list[Task]) -> None:
    """Escribe las tareas en `RUTA_DB` y sustituye su contenido.

    Args:
        lista: Todas las tareas que debe contener el fichero.

    Raises:
        OSError: Si no se puede escribir el fichero.
    """
    contenido = {"tareas": [tarea.model_dump() for tarea in lista]}
    texto = json.dumps(contenido, ensure_ascii=False, indent=2)
    RUTA_DB.write_text(texto, encoding="utf-8")


def crear(datos: TaskCreate) -> Task:
    """Crea una tarea con el siguiente id y la guarda.

    Args:
        datos: Datos de la tarea, sin id.

    Returns:
        La tarea creada, con su id.

    Raises:
        OSError: Si no se puede escribir el fichero de datos.
    """
    global siguiente_id
    with cerrojo:
        tarea = Task(id=siguiente_id, **datos.model_dump())
        # Primero el fichero: si falla la escritura, la memoria no cambia.
        guardar([*tareas.values(), tarea])
        tareas[tarea.id] = tarea
        siguiente_id += 1
    return tarea
