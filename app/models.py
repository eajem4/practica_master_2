"""Modelos Pydantic de la API de tareas."""

import re
from typing import Annotated, Literal, TypeAlias

from pydantic import (
    AfterValidator,
    BaseModel,
    BeforeValidator,
    ConfigDict,
    Field,
)


def validar_unicode(texto: str) -> str:
    """Comprueba que un texto se puede escribir en UTF-8.

    Args:
        texto: Texto recibido.

    Returns:
        El mismo texto, sin cambios.

    Raises:
        ValueError: Si el texto no es Unicode válido.
    """
    try:
        texto.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("El texto no es Unicode válido") from None
    return texto


def validar_titulo(titulo: str) -> str:
    """Comprueba que un título no está vacío ni en blanco.

    Args:
        titulo: Título recibido.

    Returns:
        El mismo título, sin recortar sus espacios.

    Raises:
        ValueError: Si el título está vacío o solo tiene espacios.
    """
    if not titulo.strip():
        raise ValueError("El título no puede estar en blanco")
    return titulo


def recortar_persona(persona: str) -> str | None:
    """Quita los espacios de alrededor del nombre de una persona.

    Los tabuladores y los saltos de línea también cuentan como espacios.

    Args:
        persona: Nombre recibido.

    Returns:
        El nombre recortado, o `None` si queda vacío: sin asignar.
    """
    return persona.strip() or None


def convertir_horas(horas: object) -> object:
    """Convierte en número las horas recibidas como texto decimal.

    Rechaza los booleanos, que Pydantic convertiría en 0 o 1. Los demás
    valores se devuelven sin cambios para que los valide Pydantic.

    Args:
        horas: Valor recibido, de cualquier tipo.

    Returns:
        El número que representa el texto, o el mismo valor si no es texto.

    Raises:
        ValueError: Si es un booleano o un texto que no es un número decimal.
    """
    if isinstance(horas, bool):
        raise ValueError("Las horas deben ser un número")
    if isinstance(horas, str):
        if not re.fullmatch(r"[0-9]+(\.[0-9]+)?", horas):
            raise ValueError("Las horas deben ser un número decimal")
        return float(horas)
    return horas


Texto: TypeAlias = Annotated[str, AfterValidator(validar_unicode)]
Titulo: TypeAlias = Annotated[Texto, AfterValidator(validar_titulo)]
Persona: TypeAlias = Annotated[Texto, AfterValidator(recortar_persona)]
Horas: TypeAlias = Annotated[
    float,
    Field(ge=0, allow_inf_nan=False),
    BeforeValidator(convertir_horas),
]
Prioridad: TypeAlias = Literal["baja", "media", "alta", "bloqueante"]
Estado: TypeAlias = Literal[
    "pendiente", "en progreso", "en revisión", "completada"
]
IdPadre: TypeAlias = Annotated[int, Field(ge=1, strict=True)]


class DatosTarea(BaseModel):
    """Datos de una tarea, sin su padre ni su identificador.

    Solo `title` es obligatorio; el resto toma su valor por defecto. Es cada
    elemento de la lista con la que se crean varias subtareas a la vez.
    """

    title: Titulo = Field(description="Título breve de la tarea.")
    description: Texto = Field(
        default="", description="Texto que describe la tarea."
    )
    priority: Prioridad = Field(
        default="media",
        description="Prioridad: baja, media, alta o bloqueante.",
    )
    effort_hours: Horas = Field(
        default=0, description="Horas estimadas; admite decimales."
    )
    status: Estado = Field(
        default="pendiente",
        description=(
            "Estado: pendiente, en progreso, en revisión o completada."
        ),
    )
    assigned_to: Persona | None = Field(
        default=None,
        description=(
            "Persona asignada, sin espacios alrededor; null si la tarea está "
            "sin asignar."
        ),
    )


