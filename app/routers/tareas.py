"""Endpoints de tareas (`/tasks`).

Alta, consulta, cambio y eliminación de tareas, y consulta de sus subtareas,
de su ruta, de su progreso y de su árbol. También da el resumen de todas y
permite cambiar varias a la vez: completar una tarea con sus descendientes,
crear varias subtareas y duplicar una tarea con sus descendientes.
"""

import logging
from typing import Annotated, Any, TypeAlias

from fastapi import APIRouter, Body, HTTPException, Path, Query, status
from fastapi.exceptions import RequestValidationError

from app import storage
from app.models import (
    Arbol,
    DatosTarea,
    Estado,
    Prioridad,
    Progreso,
    RespuestaError,
    Resumen,
    Task,
    TaskCreate,
)

router: APIRouter = APIRouter(prefix="/tasks", tags=["tareas"])
registro: logging.Logger = logging.getLogger(__name__)

IdTarea: TypeAlias = Annotated[
    int, Path(description="Identificador de la tarea.")
]
Respuestas: TypeAlias = dict[int | str, dict[str, Any]]

NO_ENCONTRADA: str = "Tarea no encontrada"
NO_GUARDADA: str = "No se ha podido guardar la tarea"
NO_ELIMINADA: str = "No se ha podido eliminar la tarea"
PADRE_INEXISTENTE: str = "La tarea padre no existe"
DEMASIADOS_NIVELES: str = "Se supera el máximo de 10 niveles"
TIENE_SUBTAREAS: str = "La tarea tiene subtareas"
TIENE_SIN_COMPLETAR: str = "La tarea tiene descendientes sin completar"
PADRE_COMPLETADO: str = "La tarea padre está completada"
FORMA_UN_CICLO: str = (
    "Una tarea no puede colgar de sí misma ni de sus descendientes"
)


def documentar_error(
    codigo: int, descripcion: str, *mensajes: str
) -> Respuestas:
    """Describe una respuesta de error para el esquema OpenAPI.

    Args:
        codigo: Código HTTP de la respuesta.
        descripcion: Cuándo se produce el error.
        mensajes: Textos de `detail` que se muestran como ejemplo.

    Returns:
        La respuesta, con el formato del parámetro `responses` de FastAPI.
    """
    contenido: dict[str, Any]
    if len(mensajes) == 1:
        contenido = {"example": {"detail": mensajes[0]}}
    else:
        contenido = {
            "examples": {
                mensaje: {"value": {"detail": mensaje}} for mensaje in mensajes
            }
        }
    return {
        codigo: {
            "model": RespuestaError,
            "description": descripcion,
            "content": {"application/json": contenido},
        }
    }


# Este 400 lo genera FastAPI, con su texto en inglés.
ERROR_CUERPO: Respuestas = documentar_error(
    status.HTTP_400_BAD_REQUEST,
    "El cuerpo no está en UTF-8.",
    "There was an error parsing the body",
)
ERROR_NO_ENCONTRADA: Respuestas = documentar_error(
    status.HTTP_404_NOT_FOUND,
    "Ninguna tarea tiene ese identificador.",
    NO_ENCONTRADA,
)
ERROR_CONFLICTO_CREAR: Respuestas = documentar_error(
    status.HTTP_409_CONFLICT,
    "El padre está en el último nivel permitido, o está completado y se crea "
    "alguna tarea sin completar; no cambia nada.",
    DEMASIADOS_NIVELES,
    PADRE_COMPLETADO,
)
ERROR_CONFLICTO_MODIFICAR: Respuestas = documentar_error(
    status.HTTP_409_CONFLICT,
    "Se forma un ciclo, se supera el máximo de niveles, se completa una "
    "tarea con descendientes sin completar, o se mueve o se reabre una tarea "
    "que queda sin completar dentro de un padre completado; no cambia nada.",
    FORMA_UN_CICLO,
    DEMASIADOS_NIVELES,
    TIENE_SIN_COMPLETAR,
    PADRE_COMPLETADO,
)
ERROR_CONFLICTO_DUPLICAR: Respuestas = documentar_error(
    status.HTTP_409_CONFLICT,
    "El padre de la tarea está completado y la copia quedaría sin completar; "
    "no cambia nada.",
    PADRE_COMPLETADO,
)
ERROR_SUBTAREAS: Respuestas = documentar_error(
    status.HTTP_409_CONFLICT,
    "La tarea tiene subtareas y no se pide la cascada; no cambia nada.",
    TIENE_SUBTAREAS,
)
ERROR_GUARDAR: Respuestas = documentar_error(
    status.HTTP_500_INTERNAL_SERVER_ERROR,
    "Los datos no se pueden guardar; no cambia nada.",
    NO_GUARDADA,
)
ERROR_ELIMINAR: Respuestas = documentar_error(
    status.HTTP_500_INTERNAL_SERVER_ERROR,
    "La eliminación no se puede guardar; no cambia nada.",
    NO_ELIMINADA,
)


