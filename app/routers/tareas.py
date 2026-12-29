"""Endpoints de tareas (`/tasks`): alta, consulta, cambio y eliminación."""

import logging
from typing import Annotated, TypeAlias

from fastapi import APIRouter, HTTPException, Path, status

from app import storage
from app.models import Task, TaskCreate

router: APIRouter = APIRouter(prefix="/tasks", tags=["tareas"])
registro: logging.Logger = logging.getLogger(__name__)

IdTarea: TypeAlias = Annotated[
    int, Path(description="Identificador de la tarea.")
]


def error_no_encontrada() -> HTTPException:
    """Prepara el error 404 de una tarea que no existe.

    Returns:
        El error, para que lo lance el endpoint.
    """
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Tarea no encontrada",
    )


def error_al_guardar(mensaje: str) -> HTTPException:
    """Registra en el log el fallo en curso y prepara el error 500.

    Debe llamarse dentro de un `except`, para que el log incluya la causa.

    Args:
        mensaje: Texto para el log y para la respuesta.

    Returns:
        El error, para que lo lance el endpoint.
    """
    registro.exception(mensaje)
    return HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=mensaje,
    )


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
        raise error_al_guardar("No se ha podido guardar la tarea") from error


@router.get("/{id}", response_model=Task, status_code=status.HTTP_200_OK)
def consultar_tarea(id: IdTarea) -> Task:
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
        raise error_no_encontrada()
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
def modificar_tarea(id: IdTarea, datos: TaskCreate) -> Task:
    """Sustituye todos los datos de una tarea, salvo su identificador.

    Los datos opcionales que no se envían vuelven a su valor por defecto.
    \f
    Args:
        id: Identificador de la tarea.
        datos: Datos nuevos de la tarea; solo el título es obligatorio.

    Returns:
        La tarea modificada.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id; 500 si la
            modificación no se puede guardar.
    """
    try:
        tarea = storage.modificar(id, datos)
    except storage.ErrorGuardado as error:
        raise error_al_guardar("No se ha podido guardar la tarea") from error
    if tarea is None:
        raise error_no_encontrada()
    return tarea


@router.delete(
    "/{id}", response_model=None, status_code=status.HTTP_204_NO_CONTENT
)
def eliminar_tarea(id: IdTarea) -> None:
    """Elimina de forma definitiva la tarea indicada.
    \f
    Args:
        id: Identificador de la tarea.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id; 500 si la
            eliminación no se puede guardar.
    """
    try:
        eliminada = storage.eliminar(id)
    except storage.ErrorGuardado as error:
        raise error_al_guardar("No se ha podido eliminar la tarea") from error
    if not eliminada:
        raise error_no_encontrada()
