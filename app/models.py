"""Modelos Pydantic de la API de tareas."""

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    """Datos de entrada para crear una tarea.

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
                }
            ]
        }
    )

    title: str = Field(description="Título breve de la tarea.")
    description: str = Field(
        default="", description="Texto que describe la tarea."
    )
    priority: str = Field(
        default="media",
        description="Prioridad: baja, media, alta o bloqueante.",
    )
    effort_hours: float = Field(
        default=0, description="Horas estimadas; admite decimales."
    )
    status: str = Field(
        default="pendiente",
        description=(
            "Estado: pendiente, en progreso, en revisión o completada."
        ),
    )
    assigned_to: str | None = Field(
        default=None,
        description="Persona asignada; null si la tarea está sin asignar.",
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
                    "id": 1,
                }
            ]
        }
    )

    id: int = Field(description="Identificador único de la tarea.")
