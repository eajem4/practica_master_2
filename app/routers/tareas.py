from fastapi import APIRouter, HTTPException

from app import storage
from app.models import Task, TaskCreate

router = APIRouter(prefix="/tasks", tags=["tareas"])


@router.post("", response_model=Task, status_code=201)
def crear_tarea(datos: TaskCreate):
    return storage.crear(datos)


@router.get("/{id}", response_model=Task, status_code=200)
def consultar_tarea(id: int):
    if id not in storage.tareas:
        raise HTTPException(status_code=404, detail="Tarea no encontrada")
    return storage.tareas[id]


@router.get("", response_model=list[Task], status_code=200)
def listar_tareas():
    return list(storage.tareas.values())
