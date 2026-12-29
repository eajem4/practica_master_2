# Gestor de tareas

API REST hecha con FastAPI para gestionar tareas de trabajo. Permite crear, consultar, listar, modificar y eliminar tareas, y dividirlas en subtareas. Todo se guarda en un fichero JSON.

## Requisitos

- Python 3.13 o 3.14

## Instalación

Desde la carpeta del proyecto:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

En Windows, crea el entorno con `py -m venv .venv` y usa `.venv\Scripts\python` en lugar de `.venv/bin/python` en todos los comandos.

## Arranque

Ejecuta el comando desde la carpeta del proyecto, porque la ruta del fichero de datos es relativa a ella:

```bash
.venv/bin/python -m fastapi dev
```

La API queda disponible en http://127.0.0.1:8000 y la documentación interactiva, en http://127.0.0.1:8000/docs. Desde esa página se pueden probar todas las rutas.

## Uso

| Método y ruta | Qué hace | Respuesta correcta |
|---|---|---|
| `POST /tasks` | Crea una tarea | 201 con la tarea creada |
| `GET /tasks/{id}` | Consulta una tarea | 200 con la tarea |
| `GET /tasks` | Lista todas las tareas, también las subtareas, por orden de `id` | 200 con la lista, vacía si no hay tareas |
| `PUT /tasks/{id}` | Sustituye todos los datos de una tarea, salvo su `id` | 200 con la tarea modificada |
| `DELETE /tasks/{id}` | Elimina de forma definitiva una tarea sin subtareas | 204 sin contenido |
| `DELETE /tasks/{id}?cascade=true` | Elimina una tarea y todas las que cuelgan de ella | 204 sin contenido |
| `GET /tasks/{id}/subtasks` | Lista las subtareas directas de una tarea, por orden de `id` | 200 con la lista, vacía si no tiene subtareas |
| `GET /tasks/{id}/ancestors` | Muestra de qué tareas cuelga, desde la principal hasta su padre | 200 con la lista, vacía si es una tarea principal |

En `PUT`, los campos opcionales que no se envían vuelven a su valor por defecto. El `id` de una tarea eliminada no se vuelve a usar.

### Campos de una tarea

| Campo | Descripción | Valor por defecto |
|---|---|---|
| `id` | Número entero que asigna el sistema | — |
| `title` | Título breve, obligatorio; no puede estar en blanco | — |
| `description` | Descripción | `""` |
| `priority` | `baja`, `media`, `alta` o `bloqueante` | `"media"` |
| `effort_hours` | Horas estimadas: 0 o más, admite decimales | `0` |
| `status` | `pendiente`, `en progreso`, `en revisión` o `completada` | `"pendiente"` |
| `assigned_to` | Persona asignada | `null` |
| `parent_id` | `id` de la tarea padre, o `null` si es una tarea principal | `null` |

`effort_hours` también se puede enviar como texto con punto decimal, por ejemplo `"2.5"`; se guarda como número. Los campos desconocidos se ignoran.

### Subtareas

Una subtarea es una tarea normal que indica en `parent_id` de qué tarea cuelga. Para crear una dentro de la tarea 1:

```bash
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Leer las cláusulas", "parent_id": 1}'
```

- **Mover:** un `PUT` con otro `parent_id` cambia la tarea de padre, junto con todo lo que cuelga de ella. Si no se envía `parent_id`, la tarea pasa a ser principal.
- **Límites:** hay 10 niveles como máximo, contando la tarea principal, y una tarea no puede colgar de sí misma ni de sus descendientes.
- **Eliminar:** una tarea con subtareas solo se elimina con `cascade=true`, que borra también todas sus descendientes. Sin ese parámetro se responde 409 y no se borra nada.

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
  "parent_id": null,
  "id": 1
}
```

### Errores

| Código | Cuándo |
|---|---|
| 400 | El cuerpo de la petición no está en UTF-8 |
| 404 | No existe ninguna tarea con ese `id` |
| 409 | La tarea que se quiere eliminar tiene subtareas, se superan los 10 niveles o una tarea colgaría de sí misma o de una descendiente |
| 422 | Falta `title`, algún dato no es válido, la tarea padre no existe, el `id` de la ruta no es un número entero o el valor de `cascade` no es válido |
| 500 | El cambio no se ha podido guardar; las tareas quedan como estaban |

Los errores 422 indican en `loc` cada dato incorrecto. Por ejemplo, al enviar `{"title": "Revisar contrato", "priority": "urgente"}`:

```json
{
  "detail": [
    {
      "type": "literal_error",
      "loc": ["body", "priority"],
      "msg": "Input should be 'baja', 'media', 'alta' or 'bloqueante'"
    }
  ]
}
```

## Fichero de datos

Las tareas se guardan en `db/tareas.json` con cada cambio y se cargan al arrancar la aplicación, así que se conservan al reiniciarla. Si el fichero no existe, la aplicación arranca sin tareas y lo crea al guardar la primera.

Los ficheros guardados antes de que existieran las subtareas también se cargan: sus tareas quedan como principales.

Si el fichero está dañado, contiene datos no válidos o las relaciones entre tareas no son correctas (un padre que no existe, un ciclo o más de 10 niveles), la aplicación no arranca, para no perder las tareas, y deja el fichero como estaba. El motivo aparece en la consola, al final del error:

```text
No se ha podido cargar db/tareas.json: tareas.0.priority: Input should be 'baja', 'media', 'alta' or 'bloqueante'
```

Las tareas se cuentan desde 0: `tareas.0` es la primera del fichero. En cambio, los errores de jerarquía indican el `id`: `parent_id: la tarea 7 tiene un padre que no existe` se refiere a la tarea con `id` 7.

Para volver a arrancar, detén `fastapi dev` con Ctrl+C, corrige ese dato y repite el comando. Si prefieres empezar sin tareas, mueve el fichero a otra carpeta.

## Estructura del proyecto

| Ruta | Contenido |
|---|---|
| `app/main.py` | Punto de entrada: crea la aplicación, registra las rutas y carga las tareas al arrancar |
| `app/models.py` | Modelos Pydantic de la tarea y sus validaciones |
| `app/routers/tareas.py` | Endpoints de `/tasks` |
| `app/storage.py` | Tareas en memoria, carga y guardado en JSON |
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
