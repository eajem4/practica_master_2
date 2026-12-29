"""Endpoints de tareas (`/tasks`): crear, consultar y listar."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app import storage
from app.models import Task, TaskCreate

router: APIRouter = APIRouter(prefix="/tasks", tags=["tareas"])


# En los docstrings, \f corta el texto que FastAPI muestra en /docs.
@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def crear_tarea(datos: TaskCreate) -> Task:
    """Crea una tarea y la devuelve con su identificador.
    \f
    Args:
        datos: Datos de la tarea; solo el título es obligatorio.

    Returns:
        La tarea creada.
    """
    return storage.crear(datos)


@router.get("/{id}", response_model=Task, status_code=status.HTTP_200_OK)
def consultar_tarea(
    id: Annotated[int, Path(description="Identificador de la tarea.")],
) -> Task:
    """Devuelve la tarea que tiene el identificador indicado.
    \f
    Args:
        id: Identificador de la tarea.

    Returns:
        La tarea pedida.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id.
    """
    if id not in storage.tareas:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )
    return storage.tareas[id]


@router.get("", response_model=list[Task], status_code=status.HTTP_200_OK)
def listar_tareas() -> list[Task]:
    """Devuelve todas las tareas en orden creciente de identificador.
    \f
    Returns:
        Las tareas; una lista vacía si no hay ninguna.
    """
    return list(storage.tareas.values())