class TaskCreate(DatosTarea):
    """Datos de entrada para crear o modificar una tarea.

    Solo `title` es obligatorio; el resto toma su valor por defecto.
    """

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Revisar contrato",
                    "description": "Leer las cláusulas",
                    "priority": "alta",
                    "effort_hours": 2.5,
                    "status": "en progreso",
                    "assigned_to": "Ana",
                    "parent_id": None,
                }
            ]
        }
    )

    parent_id: IdPadre | None = Field(
        default=None,
        description="Identificador del padre; null si la tarea es principal.",
    )


class Task(TaskCreate):
    """Tarea guardada, con el identificador que le da el sistema."""

    # Sin este ejemplo se heredaría el de TaskCreate, que no tiene id.
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Revisar contrato",
                    "description": "Leer las cláusulas",
                    "priority": "alta",
                    "effort_hours": 2.5,
                    "status": "en progreso",
                    "assigned_to": "Ana",
                    "parent_id": 1,
                    "id": 2,
                }
            ]
        }
    )

    id: int = Field(
        ge=1, strict=True, description="Identificador único de la tarea."
    )


class Progreso(BaseModel):
    """Progreso de una tarea, calculado con todas sus descendientes."""

    total_descendants: int = Field(
        description="Número de descendientes, de cualquier nivel."
    )
    descendants_by_status: dict[Estado, int] = Field(
        description=(
            "Número de descendientes en cada estado; siempre están los cuatro."
        )
    )
    completed_percentage: float = Field(
        description=(
            "Porcentaje de descendientes completadas, de 0 a 100 y con un "
            "decimal como máximo. Sin subtareas, 100 si la tarea está "
            "completada y 0 si no."
        )
    )
    total_hours: float = Field(
        description="Horas de la tarea y de todas sus descendientes."
    )
    pending_hours: float = Field(
        description=(
            "Horas de la tarea y de sus descendientes que no están "
            "completadas."
        )
    )


class Arbol(Task):
    """Tarea con todas sus descendientes, cada una dentro de su padre."""

    # Sin este ejemplo se heredaría el de Task, que no tiene subtasks. No
    # lleva valores null porque FastAPI los quita del esquema.
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "title": "Revisar contrato",
                    "description": "Leer las cláusulas",
                    "priority": "alta",
                    "effort_hours": 2.5,
                    "status": "en progreso",
                    "assigned_to": "Ana",
                    "parent_id": 1,
                    "id": 2,
                    "subtasks": [
                        {
                            "title": "Revisar anexos",
                            "description": "",
                            "priority": "media",
                            "effort_hours": 1,
                            "status": "pendiente",
                            "assigned_to": "Luis",
                            "parent_id": 2,
                            "id": 4,
                            "subtasks": [],
                        }
                    ],
                }
            ]
        }
    )

    subtasks: list["Arbol"] = Field(
        default=[],
        description=(
            "Subtareas directas, en orden de id, cada una con las suyas."
        ),
    )


class Grupo(BaseModel):
    """Número de tareas de un grupo y suma de sus horas."""

    tasks: int = Field(description="Número de tareas.")
    hours: float = Field(description="Suma de las horas de esas tareas.")


class GrupoPersona(Grupo):
    """Tareas y horas de una persona, o de las tareas sin asignar."""

    assigned_to: str | None = Field(
        description=(
            "Nombre, escrito como en su tarea de id más bajo; null en el "
            "grupo de las tareas sin asignar."
        )
    )


class Resumen(BaseModel):
    """Reparto de todas las tareas y sus horas por estado y por persona."""

    by_status: dict[Estado, Grupo] = Field(
        description="Tareas y horas de cada estado; siempre están los cuatro."
    )
    by_person: list[GrupoPersona] = Field(
        description=(
            "Tareas y horas de cada persona, en orden alfabético; el último "
            "grupo es siempre el de las tareas sin asignar."
        )
    )


class RespuestaError(BaseModel):
    """Cuerpo de las respuestas de error, salvo las 422."""

    detail: str = Field(description="Explicación del error.")