def error_no_encontrada() -> HTTPException:
    """Prepara el error 404 de una tarea que no existe.

    Returns:
        El error, para que lo lance el endpoint.
    """
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail=NO_ENCONTRADA,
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


def error_padre_inexistente() -> RequestValidationError:
    """Prepara el error 422 de un `parent_id` que no existe.

    Tiene el mismo formato que los errores de validación de FastAPI.

    Returns:
        El error, para que lo lance el endpoint.
    """
    return RequestValidationError(
        [
            {
                "type": "value_error",
                "loc": ("body", "parent_id"),
                "msg": PADRE_INEXISTENTE,
            }
        ]
    )


def error_conflicto(mensaje: str) -> HTTPException:
    """Prepara el error 409 de una operación que las tareas no permiten.

    Puede deberse a la jerarquía o al estado completado.

    Args:
        mensaje: Texto para la respuesta.

    Returns:
        El error, para que lo lance el endpoint.
    """
    return HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail=mensaje,
    )


# En los docstrings, \f corta el texto que FastAPI muestra en /docs.
@router.post(
    "",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    responses={
        **ERROR_CUERPO,
        **ERROR_CONFLICTO_CREAR,
        **ERROR_GUARDAR,
    },
)
def crear_tarea(datos: TaskCreate) -> Task:
    """Crea una tarea y la devuelve con su identificador.
    \f
    Args:
        datos: Datos de la tarea; solo el título es obligatorio.

    Returns:
        La tarea creada.

    Raises:
        RequestValidationError: 422 si el padre indicado no existe.
        HTTPException: 409 si se supera el máximo de niveles o si el padre
            está completado y la tarea no; 500 si la tarea no se puede
            guardar.
    """
    try:
        return storage.crear(datos)
    except storage.ErrorPadre as error:
        raise error_padre_inexistente() from error
    except storage.ErrorNiveles as error:
        raise error_conflicto(DEMASIADOS_NIVELES) from error
    except storage.ErrorPadreCompletado as error:
        raise error_conflicto(PADRE_COMPLETADO) from error
    except storage.ErrorGuardado as error:
        raise error_al_guardar(NO_GUARDADA) from error


# Va antes que /{id}: si no, "summary" se tomaría como un id y daría 422.
@router.get(
    "/summary",
    response_model=Resumen,
    status_code=status.HTTP_200_OK,
)
def consultar_resumen() -> Resumen:
    """Devuelve cuántas tareas y horas hay por estado y por persona.

    Cuenta todas las tareas, principales y subtareas. El último grupo de
    personas es siempre el de las tareas sin asignar.
    \f
    Returns:
        El resumen de todas las tareas.
    """
    return storage.calcular_resumen()


@router.get(
    "/{id}",
    response_model=Task,
    status_code=status.HTTP_200_OK,
    responses=ERROR_NO_ENCONTRADA,
)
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
def listar_tareas(
    # El alias mantiene `status` en la API sin tapar el `status` de FastAPI.
    estado: Annotated[
        Estado | None,
        Query(
            alias="status", description="Estado que deben tener las tareas."
        ),
    ] = None,
    priority: Annotated[
        Prioridad | None,
        Query(description="Prioridad que deben tener las tareas."),
    ] = None,
    assigned_to: Annotated[
        str | None,
        Query(
            description=(
                "Nombre completo de la persona asignada, sin distinguir "
                "mayúsculas ni acentos; la ñ sí se distingue de la n. Vacío "
                "o en blanco: las tareas sin asignar."
            )
        ),
    ] = None,
    root: Annotated[
        bool,
        Query(description="Si se devuelven solo las tareas principales."),
    ] = False,
    q: Annotated[
        str | None,
        Query(
            description=(
                "Texto que debe contener el título, sin distinguir "
                "mayúsculas ni acentos; la ñ sí se distingue de la n. Vacío: "
                "no se filtra."
            )
        ),
    ] = None,
) -> list[Task]:
    """Devuelve las tareas que cumplen todos los filtros, en orden de id.

    Sin filtros, devuelve todas las tareas.
    \f
    Args:
        estado: Estado que deben tener; `None` para no filtrar.
        priority: Prioridad que deben tener; `None` para no filtrar.
        assigned_to: Persona asignada; en blanco, las tareas sin asignar;
            `None` para no filtrar.
        root: Si se devuelven solo las tareas principales.
        q: Texto que debe contener el título; vacío o `None` para no filtrar.

    Returns:
        Las tareas; una lista vacía si no hay ninguna.
    """
    return storage.listar(estado, priority, assigned_to, root, q)


