# Gestor de tareas

API REST hecha con FastAPI para gestionar tareas de trabajo. En esta versión permite crear tareas, consultar una por su identificador y ver la lista completa. Modificar y eliminar tareas llegará en próximas versiones.

## Requisitos

- Python 3.13 o 3.14

## Instalación

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

En Windows, usa `.venv\Scripts\python` en lugar de `.venv/bin/python`.

## Arranque

Ejecuta el comando desde la carpeta del proyecto, porque la ruta del fichero de datos es relativa a ella:

```bash
.venv/bin/python -m fastapi dev
```

La API queda disponible en http://127.0.0.1:8000 y la documentación interactiva, en http://127.0.0.1:8000/docs.

## Uso

| Método y ruta | Qué hace | Respuesta correcta |
|---|---|---|
| `POST /tasks` | Crea una tarea | 201 con la tarea creada |
| `GET /tasks/{id}` | Consulta una tarea | 200 con la tarea |
| `GET /tasks` | Lista todas las tareas, por orden de `id` | 200 con la lista, vacía si no hay tareas |

### Campos de una tarea

| Campo | Descripción | Valor por defecto |
|---|---|---|
| `id` | Número entero que asigna el sistema | — |
| `title` | Título breve, obligatorio | — |
| `description` | Descripción | `""` |
| `priority` | `baja`, `media`, `alta` o `bloqueante` | `"media"` |
| `effort_hours` | Horas estimadas, admite decimales | `0` |
| `status` | `pendiente`, `en progreso`, `en revisión` o `completada` | `"pendiente"` |
| `assigned_to` | Persona asignada | `null` |

### Ejemplo

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Revisar contrato", "priority": "alta", "effort_hours": 2.5}'
```

Respuesta:

```json
{
  "title": "Revisar contrato",
  "description": "",
  "priority": "alta",
  "effort_hours": 2.5,
  "status": "pendiente",
  "assigned_to": null,
  "id": 1
}
```

### Errores

| Código | Cuándo |
|---|---|
| 404 | No existe ninguna tarea con ese `id` |
| 422 | Falta `title` o el `id` de la ruta no es un número entero |
| 500 | La tarea no se ha podido guardar; las tareas anteriores no cambian |

## Limitaciones de esta versión

- **Las tareas no se recuperan al reiniciar.** Se guardan en `db/tareas.json`, pero la aplicación no lee ese fichero al arrancar. La primera tarea que se crea tras un reinicio sustituye a las anteriores, y los `id` vuelven a empezar en 1. También ocurre cuando `fastapi dev` se recarga al cambiar el código.
- **No se validan todos los datos.** Todavía se aceptan, por ejemplo, prioridades o estados que no están en la tabla, horas negativas y títulos en blanco.

## Estructura del proyecto

| Ruta | Contenido |
|---|---|
| `app/main.py` | Punto de entrada: crea la aplicación y registra las rutas |
| `app/models.py` | Modelos Pydantic de la tarea |
| `app/routers/tareas.py` | Endpoints de `/tasks` |
| `app/storage.py` | Tareas en memoria y guardado en JSON |
| `db/tareas.json` | Fichero de datos |
| `tests/` | Pruebas con pytest |
| `docs/` | Enunciado, historias, sprints y especificación |

## Pruebas

```bash
.venv/bin/python -m pytest -v
```

Las pruebas usan un fichero temporal y no modifican `db/tareas.json`. En Windows se omiten las que simulan un fallo al guardar.

## Uso de asistentes de IA

El proyecto se desarrolla con **Claude Code**, por sprints y con un equipo de agentes que se lanzan a mano y en orden: historias de usuario, especificación, revisión, pruebas, código, refactor y auditoría. Una persona revisa el resultado de cada paso y aprueba los sprints y la especificación antes de seguir.

Algunos prompts representativos:

1. `/arquitectura-skill Gestor de tareas, recurso tareas, fichero tareas.json`

   Creó el esqueleto inicial del proyecto, sin rutas ni lógica.

2. `lanza el tester para el sprint 1`

   Escribió las pruebas a partir de la especificación aprobada, antes de que existiera el código.

3. `cambia la spec y seguimos el ciclo`

   La auditoría descubrió que un fallo al guardar vaciaba el fichero de datos. En lugar de corregir solo el código, se añadió el caso a la especificación y a las pruebas, y después se arregló.
