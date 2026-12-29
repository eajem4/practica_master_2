from pydantic import BaseModel


class TaskCreate(BaseModel):
    title: str
    description: str = ""
    priority: str = "media"
    effort_hours: float = 0
    status: str = "pendiente"
    assigned_to: str | None = None


class Task(TaskCreate):
    id: int