@router.get(
    "/{id}/subtasks",
    response_model=list[Task],
    status_code=status.HTTP_200_OK,
    responses=ERROR_NO_ENCONTRADA,
)
def listar_subtareas(id: IdTarea) -> list[Task]:
    """Devuelve las subtareas directas de una tarea, en orden de id.
    \f
    Args:
        id: Identificador de la tarea.

    Returns:
        Las subtareas; una lista vacía si no tiene ninguna.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id.
    """
    subtareas = storage.listar_subtareas(id)
    if subtareas is None:
        raise error_no_encontrada()
    return subtareas


@router.get(
    "/{id}/ancestors",
    response_model=list[Task],
    status_code=status.HTTP_200_OK,
    responses=ERROR_NO_ENCONTRADA,
)
def listar_ruta(id: IdTarea) -> list[Task]:
    """Devuelve la ruta de una tarea: de la principal a su padre, en orden.
    \f
    Args:
        id: Identificador de la tarea.

    Returns:
        La ruta, sin la propia tarea; una lista vacía si es principal.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id.
    """
    ruta = storage.listar_ruta(id)
    if ruta is None:
        raise error_no_encontrada()
    return ruta


@router.get(
    "/{id}/progress",
    response_model=Progreso,
    status_code=status.HTTP_200_OK,
    responses=ERROR_NO_ENCONTRADA,
)
def consultar_progreso(id: IdTarea) -> Progreso:
    """Devuelve el progreso de una tarea: recuento, porcentaje y horas.

    El recuento y el porcentaje son de sus descendientes; las horas incluyen
    también las de la propia tarea. Sin subtareas, el porcentaje es 100 si la
    tarea está completada y 0 si no.
    \f
    Args:
        id: Identificador de la tarea.

    Returns:
        El progreso de la tarea.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id.
    """
    progreso = storage.calcular_progreso(id)
    if progreso is None:
        raise error_no_encontrada()
    return progreso


@router.get(
    "/{id}/tree",
    response_model=Arbol,
    status_code=status.HTTP_200_OK,
    responses=ERROR_NO_ENCONTRADA,
)
def consultar_arbol(id: IdTarea) -> Arbol:
    """Devuelve una tarea con todas sus descendientes anidadas.

    Cada tarea lleva en `subtasks` sus subtareas directas, en orden de id.
    \f
    Args:
        id: Identificador de la tarea.

    Returns:
        El árbol que empieza en la tarea pedida.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id.
    """
    arbol = storage.construir_arbol(id)
    if arbol is None:
        raise error_no_encontrada()
    return arbol


@router.post(
    "/{id}/complete",
    response_model=Arbol,
    status_code=status.HTTP_200_OK,
    responses={**ERROR_NO_ENCONTRADA, **ERROR_GUARDAR},
)
def completar_tarea(id: IdTarea) -> Arbol:
    """Completa una tarea y todas sus descendientes, de cualquier nivel.

    Solo cambia el estado: los demás datos y las demás tareas quedan igual.
    Devuelve la tarea con todas sus descendientes anidadas.
    \f
    Args:
        id: Identificador de la tarea.

    Returns:
        El árbol de la tarea, ya completado.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id; 500 si el cambio no
            se puede guardar.
    """
    try:
        arbol = storage.completar(id)
    except storage.ErrorGuardado as error:
        raise error_al_guardar(NO_GUARDADA) from error
    if arbol is None:
        raise error_no_encontrada()
    return arbol


@router.post(
    "/{id}/subtasks",
    response_model=list[Task],
    status_code=status.HTTP_201_CREATED,
    responses={
        **ERROR_CUERPO,
        **ERROR_NO_ENCONTRADA,
        **ERROR_CONFLICTO_CREAR,
        **ERROR_GUARDAR,
    },
)
def crear_subtareas(
    id: IdTarea,
    lista: Annotated[
        list[DatosTarea],
        Body(
            min_length=1,
            description=(
                "Tareas que se crean, una como mínimo; en cada una, solo el "
                "título es obligatorio."
            ),
        ),
    ],
) -> list[Task]:
    """Crea varias subtareas de una tarea a la vez: todas o ninguna.

    El padre de todas es la tarea de la ruta; si se envía `parent_id`, se
    ignora. Las devuelve en el orden de la lista, con sus identificadores.
    \f
    Args:
        id: Identificador del padre.
        lista: Datos de cada subtarea; solo el título es obligatorio.

    Returns:
        Las tareas creadas, en el orden de la lista.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id; 409 si se supera el
            máximo de niveles o si el padre está completado y alguna tarea de
            la lista no; 500 si las tareas no se pueden guardar.
    """
    try:
        subtareas = storage.crear_subtareas(id, lista)
    except storage.ErrorNiveles as error:
        raise error_conflicto(DEMASIADOS_NIVELES) from error
    except storage.ErrorPadreCompletado as error:
        raise error_conflicto(PADRE_COMPLETADO) from error
    except storage.ErrorGuardado as error:
        raise error_al_guardar(NO_GUARDADA) from error
    if subtareas is None:
        raise error_no_encontrada()
    return subtareas


