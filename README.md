# Gestor de tareas

API REST hecha con FastAPI para gestionar tareas de trabajo. Permite crear, consultar, listar, modificar y eliminar tareas, dividirlas en subtareas, buscarlas con filtros, ver cuánto se ha avanzado y completar, crear o duplicar varias de una vez. Todo se guarda en un fichero JSON.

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
| `GET /tasks` | Lista las tareas, también las subtareas, por orden de `id`; admite [filtros](#filtros) | 200 con la lista, vacía si no hay ninguna |
| `GET /tasks/summary` | Resume las tareas y las horas por estado y por persona | 200 con el resumen |
| `PUT /tasks/{id}` | Sustituye todos los datos de una tarea, salvo su `id` | 200 con la tarea modificada |
| `DELETE /tasks/{id}` | Elimina de forma definitiva una tarea sin subtareas | 204 sin contenido |
| `DELETE /tasks/{id}?cascade=true` | Elimina una tarea y todas las que cuelgan de ella | 204 sin contenido |
| `GET /tasks/{id}/subtasks` | Lista las subtareas directas de una tarea, por orden de `id` | 200 con la lista, vacía si no tiene subtareas |
| `GET /tasks/{id}/ancestors` | Muestra de qué tareas cuelga, desde la principal hasta su padre | 200 con la lista, vacía si es una tarea principal |
| `GET /tasks/{id}/progress` | Muestra cuánto se ha avanzado en una tarea y cuántas horas quedan | 200 con el progreso |
| `GET /tasks/{id}/tree` | Muestra una tarea con todas sus subtareas anidadas | 200 con el árbol |
| `POST /tasks/{id}/complete` | Completa una tarea y todas las que cuelgan de ella | 200 con el árbol de la tarea |
| `POST /tasks/{id}/subtasks` | Crea varias subtareas a la vez | 201 con la lista de tareas creadas |
| `POST /tasks/{id}/duplicate` | Copia una tarea y todas las que cuelgan de ella | 201 con el árbol de la copia |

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
| `assigned_to` | Persona asignada, o `null` si no hay ninguna | `null` |
| `parent_id` | `id` de la tarea padre, o `null` si es una tarea principal | `null` |

`effort_hours` también se puede enviar como texto con punto decimal, por ejemplo `"2.5"`; se guarda como número. Los campos desconocidos se ignoran.

`assigned_to` se guarda sin los espacios del principio y del final. Un nombre vacío o formado solo por espacios se guarda como `null`: la tarea queda sin asignar.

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

### Estado completado

Una tarea completada no puede dejar trabajo pendiente en sus subtareas. Por eso se responde 409, sin cambiar nada, al intentar:

- **Completar** con `PUT` una tarea que tiene alguna descendiente sin completar. Para completarlas todas a la vez está `POST /tasks/{id}/complete`.
- **Crear, mover o reabrir** una subtarea que quedaría sin completar dentro de una tarea completada. Reabrir es pasar una tarea de `completada` a otro estado.

Completar la última subtarea no completa a su padre.

**Cuidado al modificar:** un `PUT` sin `status` devuelve la tarea a `pendiente`, es decir, la reabre si estaba completada. En una subtarea completada cuyo padre también lo está:

- si se envía el `parent_id` de ese padre, o el de otro completado, se responde 409;
- si tampoco se envía `parent_id`, se acepta: la tarea queda `pendiente` y pasa a ser principal.

Para cambiar solo el título, envía también los demás datos con sus valores actuales, incluidos `status` y `parent_id`.

### Operaciones con varias tareas

Estas tres operaciones se hacen enteras o no cambian nada.

**Completar todo.** `POST /tasks/1/complete` completa la tarea 1 y todas sus descendientes, aunque su padre ya esté completado. No lleva cuerpo.

**Crear varias subtareas.** Se envía una lista con una tarea como mínimo. Todas se crean dentro de la tarea de la ruta; si alguna lleva `parent_id`, se ignora:

```bash
curl -X POST http://127.0.0.1:8000/tasks/1/subtasks \
  -H "Content-Type: application/json" \
  -d '[{"title": "Leer las cláusulas"}, {"title": "Revisar anexos", "effort_hours": 1.5}]'
```

Si alguna no es válida, no se crea ninguna. El error indica su posición en la lista, contando desde 0: `["body", 1, "title"]` es el título de la segunda.

**Duplicar.** `POST /tasks/1/duplicate` copia la tarea 1 con todas sus descendientes. Las copias tienen `id` nuevos y quedan en `pendiente`; los demás datos se conservan, y la copia cuelga del mismo padre que la original. No lleva cuerpo. Si ese padre está completado, se responde 409.

### Filtros

`GET /tasks` admite estos parámetros. Si se envían varios, devuelve las tareas que los cumplen todos:

| Parámetro | Qué tareas devuelve |
|---|---|
| `status` | Las que están en ese estado |
| `priority` | Las que tienen esa prioridad |
| `assigned_to` | Las de esa persona, con el nombre completo; si se envía vacío, las que están sin asignar |
| `root` | Con `true`, solo las tareas principales; con `false` no se filtra |
| `q` | Las que contienen ese texto en el título; vacío no filtra |

Si un parámetro se repite, solo cuenta el último valor.

Por ejemplo, las tareas pendientes de José que hablan de un contrato:

```bash
curl -G http://127.0.0.1:8000/tasks \
  --data-urlencode "status=pendiente" \
  --data-urlencode "assigned_to=José" \
  --data-urlencode "q=contrato"
```

En `assigned_to` y en `q` no importan las mayúsculas ni los acentos: `jose` encuentra también las tareas de `José`. La ñ sí es una letra distinta: `Pena` no encuentra las de `Peña`.

### Progreso, árbol y resumen

**Progreso.** `GET /tasks/1/progress`, para una tarea de 2.5 horas pendiente con dos subtareas, una completada de 1 hora y otra pendiente de 1.5:

```json
{
  "total_descendants": 2,
  "descendants_by_status": {
    "pendiente": 1,
    "en progreso": 0,
    "en revisión": 0,
    "completada": 1
  },
  "completed_percentage": 50.0,
  "total_hours": 5.0,
  "pending_hours": 4.0
}
```

- El recuento y el porcentaje incluyen las subtareas de todos los niveles, pero no la propia tarea. Las horas sí la incluyen.
- El porcentaje no llega a 100 mientras quede alguna subtarea sin completar. Si la tarea no tiene subtareas, es 100 si está completada y 0 si no.

**Árbol.** `GET /tasks/1/tree` devuelve la tarea con sus campos y, en `subtasks`, sus subtareas directas. Cada una lleva a su vez las suyas, o una lista vacía si no tiene.

**Resumen.** `GET /tasks/summary` cuenta todas las tareas, también las subtareas y las completadas. Con las tres tareas anteriores, si las dos subtareas son de Ana:

```json
{
  "by_status": {
    "pendiente": {"tasks": 2, "hours": 4.0},
    "en progreso": {"tasks": 0, "hours": 0.0},
    "en revisión": {"tasks": 0, "hours": 0.0},
    "completada": {"tasks": 1, "hours": 1.0}
  },
  "by_person": [
    {"tasks": 2, "hours": 2.5, "assigned_to": "Ana"},
    {"tasks": 1, "hours": 2.5, "assigned_to": null}
  ]
}
```

- Las personas salen por orden alfabético. El último grupo, con `null`, es siempre el de las tareas sin asignar.
- Un nombre escrito con distintas mayúsculas o acentos cuenta como una sola persona, igual que en los filtros. Se muestra como en su tarea de `id` más bajo.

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
| 409 | La tarea que se quiere eliminar tiene subtareas, se superan los 10 niveles, una tarea colgaría de sí misma o de una descendiente, o no se cumple la regla del [estado completado](#estado-completado) |
| 422 | Falta `title`, algún dato no es válido, el `parent_id` enviado no existe, la lista de subtareas está vacía, el `id` de la ruta no es un número entero o el valor de `cascade`, `status`, `priority` o `root` no es válido |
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

Los ficheros guardados antes de que existieran las subtareas también se cargan: sus tareas quedan como principales. Si algún nombre tiene espacios al principio o al final, se quitan al cargarlo, y el fichero se corrige con el siguiente cambio. También se cargan, sin cambiarlas, las tareas completadas que tengan subtareas sin completar: la regla del estado completado solo se aplica a los cambios nuevos.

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
| `app/models.py` | Modelos Pydantic de la tarea, el progreso, el árbol y el resumen, con sus validaciones |
| `app/routers/tareas.py` | Endpoints de `/tasks` |
| `app/storage.py` | Tareas en memoria, filtros y cálculos, carga y guardado en JSON |
| `app/textos.py` | Comparación y orden de nombres y textos |
| `db/tareas.json` | Fichero de datos |
| `tests/` | Pruebas con pytest |
| `docs/` | Enunciado, historias, sprints y especificación |
| `AGENTS.md`, `CLAUDE.md` y `.claude/` | Instrucciones del equipo de agentes |

## Pruebas

```bash
.venv/bin/python -m pytest -v
```

Las pruebas usan un fichero temporal y no modifican `db/tareas.json`. En Windows se omiten las que simulan un fallo al guardar.

## Metodología

El proyecto combina tres prácticas:

- **Agile:** el trabajo avanza en sprints pequeños, y cada uno termina con una versión que funciona. Las historias de usuario, con sus criterios de aceptación, están en `docs/backlog.md`, y el objetivo y el cierre de cada sprint, en `docs/sprints/`.
- **SDD (desarrollo guiado por especificación):** antes de programar, el comportamiento se describe en `docs/spec.md`, una única especificación que crece con cada sprint. Todo cambio de comportamiento pasa primero por ella.
- **TDD (desarrollo guiado por pruebas):** las pruebas se escriben a partir de la especificación y antes que el código. Primero fallan, después se programa hasta que pasan y, por último, se mejora el código sin cambiar lo que hace.

Cada criterio se puede seguir de principio a fin: historia (`HU`), criterio de aceptación en la especificación (`CA`), tarea del sprint, prueba y código. El nombre de cada prueba incluye el `CA` que comprueba. Solo los criterios de la entrega, como los de este README, se comprueban a mano y no tienen prueba.

## Uso de asistentes de IA

El proyecto se desarrolla con **Claude Code** y un equipo de agentes que se lanzan a mano y en orden: historias de usuario, especificación, revisión, pruebas, código, refactor y auditoría. Una persona revisa el resultado de cada paso y aprueba los sprints y la especificación antes de seguir.

Algunos prompts representativos:

1. `/arquitectura-skill Gestor de tareas, recurso tareas, fichero tareas.json`

   Creó el esqueleto inicial del proyecto, sin rutas ni lógica.

2. `lanza el tester para el sprint 1`

   Escribió las pruebas a partir de la especificación aprobada, antes de que existiera el código.

3. `cambia la spec y seguimos el ciclo`

   La auditoría descubrió que un fallo al guardar vaciaba el fichero de datos. En lugar de corregir solo el código, se añadió el caso a la especificación y a las pruebas, y después se arregló.
