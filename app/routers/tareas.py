"""Endpoints de tareas (`/tasks`): alta, consulta, cambio y eliminación."""

import logging
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app import storage
from app.models import Task, TaskCreate

router: APIRouter = APIRouter(prefix="/tasks", tags=["tareas"])
registro: logging.Logger = logging.getLogger(__name__)


# En los docstrings, \f corta el texto que FastAPI muestra en /docs.
@router.post("", response_model=Task, status_code=status.HTTP_201_CREATED)
def crear_tarea(datos: TaskCreate) -> Task:
    """Crea una tarea y la devuelve con su identificador.
    \f
    Args:
        datos: Datos de la tarea; solo el título es obligatorio.

    Returns:
        La tarea creada.

    Raises:
        HTTPException: 500 si la tarea no se puede guardar.
    """
    try:
        return storage.crear(datos)
    except storage.ErrorGuardado as error:
        registro.exception("No se ha podido guardar la tarea")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se ha podido guardar la tarea",
        ) from error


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
    # Una sola lectura: otra petición puede eliminar la tarea entre medias.
    tarea = storage.tareas.get(id)
    if tarea is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )
    return tarea


@router.get("", response_model=list[Task], status_code=status.HTTP_200_OK)
def listar_tareas() -> list[Task]:
    """Devuelve todas las tareas en orden creciente de identificador.
    \f
    Returns:
        Las tareas; una lista vacía si no hay ninguna.
    """
    return list(storage.tareas.values())


@router.put("/{id}", response_model=Task, status_code=status.HTTP_200_OK)
def modificar_tarea(id: int, datos: TaskCreate):
    try:
        tarea = storage.modificar(id, datos)
    except storage.ErrorGuardado as error:
        registro.exception("No se ha podido guardar la tarea")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se ha podido guardar la tarea",
        ) from error
    if tarea is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )
    return tarea


@router.delete(
    "/{id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT
)
def eliminar_tarea(id: int):
    try:
        eliminada = storage.eliminar(id)
    except storage.ErrorGuardado as error:
        registro.exception("No se ha podido eliminar la tarea")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="No se ha podido eliminar la tarea",
        ) from error
    if not eliminada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tarea no encontrada",
        )
