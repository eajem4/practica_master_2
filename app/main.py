"""Punto de entrada de la API: crea la aplicación y registra las rutas."""

from fastapi import FastAPI

from app.routers import tareas

app: FastAPI = FastAPI(title="Gestor de tareas")
app.include_router(tareas.router)