@router.post(
    "/{id}/duplicate",
    response_model=Arbol,
    status_code=status.HTTP_201_CREATED,
    responses={
        **ERROR_NO_ENCONTRADA,
        **ERROR_CONFLICTO_DUPLICAR,
        **ERROR_GUARDAR,
    },
)
def duplicar_tarea(id: IdTarea) -> Arbol:
    """Duplica una tarea con todas sus descendientes.

    Las copias tienen identificadores nuevos y quedan pendientes; los demás
    datos se copian igual. La copia cuelga del mismo padre que la original.
    Devuelve la copia con todas sus descendientes anidadas.
    \f
    Args:
        id: Identificador de la tarea original.

    Returns:
        El árbol de la copia.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id; 409 si el padre de
            la tarea está completado; 500 si la copia no se puede guardar.
    """
    try:
        copia = storage.duplicar(id)
    except storage.ErrorPadreCompletado as error:
        raise error_conflicto(PADRE_COMPLETADO) from error
    except storage.ErrorGuardado as error:
        raise error_al_guardar(NO_GUARDADA) from error
    if copia is None:
        raise error_no_encontrada()
    return copia


@router.put(
    "/{id}",
    response_model=Task,
    status_code=status.HTTP_200_OK,
    responses={
        **ERROR_CUERPO,
        **ERROR_NO_ENCONTRADA,
        **ERROR_CONFLICTO_MODIFICAR,
        **ERROR_GUARDAR,
    },
)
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
        RequestValidationError: 422 si el padre indicado no existe.
        HTTPException: 404 si ninguna tarea tiene ese id; 409 si se forma un
            ciclo, se supera el máximo de niveles, se completa con
            descendientes sin completar o queda sin completar, al moverla o
            reabrirla, dentro de un padre completado; 500 si la modificación
            no se puede guardar.
    """
    try:
        tarea = storage.modificar(id, datos)
    except storage.ErrorPadre as error:
        raise error_padre_inexistente() from error
    except storage.ErrorCiclo as error:
        raise error_conflicto(FORMA_UN_CICLO) from error
    except storage.ErrorNiveles as error:
        raise error_conflicto(DEMASIADOS_NIVELES) from error
    except storage.ErrorSinCompletar as error:
        raise error_conflicto(TIENE_SIN_COMPLETAR) from error
    except storage.ErrorPadreCompletado as error:
        raise error_conflicto(PADRE_COMPLETADO) from error
    except storage.ErrorGuardado as error:
        raise error_al_guardar(NO_GUARDADA) from error
    if tarea is None:
        raise error_no_encontrada()
    return tarea


@router.delete(
    "/{id}",
    response_model=None,
    status_code=status.HTTP_204_NO_CONTENT,
    responses={**ERROR_NO_ENCONTRADA, **ERROR_SUBTAREAS, **ERROR_ELIMINAR},
)
def eliminar_tarea(
    id: IdTarea,
    cascade: Annotated[
        bool,
        Query(description="Si se eliminan también todas sus descendientes."),
    ] = False,
) -> None:
    """Elimina de forma definitiva la tarea indicada.

    Si tiene subtareas, solo se elimina con `cascade=true`, que elimina
    también todas sus descendientes.
    \f
    Args:
        id: Identificador de la tarea.
        cascade: Si se eliminan también todas sus descendientes.

    Raises:
        HTTPException: 404 si ninguna tarea tiene ese id; 409 si la tarea
            tiene subtareas y no se pide la cascada; 500 si la eliminación no
            se puede guardar.
    """
    try:
        eliminada = storage.eliminar(id, cascade)
    except storage.ErrorSubtareas as error:
        raise error_conflicto(TIENE_SUBTAREAS) from error
    except storage.ErrorGuardado as error:
        raise error_al_guardar(NO_ELIMINADA) from error
    if not eliminada:
        raise error_no_encontrada()
