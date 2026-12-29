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


class ErrorGuardado(Exception):
    """No se han podido guardar las tareas en el fichero de datos."""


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

    Escribe antes en un fichero auxiliar de la misma carpeta: si algo falla,
    `RUTA_DB` queda como estaba y el auxiliar se borra.

    Args:
        lista: Todas las tareas que debe contener el fichero.

    Raises:
        ErrorGuardado: Si el guardado falla, sea cual sea la causa.
    """
    auxiliar = RUTA_DB.with_name(f"{RUTA_DB.name}.tmp")
    try:
        contenido = {"tareas": [tarea.model_dump() for tarea in lista]}
        texto = json.dumps(contenido, ensure_ascii=False, indent=2)
        try:
            auxiliar.write_text(texto, encoding="utf-8")
            auxiliar.replace(RUTA_DB)
        finally:
            # Tras un guardado correcto ya no existe: se ha renombrado.
            auxiliar.unlink(missing_ok=True)
    except Exception as error:
        raise ErrorGuardado from error


def crear(datos: TaskCreate) -> Task:
    """Crea una tarea con el siguiente id y la guarda.

    Args:
        datos: Datos de la tarea, sin id.

    Returns:
        La tarea creada, con su id.

    Raises:
        ErrorGuardado: Si no se puede guardar; la tarea no se crea.
    """
    global siguiente_id
    with cerrojo:
        tarea = Task(id=siguiente_id, **datos.model_dump())
        # Primero el fichero: si falla el guardado, la memoria no cambia.
        guardar([*tareas.values(), tarea])
        tareas[tarea.id] = tarea
        siguiente_id += 1
    return tarea
