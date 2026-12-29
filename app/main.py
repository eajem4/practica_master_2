from fastapi import FastAPI

from app.routers import tareas

app = FastAPI(title="Gestor de tareas")
app.include_router(tareas.router)
