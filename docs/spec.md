# SPEC — Gestor de tareas

**Versión:** 5.1
**Estado:** Aprobada (2026-12-30)
**Última actualización:** 2026-12-30

## 1. Objetivo

API REST para gestionar tareas de trabajo, dirigida a quien necesita registrar
el trabajo pendiente y saber en qué estado está. El usuario puede crear,
consultar, listar, modificar y eliminar tareas, con datos validados que se
conservan al reiniciar la aplicación, y dividirlas en subtareas. También puede
filtrar el listado y ver el progreso y el árbol de una tarea y el resumen de
carga de trabajo, y completar, crear y duplicar varias tareas de una vez. Es la base de un proyecto que crecerá en entregas posteriores.

## 2. Alcance

### Incluido

- Crear una tarea (HU-01).
- Consultar una tarea por su identificador (HU-02).
- Listar todas las tareas (HU-03).
- Rechazar los datos no válidos (HU-04).
- Conservar las tareas al reiniciar la aplicación (HU-05).
- Modificar una tarea (HU-06).
- Eliminar una tarea (HU-07).
- Documentación de instalación, arranque y uso de IA, y entrega (HU-08, HU-09,
  HU-10).
- Crear una subtarea (HU-11).
- Mover una tarea a otro padre (HU-12).
- Conservar la jerarquía al reiniciar la aplicación (HU-13).
- Ver las subtareas de una tarea y su ruta (HU-14).
- Eliminar una tarea con todas sus descendientes (HU-15).
- Filtrar el listado y guardar los nombres de persona sin espacios alrededor
  (HU-16).
- Ver el progreso de una tarea (HU-17).
- Ver el árbol de una tarea (HU-18).
- Ver el resumen de carga de trabajo (HU-19).
- Controlar que una tarea completada no deje descendientes sin completar (HU-20).
- Completar una tarea con todas sus descendientes de una vez (HU-21).
- Crear varias subtareas a la vez (HU-22).
- Duplicar una tarea con todas sus descendientes (HU-23).

### Fuera de alcance

Todo el enunciado y toda la ampliación de subtareas están ya incluidos. No se
hará:

- Modificar solo algunos datos de una tarea: la modificación (`PUT`) sustituye la
  tarea entera (RN-09). Hay una sola excepción, aprobada por el humano el
  2026-12-29: `POST /tasks/{id}/complete` cambia solo el estado (RN-25).
- Completar una tarea automáticamente al completar su última subtarea (RN-24).
- Corregir los datos anteriores al sprint 5 que tengan una tarea completada con
  descendientes sin completar: se cargan sin cambios (RN-24).
- Recuperar tareas eliminadas: la eliminación es definitiva (RN-14).
- Reparar un fichero de datos dañado o con tareas o relaciones no válidas: hay
  que corregirlo a mano (RN-13).
- Conservar los permisos puestos a mano en el fichero de datos.
- Gestionar usuarios o permisos.
- Tratar unas horas tan enormes que su suma no sea un número finito: es un límite
  conocido del progreso y del resumen, aceptado por el humano el 2026-12-30.

## 3. Glosario

| Término | Definición |
|---------|------------|
| Tarea | Trabajo que hay que hacer, descrito por los campos de la sección 4 |
| Identificador (`id`) | Número entero que el sistema da a cada tarea al crearla |
| Prioridad (`priority`) | Importancia de la tarea, de menor a mayor: `baja`, `media`, `alta`, `bloqueante` |
| Estado (`status`) | Situación de la tarea: `pendiente`, `en progreso`, `en revisión`, `completada` |
| Horas de esfuerzo (`effort_hours`) | Horas estimadas para hacer la tarea; admite decimales |
| Tarea sin asignar | Tarea sin persona responsable: su `assigned_to` es `null` (P-01) |
| Fichero de datos | Fichero JSON en el que se guardan las tareas: `db/tareas.json` |
| Último identificador (`ultimo_id`) | El mayor `id` asignado hasta ahora, aunque su tarea se haya eliminado; 0 si no se ha asignado ninguno |
| Subtarea | Tarea que cuelga de otra, su padre, indicada en `parent_id` |
| Padre | Tarea de la que cuelga directamente una subtarea |
| Tarea principal | Tarea sin padre: su `parent_id` es `null` |
| Descendientes | Las subtareas de una tarea, las subtareas de estas y así sucesivamente |
| Nivel | Posición en la jerarquía: una tarea principal está en el nivel 1 y una subtarea, en el siguiente al de su padre |
| Ruta | Tareas de las que cuelga una tarea, desde la principal hasta su padre |
| Ciclo | Relación no válida en la que una tarea cuelga de sí misma, directamente o a través de otras |
| Mover | Modificar una tarea para cambiar su `parent_id` |
| Completar | Pasar una tarea de otro estado a `completada` |
| Reabrir | Pasar una tarea de `completada` a otro estado |
| Tarea sin completar | Tarea en cualquier estado que no sea `completada` |
| Duplicar | Crear una copia de una tarea y de todas sus descendientes |
| Filtro | Parámetro de la consulta de `GET /tasks` que limita las tareas que se ven |
| Marca | Signo añadido a una letra que Unicode permite separar de ella, como el acento, la diéresis, la tilde de la ã o la cedilla de la ç |
| Progreso | Recuento por estado de las descendientes de una tarea, su porcentaje completado y sus horas, según RN-21 |
| Árbol | Una tarea con todas sus descendientes anidadas, cada una dentro de su padre |
| Resumen | Número de tareas y horas, por estado y por persona, de todas las tareas |
| Horas pendientes | Horas de las tareas que no están en estado `completada`, no solo de las que están en `pendiente` |

## 4. Modelo de datos

### Task

| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| id | int | Sí (generado) | — | ≥ 1, único | Identificador de la tarea |
| title | str | Sí | — | Debe enviarse; no puede estar vacío ni formado solo por espacios en blanco; Unicode válido | Título breve |
| description | str | No | `""` | Puede estar vacía; Unicode válido | Texto que describe la tarea |
| priority | str | No | `"media"` | `baja`, `media`, `alta` o `bloqueante` | Prioridad |
| effort_hours | float | No | `0` | Número finito ≥ 0, admite decimales; también como texto (P-11) | Horas estimadas |
| status | str | No | `"pendiente"` | `pendiente`, `en progreso`, `en revisión` o `completada` | Estado |
| assigned_to | str o `null` | No | `null` (P-01) | Unicode válido; se guarda sin espacios alrededor (RN-18) | Nombre de la persona asignada |
| parent_id | int o `null` | No | `null` | Entero ≥ 1. RN-15, RN-16 y RN-17 fijan aparte qué padres se admiten y con qué error se rechazan los demás | Identificador del padre; `null` si la tarea es principal |

Los valores de `priority` y `status` se escriben exactamente así, con el espacio
y el acento. `effort_hours` se compara como número: `0` y `0.0` son iguales.

Un dato que no cumple su tipo o la columna "Restricciones" no es válido y se
rechaza (RN-07). Los tipos son los de JSON y no se convierten, con una sola
excepción: `effort_hours` (P-11). Un texto tiene Unicode válido si se puede
escribir en UTF-8; `"\ud800"` no lo cumple.

`effort_hours` acepta un número JSON o un texto que represente un número
decimal. El texto solo puede tener cifras (0-9), con un punto decimal opcional
seguido de más cifras, y su valor DEBE ser finito. Se guarda y se devuelve como
número: `"2.5"` pasa a ser `2.5`. No son válidos, por ejemplo, `"muchas"`, `""`,
`"2,5"`, `"-1"`, `"NaN"`, `"1e999"`, `"1e3"`, `" 2.5 "` y `"1_000"`, ni los
valores `true` y `false`. Vale igual al crear, al modificar y al cargar el
fichero de datos.

`parent_id` solo acepta un entero JSON o `null`. No son válidos, por ejemplo,
`"1"`, `1.5`, `1.0`, `true`, `0` y `-1`. Vale igual al crear, al modificar y al
cargar el fichero de datos. La excepción es `POST /tasks/{id}/subtasks`, donde se
ignora con cualquier valor (RN-26).

Los textos se guardan como se envían, sin recortar espacios, con una sola
excepción: `assigned_to`, que se guarda sin espacios al principio ni al final y,
si queda vacío, como `null` (RN-18). Los campos desconocidos se ignoran, también
al cargar el fichero de datos, y no se conservan.

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|
| `TaskCreate` | Entrada en `POST /tasks` y en `PUT /tasks/{id}` | title, description, priority, effort_hours, status, assigned_to, parent_id |
| `Task` | Salida de los endpoints de las secciones 5.1 a 5.4, 5.7, 5.8 y 5.14 | id, title, description, priority, effort_hours, status, assigned_to, parent_id |
| Progreso | Salida de `GET /tasks/{id}/progress` | total_descendants, descendants_by_status, completed_percentage, total_hours, pending_hours (P-20) |
| Árbol | Salida de `GET /tasks/{id}/tree`, `POST /tasks/{id}/complete` y `POST /tasks/{id}/duplicate` | los ocho de `Task` y subtasks (P-21) |
| Resumen | Salida de `GET /tasks/summary` | by_status, by_person (P-22) |
| Subtarea de la lista | Cada elemento de la entrada de `POST /tasks/{id}/subtasks` | los siete de `TaskCreate`, salvo parent_id: title, description, priority, effort_hours, status, assigned_to |

Los nombres de los campos forman parte del contrato. Los de los cuatro últimos
esquemas, no: aquí solo los identifican. Los campos del progreso, del árbol y del
resumen se detallan en las secciones 5.10 a 5.12.

## 5. Contrato de la API

En todas las rutas, qué cuerpos dan 400 y qué valores de `id` dan 422 se lee con
los límites conocidos de la sección 5.16.

### 5.1 `POST /tasks` — Crear una tarea

- **Entrada:** `TaskCreate` en JSON. Si se envía un `id`, se ignora.
- **Respuesta OK:** `201 Created` → `Task`, con todos sus campos.
- **Errores:** la existencia del padre se comprueba solo si los demás datos son
  válidos (P-17). Si coinciden los dos 409, se avisa del máximo de niveles (P-26).

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | El cuerpo no está en UTF-8, salvo lo que precisa la sección 5.16 | `{"detail": "There was an error parsing the body"}`, estándar de FastAPI |
  | 409 | El padre está en el nivel 10 (RN-16) | `{"detail": "Se supera el máximo de 10 niveles"}` (P-15) |
  | 409 | El padre está completado y la tarea nueva, sin completar (RN-24) | `{"detail": "La tarea padre está completada"}` (P-25) |
  | 422 | Falta `title`, algún dato no es válido (RN-07) o el cuerpo entero no es válido | Formato de la sección 5.6 |
  | 422 | Ninguna tarea tiene el `id` indicado en `parent_id` (RN-15) | Formato de la sección 5.6, con el error de padre inexistente (P-13) |
  | 500 | La tarea no se puede guardar (RN-05) | `{"detail": "No se ha podido guardar la tarea"}` (P-06) |

### 5.2 `GET /tasks/{id}` — Consultar una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `200 OK` → `Task`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |

### 5.3 `GET /tasks` — Listar y filtrar las tareas

- **Entrada:** estos filtros en la consulta, todos opcionales (RN-20):

  | Filtro | Tipo | Por defecto | Qué tareas se ven |
  |--------|------|-------------|-------------------|
  | `status` | uno de los cuatro estados | no se filtra | Las que tienen ese estado |
  | `priority` | una de las cuatro prioridades | no se filtra | Las que tienen esa prioridad |
  | `assigned_to` | str | no se filtra | Las de esa persona, comparada según RN-19. Vacío o formado solo por espacios en blanco: las que están sin asignar |
  | `root` | bool, con los mismos valores que `cascade` (P-18) | `false` | Con `true`, solo las principales. Con `false` no se filtra |
  | `q` | str | no se filtra | Las que contienen ese texto en el título, comparado según RN-19. Vacío: no se filtra |

- **Respuesta OK:** `200 OK` → array JSON de `Task`, en orden creciente de `id`
  (P-03). Es una lista plana, con las tareas principales y las subtareas que
  cumplen todos los filtros enviados. Sin filtros, están todas las tareas. Si no
  hay ninguna, el array está vacío: `[]`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | `status`, `priority` o `root` no tienen un valor válido o están vacíos | Formato de la sección 5.6 |

### 5.4 `PUT /tasks/{id}` — Modificar una tarea

- **Entrada:** `id` en la ruta, entero, y `TaskCreate` en JSON. Si el cuerpo
  incluye un `id`, se ignora. Con otro `parent_id`, la tarea se mueve.
- **Respuesta OK:** `200 OK` → `Task`, con los datos nuevos.
- **Errores:** si el `id` no existe y además algún dato no es válido, se responde
  422. Las comprobaciones se hacen en este orden y se responde con la primera que
  falla: datos no válidos (422), padre inexistente (422), tarea inexistente
  (404), ciclo (409), máximo de niveles (409) y estado completado (409, RN-24). Los
  dos textos de RN-24 nunca coinciden (P-26).

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | El cuerpo no está en UTF-8, salvo lo que precisa la sección 5.16 | `{"detail": "There was an error parsing the body"}`, estándar de FastAPI |
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 409 | Se forma un ciclo (RN-17) | `{"detail": "Una tarea no puede colgar de sí misma ni de sus descendientes"}` (P-16) |
  | 409 | La tarea o alguna de sus descendientes pasa del nivel 10 (RN-16) | `{"detail": "Se supera el máximo de 10 niveles"}` (P-15) |
  | 409 | Se completa la tarea y alguna de sus descendientes está sin completar (RN-24) | `{"detail": "La tarea tiene descendientes sin completar"}` (P-24) |
  | 409 | Se mueve o se reabre la tarea, queda sin completar y su padre está completado (RN-24) | `{"detail": "La tarea padre está completada"}` (P-25) |
  | 422 | `id` no es un número entero, falta `title`, algún dato no es válido (RN-07) o el cuerpo entero no es válido | Formato de la sección 5.6 |
  | 422 | Ninguna tarea tiene el `id` indicado en `parent_id` (RN-15) | Formato de la sección 5.6, con el error de padre inexistente (P-13) |
  | 500 | La modificación no se puede guardar (RN-11) | `{"detail": "No se ha podido guardar la tarea"}` (P-09) |

### 5.5 `DELETE /tasks/{id}` — Eliminar una tarea

- **Entrada:** `id` en la ruta, entero, y `cascade` en la consulta, booleano,
  opcional y `false` por defecto (P-18). Con `cascade=true` se eliminan también
  todas las descendientes.
- **Respuesta OK:** `204 No Content`, sin cuerpo.
- **Errores:** las comprobaciones se hacen en este orden y se responde con la
  primera que falla: 422, 404 y 409.

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 409 | La tarea tiene subtareas y `cascade` es `false` o no se envía (RN-14) | `{"detail": "La tarea tiene subtareas"}` (P-14) |
  | 422 | `id` no es un número entero o `cascade` no es un valor válido | Formato de la sección 5.6 |
  | 500 | La eliminación no se puede guardar (RN-11) | `{"detail": "No se ha podido eliminar la tarea"}` (P-09) |

### 5.6 Formato de los errores 422

El cuerpo es JSON: `{"detail": [...]}`, con al menos un elemento por cada dato
incorrecto. Cada elemento tiene exactamente estos campos del formato estándar de
FastAPI (P-10):

| Campo | Contenido |
|-------|-----------|
| `type` | Tipo de error |
| `loc` | Dónde está el error: `["body", "<campo>"]` para un campo del cuerpo, `["path", "id"]` para el `id` de la ruta y `["query", "<parámetro>"]` para `cascade`, `status`, `priority` y `root`. En `POST /tasks/{id}/subtasks`, `["body", <posición>, "<campo>"]`, con la posición de la tarea en la lista, contando desde 0: por ejemplo, `["body", 1, "title"]` |
| `msg` | Explicación legible. Su texto no forma parte del contrato, salvo en el error de padre inexistente |

Si el cuerpo entero no es válido (JSON mal escrito, ausente, una lista o sin
`Content-Type` de JSON), `loc` empieza por `"body"` y puede no llevar un campo:
`["body"]` o `["body", <posición>]`, con la posición del fallo en el texto.

`POST /tasks/{id}/subtasks` recibe una lista, así que allí lo no válido es un
objeto en lugar de la lista, y también una lista vacía; en los dos casos, `loc` es
`["body"]`. Si un elemento de la lista no es un objeto, `loc` es
`["body", <posición>]`, con su posición en la lista. Se señalan a la vez los
errores de todas las tareas de la lista y el del `id` de la ruta, si lo hay.

El dato recibido no se repite en la respuesta. `/docs` describe los errores 422
con dos campos opcionales más, `input` y `ctx`, que la API nunca envía (sección
5.16).

El error de padre inexistente (RN-15), solo en `POST /tasks` y `PUT /tasks/{id}`,
es siempre este cuerpo, con un solo
elemento (P-13): `{"detail": [{"type": "value_error", "loc": ["body",
"parent_id"], "msg": "La tarea padre no existe"}]}`.

### 5.7 `GET /tasks/{id}/subtasks` — Ver las subtareas de una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `200 OK` → array JSON de `Task` con las subtareas directas,
  sin las demás descendientes, en orden creciente de `id` (P-03). Sin subtareas,
  `[]`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |

### 5.8 `GET /tasks/{id}/ancestors` — Ver la ruta de una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `200 OK` → array JSON de `Task` con las tareas de las que
  cuelga, desde la principal hasta su padre, sin incluir la propia tarea. El
  orden es el de la jerarquía, no el de `id`. Si la tarea es principal, `[]`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |

### 5.9 `/docs` — Documentación interactiva

`/docs` DEBE mostrar lo siguiente. Se comprueba en `GET /openapi.json`, el
esquema del que sale esa página:

- Las trece operaciones de las secciones 5.1 a 5.5, 5.7, 5.8 y 5.10 a 5.15, cada
  una con exactamente estos códigos de respuesta:

  | Operación | Códigos |
  |-----------|---------|
  | `POST /tasks` | 201, 400, 409, 422, 500 |
  | `GET /tasks` | 200, 422 |
  | `GET /tasks/{id}` | 200, 404, 422 |
  | `PUT /tasks/{id}` | 200, 400, 404, 409, 422, 500 |
  | `DELETE /tasks/{id}` | 204, 404, 409, 422, 500 |
  | `GET /tasks/{id}/subtasks` | 200, 404, 422 |
  | `GET /tasks/{id}/ancestors` | 200, 404, 422 |
  | `GET /tasks/{id}/progress` | 200, 404, 422 |
  | `GET /tasks/{id}/tree` | 200, 404, 422 |
  | `GET /tasks/summary` | 200 |
  | `POST /tasks/{id}/complete` | 200, 404, 422, 500 |
  | `POST /tasks/{id}/subtasks` | 201, 400, 404, 409, 422, 500 |
  | `POST /tasks/{id}/duplicate` | 201, 404, 409, 422, 500 |

- En cada 409, todos los textos de `detail` que puede dar esa operación:

  | Operación | Textos del 409 |
  |-----------|----------------|
  | `POST /tasks` | P-15 y P-25 |
  | `PUT /tasks/{id}` | P-15, P-16, P-24 y P-25 |
  | `DELETE /tasks/{id}` | P-14 |
  | `POST /tasks/{id}/subtasks` | P-15 y P-25 |
  | `POST /tasks/{id}/duplicate` | P-25 |

- El cuerpo de `POST /tasks/{id}/subtasks`: obligatorio, un array de un elemento
  como mínimo (`minItems` igual a 1), cuyos elementos tienen exactamente los seis
  campos de "Subtarea de la lista", sin `parent_id`, y solo `title` obligatorio.
  Su esquema PUEDE llevar un ejemplo; si lo lleva, no incluye `parent_id`.
- `POST /tasks/{id}/complete` y `POST /tasks/{id}/duplicate`, sin cuerpo de
  entrada. Su respuesta correcta tiene el mismo esquema que la de
  `GET /tasks/{id}/tree`, y la de `POST /tasks/{id}/subtasks` es un array de
  `Task`.
- Los esquemas `TaskCreate` y `Task` con los campos de la sección 4, incluido
  `parent_id`.
- Un ejemplo de `TaskCreate` y otro de `Task`, con todos sus campos. El de
  `TaskCreate` lleva `parent_id` igual a `null`, para que se pueda enviar tal cual
  aunque no haya tareas.
- El parámetro `cascade` de `DELETE /tasks/{id}`: en la consulta, booleano,
  opcional y con `false` por defecto.
- Los cinco filtros de `GET /tasks`: en la consulta y opcionales; `status` y
  `priority`, con sus cuatro valores, y `root`, booleano y con `false` por
  defecto.
- Los campos de las respuestas del progreso, del árbol y del resumen (secciones
  5.10 a 5.12). El esquema del árbol PUEDE llevar un ejemplo; si lo lleva, DEBE
  incluir `subtasks`. Que en ese ejemplo aparezca o no un campo con valor `null`
  no forma parte del contrato.

### 5.10 `GET /tasks/{id}/progress` — Ver el progreso de una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `200 OK` → objeto con exactamente estos campos (P-20),
  calculados según RN-21:

  | Campo | Tipo | Contenido |
  |-------|------|-----------|
  | `total_descendants` | int | Número de descendientes, de cualquier nivel |
  | `descendants_by_status` | objeto | Número de descendientes en cada estado. Sus claves son siempre los cuatro estados, tal cual |
  | `completed_percentage` | float | Porcentaje completado, de 0 a 100, con un decimal como máximo |
  | `total_hours` | float | Horas de la tarea y de sus descendientes |
  | `pending_hours` | float | Horas pendientes de la tarea y de sus descendientes |

- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |

### 5.11 `GET /tasks/{id}/tree` — Ver el árbol de una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `200 OK` → la tarea pedida, con los ocho campos de `Task` y
  uno más, `subtasks` (P-21): el array de sus subtareas directas, en orden
  creciente de `id`, cada una con esos mismos nueve campos (RN-22).
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |

### 5.12 `GET /tasks/summary` — Ver el resumen de carga de trabajo

- **Entrada:** ninguna. `summary` no se interpreta como el `id` de una tarea.
- **Respuesta OK:** `200 OK` → objeto con exactamente estos campos (P-22),
  calculados según RN-23:

  | Campo | Tipo | Contenido |
  |-------|------|-----------|
  | `by_status` | objeto | Sus claves son siempre los cuatro estados, tal cual. Cada valor es un objeto con `tasks` y `hours` |
  | `by_person` | array | Un objeto por persona, con `assigned_to`, `tasks` y `hours`. El último es siempre el de las tareas sin asignar, con `assigned_to` igual a `null` |

  `tasks` es el número de tareas (int) y `hours`, la suma de sus horas (float).
- **Errores:** ninguno definido; el usuario no envía datos.

### 5.13 `POST /tasks/{id}/complete` — Completar todo de una vez

- **Entrada:** `id` en la ruta, entero. No lleva cuerpo.
- **Respuesta OK:** `200 OK` → el árbol de la tarea, ya completado, con la misma
  forma que en la sección 5.11 (RN-25, P-27).
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |
  | 500 | El cambio no se puede guardar (RN-28) | `{"detail": "No se ha podido guardar la tarea"}` (P-28) |

### 5.14 `POST /tasks/{id}/subtasks` — Crear varias subtareas a la vez

- **Entrada:** `id` en la ruta, entero, que es el padre de todas, y en el cuerpo
  un array JSON con una tarea como mínimo: `[{"title": "A"}, {"title": "B"}]`.
  Cada tarea lleva los campos de `TaskCreate`, salvo `parent_id`. Si se envían
  `id` o `parent_id`, se ignoran, sea cual sea su valor (RN-26).
- **Respuesta OK:** `201 Created` → array JSON de `Task` con las tareas creadas, en
  el orden de la lista enviada (P-27).
- **Errores:** las comprobaciones se hacen en este orden y se responde con la
  primera que falla: datos no válidos (422), padre inexistente (404), máximo de
  niveles (409) y padre completado (409) (P-26).

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | El cuerpo no está en UTF-8, salvo lo que precisa la sección 5.16 | `{"detail": "There was an error parsing the body"}`, estándar de FastAPI |
  | 404 | Ninguna tarea tiene el `id` de la ruta | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 409 | El padre está en el nivel 10 (RN-16) | `{"detail": "Se supera el máximo de 10 niveles"}` (P-15) |
  | 409 | El padre está completado y alguna tarea de la lista, sin completar (RN-24) | `{"detail": "La tarea padre está completada"}` (P-25) |
  | 422 | `id` no es un número entero, la lista está vacía, alguna tarea no es válida (RN-07) o el cuerpo entero no es válido | Formato de la sección 5.6 |
  | 500 | Las tareas no se pueden guardar (RN-28) | `{"detail": "No se ha podido guardar la tarea"}` (P-28) |

### 5.15 `POST /tasks/{id}/duplicate` — Duplicar una tarea

- **Entrada:** `id` en la ruta, entero. No lleva cuerpo.
- **Respuesta OK:** `201 Created` → el árbol de la copia, con la misma forma que en
  la sección 5.11 (RN-27, P-27).
- **Errores:** se comprueban en este orden: 422, 404 y 409.

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 409 | El padre de la tarea está completado (RN-27) | `{"detail": "La tarea padre está completada"}` (P-25) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |
  | 500 | La copia no se puede guardar (RN-28) | `{"detail": "No se ha podido guardar la tarea"}` (P-28) |

### 5.16 Límites conocidos

El humano los aceptó el 2026-12-30 (P-29). Describen lo que hace la API en casos
poco habituales, valen en todas las rutas afectadas y prevalecen sobre lo que digan
las demás secciones. No llevan CA: no son un comportamiento que se pida.

- **Números de más de 4300 cifras:** si el cuerpo contiene un número entero JSON de
  más de 4300 cifras, en cualquier campo, también en los que se ignoran, se responde
  400 con `{"detail": "There was an error parsing the body"}`, no 422.
- **Otras formas de escribir el `id` de la ruta:** `/tasks/1.0`, `/tasks/+1`,
  `/tasks/0_1` y `/tasks/%201` se tratan como la tarea 1, no dan 422. Ocurre en
  todas las rutas con `{id}`, también al modificar y al eliminar.
- **Codificación del cuerpo:** se aceptan también los cuerpos en UTF-16 y en
  UTF-32, no dan 400.
- **`/docs` y los errores 422:** `/docs` los describe con dos campos opcionales,
  `input` y `ctx`, que la API no envía. La respuesta real es la de la sección 5.6.

## 6. Reglas de negocio

- **RN-01:** al crear una tarea, solo `title` es obligatorio. Los campos
  opcionales que no se envían DEBEN tomar el valor por defecto de la sección 4.
- **RN-02:** el sistema asigna el `id`. Si no se ha asignado ningún `id`, la
  primera tarea recibe el 1 y cada tarea creada recibe el siguiente entero, como
  precisa RN-14. Una petición rechazada NO consume ningún `id`.
- **RN-03:** *Sustituida por RN-06 (sprint 2).* Una tarea creada DEBE quedar guardada en el fichero de datos antes
  de responder. El fichero es un objeto JSON en UTF-8 con la clave `tareas`,
  cuyo valor es el array de todas las tareas, cada una con los siete campos de
  `Task`: `{"tareas": [{"id": 1, "title": "Preparar informe", ...}]}`. Sin
  tareas es `{"tareas": []}`. Si el fichero no existe al guardar, se crea.
- **RN-04:** una petición rechazada NO cambia las tareas ni el fichero de datos.
- **RN-05:** si al crear una tarea falla el guardado, sea cual sea la causa y
  aunque falle a mitad de la escritura, la API DEBE responder con el error 500
  de la sección 5.1 y la tarea NO se da por creada: el fichero de datos conserva
  el contenido que tenía antes de la petición, las tareas no cambian y no se
  consume ningún `id`. Si el fichero no existía antes de la petición, sigue sin
  existir.
- **RN-06:** *Sustituida por RN-12 (sprint 3).* Todo cambio (crear, modificar o eliminar) DEBE quedar guardado en el
  fichero de datos antes de responder. El fichero es un objeto JSON en UTF-8 con
  dos claves (P-08): `ultimo_id`, el último identificador asignado, y `tareas`,
  el array de todas las tareas, cada una con los siete campos de `Task`:
  `{"ultimo_id": 1, "tareas": [{"id": 1, "title": "Preparar informe", ...}]}`.
  Si el fichero no existe al guardar, se crea. Sustituye a RN-03.
- **RN-07:** los datos de una tarea DEBEN cumplir la sección 4 al crear y al
  modificar. Si alguno no la cumple, la petición se rechaza con 422, nunca con un
  500, y la respuesta señala todos los datos incorrectos, aunque sean varios. La
  única excepción es un número entero de más de 4300 cifras, que da 400 (sección
  5.16).
- **RN-08:** *Sustituida por RN-13 (sprint 3).* Al arrancar, antes de atender peticiones, la aplicación DEBE cargar
  las tareas y `ultimo_id` del fichero de datos (P-07):
  - Si el fichero no existe, arranca sin tareas y no lo crea hasta que haya algo
    que guardar.
  - Si falta `ultimo_id`, como en los ficheros del sprint 1, o es menor que el
    mayor `id` de las tareas, se usa el mayor `id`, o 0 si no hay tareas. Si a
    una tarea le falta un campo opcional, toma su valor por defecto.
  - Las tareas se listan en orden creciente de `id`, aunque en el fichero estén
    desordenadas.
  - La aplicación NO arranca si el fichero no se puede leer, no es JSON en
    UTF-8, no es un objeto con el array `tareas`, tiene un `ultimo_id` que no es
    un entero ≥ 0, repite algún `id` o contiene alguna tarea que no cumple la
    sección 4. No se carga ninguna tarea, el error explica el motivo (P-12) y el
    fichero queda como estaba.
- **RN-09:** modificar sustituye todos los datos de la tarea, salvo su `id`. Los
  campos opcionales que no se envían DEBEN volver al valor por defecto de la
  sección 4. Las demás tareas no cambian y no se crea ninguna.
- **RN-10:** *Sustituida por RN-14 (sprint 3).* Eliminar borra la tarea de forma definitiva. Las demás no cambian.
  Su `id` NO se reutiliza, tampoco después de reiniciar: la siguiente tarea
  recibe `ultimo_id` + 1.
- **RN-11:** si al modificar o eliminar falla el guardado, sea cual sea la causa
  y aunque falle a mitad de la escritura, la API DEBE responder con el error 500
  de la sección 5.4 o 5.5 y el cambio NO se da por hecho: el fichero de datos
  conserva el contenido que tenía antes de la petición y las tareas no cambian.
- **RN-12:** todo cambio (crear, modificar o eliminar) DEBE quedar guardado en el
  fichero de datos antes de responder. El fichero es un objeto JSON en UTF-8 con
  dos claves (P-08): `ultimo_id`, el último identificador asignado, y `tareas`,
  el array de todas las tareas, principales y subtareas, cada una con los ocho
  campos de `Task`: `{"ultimo_id": 1, "tareas": [{"id": 1, "title": "Preparar
  informe", ..., "parent_id": null}]}`. Si el fichero no existe al guardar, se
  crea. Sustituye a RN-06.
- **RN-13:** al arrancar, antes de atender peticiones, la aplicación DEBE cargar
  las tareas y `ultimo_id` del fichero de datos (P-07). Sustituye a RN-08:
  - Si el fichero no existe, arranca sin tareas y no lo crea hasta que haya algo
    que guardar.
  - Si falta `ultimo_id`, como en los ficheros del sprint 1, o es menor que el
    mayor `id` de las tareas, se usa el mayor `id`, o 0 si no hay tareas. Si a
    una tarea le falta un campo opcional, toma su valor por defecto: en los
    ficheros anteriores al sprint 3, sin `parent_id`, todas las tareas son
    principales.
  - Las tareas se listan en orden creciente de `id`, aunque en el fichero estén
    desordenadas. Un padre PUEDE tener un `id` mayor que el de su subtarea y
    aparecer después que ella en el fichero.
  - Los nombres de `assigned_to` se corrigen en memoria según RN-18, sin escribir
    en el fichero.
  - La aplicación NO arranca si el fichero no se puede leer, no es JSON en
    UTF-8, no es un objeto con el array `tareas`, tiene un `ultimo_id` que no es
    un entero ≥ 0, repite algún `id` o contiene alguna tarea que no cumple la
    sección 4. Tampoco si alguna tarea tiene un padre que no existe, si las
    relaciones forman un ciclo o si alguna tarea está por debajo del nivel 10
    (P-19). No se carga ninguna tarea, el error explica el motivo (P-12) y el
    fichero queda como estaba.
  - Si las relaciones tienen varios de estos problemas, se avisa del primero en
    este orden: padre inexistente, ciclo y máximo de niveles. En un ciclo, el
    motivo señala una tarea que está dentro de él, no una que solo cuelga de él
    (P-19).
- **RN-14:** eliminar borra la tarea de forma definitiva, pero solo si no tiene
  subtareas: si las tiene, la petición se rechaza con 409 y no se borra nada. Con
  `cascade=true` se borran la tarea y todas sus descendientes, de cualquier
  nivel, o ninguna. Las demás tareas no cambian, tampoco el padre de la
  eliminada. El `id` de una tarea eliminada NO se reutiliza, tampoco después de
  reiniciar: la siguiente tarea recibe `ultimo_id` + 1. Sustituye a RN-10.
- **RN-15:** si se envía un `parent_id` distinto de `null`, al crear o al
  modificar, DEBE ser el `id` de una tarea que existe; si no, la petición se
  rechaza con 422. Se comprueba solo si todos los datos cumplen RN-07, así que
  este error nunca aparece junto a otros (P-17). Crear una subtarea o mover una
  tarea NO cambia los datos de ninguna otra: las descendientes de la tarea movida
  siguen colgando de la misma tarea. En `POST /tasks/{id}/subtasks` el padre es el
  de la ruta, y si no existe se responde 404 (RN-26).
- **RN-16:** la jerarquía tiene 10 niveles como máximo, y una tarea principal
  ocupa el nivel 1. Crear una subtarea por debajo del nivel 10, o mover una tarea
  de modo que ella o alguna de sus descendientes pase del nivel 10, se rechaza
  con 409.
- **RN-17:** mover una tarea NO puede formar un ciclo: si el nuevo padre es la
  propia tarea o una de sus descendientes, la petición se rechaza con 409.
- **RN-18:** el nombre de `assigned_to` se guarda sin espacios en blanco al
  principio ni al final. Los interiores se mantienen. Si queda vacío, se guarda
  como `null`: la tarea está sin asignar. Los tabuladores y los saltos de línea
  también son espacios en blanco, como en `title`. Se aplica al crear, al
  modificar y al cargar el fichero de datos. Completa a RN-13: cargar corrige el
  nombre en memoria, pero no escribe en el fichero, que se actualiza con el
  siguiente cambio que se guarde.
- **RN-19:** al comparar textos no se distinguen mayúsculas ni marcas: `José`,
  `Jose` y `JOSE` son iguales, y también `Conceição` y `Conceicao`. La única
  excepción es la ñ, que es una letra distinta de la n, en mayúscula o en
  minúscula, y es la misma tanto si llega como un solo carácter como si llega
  como una n seguida de la tilde combinable (U+0303). Los espacios cuentan, salvo
  los del principio y el final de un nombre de persona, que se quitan antes de
  comparar, como en RN-18. Esta regla es la misma para `q`, para `assigned_to` y
  para las personas del resumen. Comparar NO cambia los datos guardados: cada
  tarea se muestra con sus propias mayúsculas y marcas.
- **RN-20:** `GET /tasks` devuelve las tareas que cumplen todos los filtros
  enviados. `status` y `priority` se comparan con su valor exacto de la sección 4;
  `assigned_to`, con el nombre completo, y `q`, con cualquier parte del título. Si
  un filtro se repite, cuenta solo el último, también para decidir si es válido.
  Un parámetro que no existe se ignora. Filtrar NO cambia ningún dato.
- **RN-21:** el progreso de una tarea se calcula así, sin cambiar ningún dato:
  - El recuento incluye a todas sus descendientes, pero no a la propia tarea. Las
    horas incluyen las de la tarea y las de todas sus descendientes.
  - Las sumas de horas son exactas en decimal: 0.1 y 0.2 dan 0.3.
  - Si tiene subtareas, el porcentaje es el número de descendientes completadas
    entre el total de descendientes, redondeado a un decimal, con los empates
    hacia arriba: 6.25 da 6.3. Mientras falte alguna por completar, el máximo es
    99.9.
  - Si no tiene subtareas, el porcentaje es 100 si está `completada` y 0 en los
    demás estados.
- **RN-22:** el árbol empieza en la tarea pedida e incluye todas sus
  descendientes, cada una dentro de su padre. No incluye a su padre ni a las
  otras subtareas de este, y cada tarea muestra su `parent_id` real. Una tarea
  sin subtareas lleva `subtasks` igual a `[]`. Ver el árbol NO cambia ningún dato.
- **RN-23:** el resumen cuenta todas las tareas, principales y subtareas, en
  cualquier estado, y suma sus horas de forma exacta, como en RN-21. NO cambia
  ningún dato.
  - Los cuatro estados y el grupo sin asignar aparecen siempre, aunque estén a 0.
  - Cada persona aparece una sola vez, comparada según RN-19, con el nombre
    escrito como en su tarea de `id` más bajo.
  - Las personas van en orden alfabético, sin distinguir mayúsculas ni marcas,
    como en RN-19. La ñ va entre la n y la o, y un espacio, antes que cualquier
    letra (P-23). La posición de otros caracteres, como guiones, apóstrofos y
    cifras, no forma parte del contrato. El grupo sin asignar va al final.
- **RN-24:** el estado `completada` se controla al crear, al mover, al completar y
  al reabrir una tarea. Un cambio que no la cumple se rechaza con 409:
  - Completar una tarea con `PUT` exige que todas sus descendientes, de cualquier
    nivel, estén completadas (P-24). El estado del padre no lo impide.
  - Una tarea que se crea, se mueve o se reabre NO puede quedar sin completar
    dentro de un padre completado (P-25). Se mira solo el padre directo, no las
    demás tareas de su ruta.
  - Si una modificación cambia a la vez el padre y el estado, cuenta el resultado
    final: el padre nuevo y el estado nuevo. Una tarea que queda como principal no
    tiene padre que mirar (P-30).
  - Los datos opcionales que no se envían vuelven a su valor por defecto (RN-09):
    un `PUT` sin `status` sobre una tarea completada la reabre.
  - Los demás cambios no se comprueban: cambiar otros datos sin tocar el padre ni
    el estado, y pasar entre dos estados que no son `completada`. Al mover una
    tarea que estaba completada y sigue estándolo, NO se miran sus descendientes.
  - Completar la última subtarea NO completa a su padre.
  - Si coinciden varios motivos de 409, estos van después del ciclo (RN-17) y del
    máximo de niveles (RN-16) (P-26).
  - Completa a RN-13: un fichero de datos con una tarea completada que tiene
    descendientes sin completar se carga sin cambios.
- **RN-25:** `POST /tasks/{id}/complete` deja en estado `completada` la tarea y
  todas sus descendientes, de cualquier nivel. No cambia ningún otro dato suyo ni
  ninguna otra tarea, tampoco el padre. No importa el estado del padre ni el que
  tuviera la propia tarea: si ella ya estaba completada, se completan igualmente las
  descendientes que falten. Si ya lo estaban todas, nada cambia, tampoco el fichero
  de datos, y la respuesta es la misma. Es la excepción a RN-09, que sigue igual
  para `PUT`.
- **RN-26:** `POST /tasks/{id}/subtasks` crea todas las tareas de la lista como
  subtareas de la tarea de la ruta, o ninguna. Reciben identificadores consecutivos
  en el orden de la lista. Cada una sigue las reglas de crear una tarea (RN-01,
  RN-02, RN-07, RN-16, RN-18 y RN-24), con una diferencia: su `parent_id` se ignora
  siempre, también si no es válido, porque el padre es el de la ruta. Si la
  petición se rechaza, no se consume ningún `id`.
- **RN-27:** `POST /tasks/{id}/duplicate` crea una copia de la tarea y de todas sus
  descendientes, con la misma estructura e identificadores nuevos. Las tareas
  originales no cambian.
  - Todas las copias quedan en estado `pendiente`. Los demás datos se copian igual.
  - La copia cuelga del mismo padre que la original, o es principal si ella lo es.
    Ocupa sus mismos niveles, así que nunca supera el máximo de RN-16.
  - Si ese padre está completado, se rechaza con 409, porque la copia quedaría sin
    completar dentro de él (RN-24).
  - Los identificadores nuevos se dan primero a la copia de la tarea y después nivel
    a nivel; dentro de cada nivel, en el orden de los identificadores de las
    originales, aunque sean de padres distintos.
- **RN-28:** RN-25, RN-26 y RN-27 cambian varias tareas en una sola operación, que se
  hace entera o no cambia nada. Rige también RN-12:
  - Comprobar, guardar y aplicar el cambio DEBE ser una operación indivisible: ningún
    otro cambio se hace entre medias. Si llegan varias peticiones a la vez, no se
    pierde ninguna tarea ni se repite ningún `id`.
  - Se guarda una sola vez, con el resultado completo: el fichero de datos nunca
    contiene una parte del cambio.
  - Si falla el guardado, sea cual sea la causa y aunque falle a mitad de la
    escritura, la API DEBE responder con el error 500 de la sección 5.13, 5.14 o
    5.15. El fichero de datos y las tareas quedan como estaban, y no se consume
    ningún `id`.

## 7. Criterios de aceptación

En los CA que las citan, RN-06, RN-08 y RN-10 se leen como RN-12, RN-13 y RN-14,
que las sustituyen.

Salvo que "Dado" diga otra cosa, se parte del estado vacío, sin tareas, y las
tareas que se mencionan son principales y no tienen subtareas.
"Todos los datos" es este cuerpo: `{"title": "Revisar contrato", "description":
"Leer las cláusulas", "priority": "alta", "effort_hours": 2.5, "status": "en
progreso", "assigned_to": "Ana"}`.
"El guardado falla" es el fallo provocado que describe la sección 8.
"Se reinicia la aplicación" y "arranco la aplicación" también se describen allí.
"Error en `campo`" es un elemento de `detail` con `loc=["body", "campo"]`.
Los cuerpos con `\ud800`, `1e999` o `NaN` se envían como texto JSON literal.
"Errores con el formato de P-10" significa que cada elemento de `detail` tiene
exactamente los campos `type`, `loc` y `msg`.
"Mensaje de P-12" es el que empieza por `No se ha podido cargar <ruta>: `, con la
ruta del fichero de datos.
"Creo una subtarea de P" es enviar `{"title": "S", "parent_id": P}` a
`POST /tasks`. "Muevo la tarea N a P" es enviar `{"title": "T", "parent_id": P}`
a `PUT /tasks/N`.
"Cadena de N niveles" son las tareas 1 a N: la 1 es principal y cada una de las
demás es subtarea de la anterior.
"Árbol de ejemplo" son cinco tareas: la 1 y la 5, principales; la 2 y la 3,
subtareas de la 1; y la 4, subtarea de la 2.
"Error de padre inexistente" es un 422 con el cuerpo exacto de P-13.
"El fichero no cambia" significa que el contenido del fichero de datos es
idéntico, byte a byte, al que tenía antes de la petición o del arranque.
"Filtro con X" es pedir `GET /tasks?X`. Los valores de X se escriben aquí sin
codificar; la prueba los codifica para la URL. "Veo las tareas N y M" significa
que recibo 200 y un array con exactamente esas tareas, en ese orden, iguales,
campo a campo, a las respuestas que recibí al crearlas.
"Tarea de N" es la creada con `{"title": "T", "assigned_to": N}`.
`\t` es un tabulador; `\n`, un salto de línea; `\u0301`, el acento combinable, y
`\u0303`, la tilde combinable: `Pen\u0303a` es "Peña" con la ñ escrita como n y
tilde.
"Lista de ejemplo" son estas ocho tareas, con los demás datos por defecto:

| `id` | `title` | `status` | `priority` | `assigned_to` | `parent_id` |
|------|---------|----------|------------|---------------|-------------|
| 1 | Preparar informe | pendiente | alta | Ana | `null` |
| 2 | Informe anual | pendiente | alta | Ana | 1 |
| 3 | Revisión | en progreso | baja | Ana María | `null` |
| 4 | Comprar material | en revisión | bloqueante | `null` | 3 |
| 5 | Preparar informe final | completada | alta | ANA | `null` |
| 6 | Enviar informe | pendiente | alta | Luis | `null` |
| 7 | Informe de gastos | pendiente | media | Ana | `null` |
| 8 | Archivar | pendiente | alta | Ana | `null` |

"Trabajo de ejemplo" son estas seis tareas, con `title="T"` y los demás datos por
defecto. Se cargan desde el fichero de datos, con `ultimo_id=6`, porque la API ya no
permite crearlas: la 4 está sin completar dentro de la 2, completada (RN-24).

| `id` | `status` | `effort_hours` | `parent_id` |
|------|----------|----------------|-------------|
| 1 | pendiente | 2 | `null` |
| 2 | completada | 3 | 1 |
| 3 | en progreso | 1.5 | 1 |
| 4 | en revisión | 0.5 | 2 |
| 5 | pendiente | 1 | 4 |
| 6 | completada | 8 | `null` |

"Datos anteriores" significa que el fichero de datos contiene estas cinco tareas,
con `title="T"`, los demás datos por defecto y `ultimo_id=5`, y que arranco la
aplicación. No cumplen RN-24, porque la 2 está sin completar dentro de la 1:

| `id` | `status` | `parent_id` |
|------|----------|-------------|
| 1 | completada | `null` |
| 2 | pendiente | 1 |
| 3 | completada | 2 |
| 4 | completada | `null` |
| 5 | pendiente | `null` |

"Rama de ejemplo" son cuatro tareas, con los demás datos por defecto: la 1, "A",
principal; la 2, "B", subtarea de la 1; la 3, "C", subtarea de la 2; y la 4, "D",
subtarea de la 1.
"Completo todo en N" es pedir `POST /tasks/N/complete`. "Duplico la tarea N" es
pedir `POST /tasks/N/duplicate`. "Envío a N la lista L" es enviar el array L a
`POST /tasks/N/subtasks`.
"Cadena completada de N niveles" es una cadena de N niveles con todas sus tareas en
estado `completada`.
"Nada cambia" significa que el fichero no cambia y que `GET /tasks` responde lo
mismo que antes de la petición.
"El guardado admite N bytes más" es el fallo provocado de la sección 8 con el
límite en el tamaño actual del fichero de datos más N bytes.

### Alta

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-01 | `POST /tasks` · RN-01 · P-01 · HU-01-C1 · HU-11-C2 | no hay tareas | envío `{"title": "Preparar informe"}` | el cuerpo de la respuesta tiene `title="Preparar informe"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"`, `assigned_to=null` y `parent_id=null` |
| CA-02 | `POST /tasks` · RN-12 · P-01 · P-08 · HU-01-C1 · HU-11-C2 | no hay tareas | envío `{"title": "Preparar informe"}` | el fichero de datos tiene solo las claves `ultimo_id`, con valor 1, y `tareas`, cuyo array contiene una sola tarea: `id=1`, `title="Preparar informe"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"`, `assigned_to=null` y `parent_id=null` |
| CA-03 | `POST /tasks` · HU-01-C2 · HU-11-C2 | no hay tareas | envío todos los datos | el cuerpo de la respuesta tiene esos mismos seis valores y `parent_id=null` |
| CA-04 | `POST /tasks` · HU-01-C3 · HU-11-C2 | no hay tareas | envío `{"title": "Preparar informe"}` | recibo 201 y el cuerpo tiene exactamente los campos `id`, `title`, `description`, `priority`, `effort_hours`, `status`, `assigned_to` y `parent_id`, con `id=1` |
| CA-05 | `POST /tasks` · RN-02 · HU-01-C4 | no hay tareas | creo dos tareas seguidas | la primera recibe `id=1` y la segunda `id=2` |
| CA-06 | `POST /tasks` · RN-01 · HU-01-C5 | no hay tareas | envío `{"description": "Sin título"}` | recibo 422 |
| CA-07 | `POST /tasks` · RN-04 · RN-12 · P-08 · HU-01-C5 · HU-11-C2 | existe la tarea 1, con `title="A"` | envío `{"description": "Sin título"}` | el fichero de datos sigue teniendo `ultimo_id=1` y su array `tareas` sigue conteniendo solo la tarea 1, sin cambios, con sus ocho campos y `parent_id=null` |
| CA-08 | `POST /tasks` · RN-02 · HU-01-C4 | existe la tarea 1 y después se ha rechazado una petición sin `title` | envío `{"title": "B"}` | la nueva tarea recibe `id=2` |
| CA-15 | `POST /tasks` · RN-12 · P-08 · HU-01-C2 · HU-11-C2 | existe la tarea 1, con `title="A"` | envío todos los datos | el fichero de datos tiene `ultimo_id=2` y su array `tareas` contiene exactamente las tareas 1 y 2, las dos con `parent_id=null`, y la segunda tiene los seis valores enviados |
| CA-16 | `POST /tasks` · RN-05 · P-06 · HU-01-C6 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-17 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` | el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-18 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2, y ha fallado el guardado al enviar `{"title": "C"}` | pido `GET /tasks` | recibo 200 y un array con exactamente las tareas 1 y 2, sin cambios |
| CA-19 | `POST /tasks` · RN-05 · P-02 · HU-01-C6 | existen las tareas 1 y 2, y ha fallado el guardado al enviar `{"title": "C"}` | pido `GET /tasks/3` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-20 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2, ha fallado el guardado al enviar `{"title": "C"}` y el guardado ya no falla | envío `{"title": "D"}` | recibo 201 y la nueva tarea tiene `id=3` |
| CA-104 | `POST /tasks` · RN-05 · HU-01-C6 | no hay tareas, no existe el fichero de datos y el guardado falla | envío `{"title": "A"}` | recibo 500 y el fichero de datos sigue sin existir |
| CA-121 | `POST /tasks` · RN-15 · HU-11-C1 | existe la tarea 1 | envío `{"title": "B", "parent_id": 1}` | recibo 201 con `id=2`, `title="B"` y `parent_id=1` |
| CA-122 | `POST /tasks` · RN-12 · HU-11-C1 | existe la tarea 1 | creo una subtarea de 1 | en el fichero de datos, la tarea 2 tiene `parent_id=1` y la 1, `parent_id=null` |
| CA-123 | `POST /tasks` · RN-15 · HU-11-C1 | existe la tarea 1 y he creado una subtarea de 1, que ha recibido `parent_id=1` | pido `GET /tasks/1` | recibo 200 con la tarea 1, igual, campo a campo, a la respuesta que recibí al crearla |
| CA-124 | `POST /tasks` · HU-11-C2 | no hay tareas | envío `{"title": "A", "parent_id": null}` | recibo 201 con `parent_id=null` |
| CA-125 | `POST /tasks` · RN-15 · P-13 · HU-11-C3 | existe solo la tarea 1 | creo una subtarea de 999 | recibo el error de padre inexistente |
| CA-126 | `POST /tasks` · RN-04 · RN-15 · HU-11-C3 | existe solo la tarea 1 | creo una subtarea de 999 | recibo 422 y el fichero no cambia |
| CA-127 | `POST /tasks` · RN-02 · RN-15 · HU-11-C3 | existe solo la tarea 1 y se ha rechazado con 422 crear una subtarea de 999 | envío `{"title": "B"}` | recibo 201 con `id=2` |
| CA-128 | `POST /tasks` · RN-15 · P-13 · HU-11-C3 | no hay tareas | creo una subtarea de 1, el `id` que recibiría la propia tarea | recibo el error de padre inexistente |
| CA-129 | `POST /tasks` · RN-16 · HU-11-C4 | una cadena de 9 niveles | creo una subtarea de 9 | recibo 201 con `id=10` y `parent_id=9` |
| CA-130 | `POST /tasks` · RN-16 · P-15 · HU-11-C4 | una cadena de 10 niveles | creo una subtarea de 10 | recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}` |
| CA-131 | `POST /tasks` · RN-04 · RN-16 · HU-11-C4 | una cadena de 10 niveles | creo una subtarea de 10 | recibo 409 y el fichero no cambia |
| CA-132 | `POST /tasks` · RN-02 · RN-16 · HU-11-C4 | una cadena de 10 niveles y se ha rechazado con 409 crear una subtarea de 10 | envío `{"title": "B"}` | recibo 201 con `id=11` |

### Validación

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-21 | `POST /tasks` · HU-04-C1 | — | envío `{"title": "A", "priority": P}`, con P = `baja`, `media`, `alta` y `bloqueante` | en cada caso recibo 201 con `priority=P` |
| CA-22 | `POST /tasks` · RN-07 · HU-04-C1 · HU-04-C5 | — | envío `{"title": "A", "priority": "urgente"}` | recibo 422 con un error en `priority` |
| CA-23 | `POST /tasks` · HU-04-C2 | — | envío `{"title": "A", "status": S}`, con S = `pendiente`, `en progreso`, `en revisión` y `completada` | en cada caso recibo 201 con `status=S` |
| CA-24 | `POST /tasks` · RN-07 · HU-04-C2 · HU-04-C5 | — | envío `{"title": "A", "status": "cancelada"}` | recibo 422 con un error en `status` |
| CA-25 | `POST /tasks` · HU-04-C3 | — | envío `{"title": "A", "effort_hours": H}`, con H = `1.5` y `0` | en cada caso recibo 201 con `effort_hours=H` |
| CA-26 | `POST /tasks` · RN-07 · HU-04-C3 · HU-04-C5 | — | envío `{"title": "A", "effort_hours": -1}` | recibo 422 con un error en `effort_hours` |
| CA-27 | `POST /tasks` · RN-07 · HU-04-C4 · HU-04-C5 | — | envío, uno cada vez: `{"title": "A", "effort_hours": "muchas"}`, `{"title": 123}` y `{"title": "A", "description": null}` | en cada caso recibo 422 con un error en el campo incorrecto: `effort_hours`, `title` y `description` |
| CA-28 | `POST /tasks` · RN-07 · P-11 · HU-04-C4 | — | envío `{"title": "A", "effort_hours": H}`, con H = `true` y `false` | en cada caso recibo 422 con un error en `effort_hours` |
| CA-29 | `POST /tasks` · RN-04 · HU-04-C5 | existe la tarea 1 y se ha rechazado `{"title": "B", "priority": "urgente"}` con 422 | pido `GET /tasks` | recibo 200 y un array solo con la tarea 1, sin cambios |
| CA-30 | `POST /tasks` · RN-07 · HU-04-C6 | — | envío `{"title": T}`, con T = `""` y `"   "` | en cada caso recibo 422 con un error en `title` |
| CA-31 | `POST /tasks` · RN-02 · HU-04-C7 | no hay tareas | envío `{"id": 50, "title": "A"}` | recibo 201 con `id=1` |
| CA-32 | `POST /tasks` · RN-07 · HU-04-C8 | — | envío una tarea válida en la que `title`, `description` o `assigned_to`, uno cada vez, vale `"\ud800"` | en cada caso recibo 422 con un error en ese campo |
| CA-33 | `POST /tasks` · RN-07 · HU-04-C9 | — | envío `{"title": "A", "effort_hours": H}`, con H = `1e999`, `NaN` y un número JSON de 400 cifras, todas 9 | en cada caso recibo 422 con un error en `effort_hours` |
| CA-34 | `POST /tasks` · RN-07 · P-10 · HU-04-C10 | — | envío `{"description": "\ud800"}` | recibo 422 en JSON, con un error en `title` y otro en `description` |
| CA-35 | `POST /tasks` · RN-07 · P-10 · HU-04-C10 | — | envío `{"title": "   ", "priority": "urgente", "effort_hours": 1e999}` | recibo 422 en JSON, con errores en `title`, `priority` y `effort_hours` |
| CA-36 | `POST /tasks` · P-10 · HU-04-C10 | — | envío `{"title": "A", "priority": "urgente"}` | recibo 422 y cada elemento de `detail` tiene exactamente los campos `type`, `loc` y `msg` |
| CA-85 | `POST /tasks` · P-11 · HU-04-C11 | — | envío `{"title": "A", "effort_hours": H}`, con H = `"2.5"`, `"8"` y `"0"` | en cada caso recibo 201 y `effort_hours` es un número JSON, no un texto: `2.5`, `8` y `0` |
| CA-86 | `POST /tasks` · RN-07 · P-11 · HU-04-C11 | — | envío `{"title": "A", "effort_hours": H}`, con H = `""`, `"2,5"`, `"-1"`, `"NaN"`, `"1e999"`, `"1e3"`, `" 2.5 "`, `"1_000"` y un texto de 400 nueves, cuyo valor no es finito | en cada caso recibo 422 con un error en `effort_hours` |
| CA-90 | `POST /tasks` · P-10 · HU-04-C10 | — | envío como cuerpo, con `Content-Type: application/json`, el texto `{"title": ` y el texto `[]`, uno cada vez | en cada caso recibo 422 en JSON y cada elemento de `detail` tiene exactamente los campos `type`, `loc` y `msg`, con un `loc` que empieza por `"body"` |
| CA-94 | `POST /tasks` · HU-04-C10 | — | envío, con `Content-Type: application/json`, el cuerpo `{"title": "X"}` con el byte `0xFF` en lugar de la X | recibo 400 con `{"detail": "There was an error parsing the body"}` |
| CA-95 | `POST /tasks` · P-10 · HU-04-C10 | — | envío, uno cada vez: una petición sin cuerpo y el cuerpo `{"title": "A"}` con `Content-Type: text/plain` | en cada caso recibo 422 en JSON, con errores con el formato de P-10 y un `loc` que empieza por `"body"` |
| CA-96 | `POST /tasks` · RN-12 · HU-04-C7 · HU-11-C2 | no hay tareas | envío `{"title": "A", "color": "rojo"}` | recibo 201 y la tarea guardada en el fichero de datos tiene exactamente los ocho campos de `Task` |
| CA-97 | `POST /tasks` · RN-18 · HU-01-C2 · HU-16-C11 | — | envío `{"title": " A ", "description": " B ", "assigned_to": " Ana "}` | recibo 201 con `title=" A "` y `description=" B "`, con sus espacios, y `assigned_to="Ana"`, sin ellos |
| CA-98 | `POST /tasks` · RN-07 · HU-04-C6 | — | envío `{"title": "\t\n"}` (tabulador y salto de línea) | recibo 422 con un error en `title` |
| CA-99 | `POST /tasks` · RN-07 · HU-04-C4 | — | envío `{"title": "A"}` y además, uno cada vez: `"priority": null`, `"status": null`, `"effort_hours": null` y `"assigned_to": 123` | en cada caso recibo 422 con un error en ese campo |
| CA-100 | `POST /tasks` · RN-07 · P-11 · HU-04-C11 | — | envío `{"title": "A", "effort_hours": H}`, con H = `"5."`, `".5"`, `"+1"`, `"2.5\n"` (con salto de línea final) y `"٢"` (cifra que no está entre 0 y 9) | en cada caso recibo 422 con un error en `effort_hours` |
| CA-101 | `POST /tasks` · RN-06 · P-11 · HU-04-C11 | no hay tareas | envío `{"title": "A", "effort_hours": "2.5"}` | recibo 201 y en el fichero de datos `effort_hours` es el número JSON `2.5`, no un texto |
| CA-102 | `POST /tasks` · P-10 · HU-04-C5 | — | envío `{"title": "A", "priority": "valor-recibido-123"}` | recibo 422 y el cuerpo de la respuesta no contiene el texto `valor-recibido-123` |
| CA-103 | `GET /tasks/{id}` · P-10 · HU-02-C4 | — | pido `GET /tasks/abc` | recibo 422 en JSON, con errores con el formato de P-10 y `loc=["path", "id"]` |
| CA-133 | `POST /tasks` · RN-07 · HU-11-C3 | existe la tarea 1 | envío `{"title": "B", "parent_id": V}`, con V = `"1"`, `1.5`, `1.0`, `true`, `0` y `-1` | en cada caso recibo 422 con un error en `parent_id` |
| CA-134 | `POST /tasks` · RN-07 · RN-15 · P-17 · HU-11-C3 | no hay tareas | envío `{"title": "A", "priority": "urgente", "parent_id": 999}` | recibo 422 con un error en `priority` y ninguno en `parent_id` |

### Nombres de persona

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-206 | `POST /tasks` · RN-18 · HU-16-C11 | — | envío `{"title": "A", "assigned_to": N}`, con N = `"\t Ana \n"`, `" Ana María "` y `" José  Luis "` (con dos espacios interiores) | en cada caso recibo 201 con `assigned_to` igual a `"Ana"`, `"Ana María"` y `"José  Luis"` (con los dos espacios interiores) |
| CA-207 | `POST /tasks` · RN-18 · P-01 · HU-16-C11 | — | envío `{"title": "A", "assigned_to": N}`, con N = `""`, `"   "` y `"\t\n"` | en cada caso recibo 201 con `assigned_to=null` |
| CA-208 | `POST /tasks` · RN-12 · RN-18 · HU-16-C11 | no hay tareas | envío `{"title": "A", "assigned_to": " Ana "}` y después `{"title": "B", "assigned_to": "   "}` | en el fichero de datos, la tarea 1 tiene `assigned_to="Ana"` y la 2, `assigned_to=null` |
| CA-209 | `PUT /tasks/{id}` · RN-18 · HU-16-C11 | existe la tarea 1, con todos los datos | envío a `PUT /tasks/1` `{"title": " A ", "description": " B ", "assigned_to": N}`, con N = `" Luis "`, `" Ana María "`, `""`, `"   "` y `"\t\n"` | en cada caso recibo 200 con `title=" A "`, `description=" B "` y `assigned_to` igual a `"Luis"`, `"Ana María"`, `null`, `null` y `null` |
| CA-210 | `PUT /tasks/{id}` · RN-12 · RN-18 · HU-16-C11 | existe la tarea 1, con todos los datos | envío a `PUT /tasks/1` `{"title": "A", "assigned_to": N}`, con N = `" Luis "` y `"   "` | en cada caso, en el fichero de datos la tarea 1 tiene `assigned_to` igual a `"Luis"` y `null` |
| CA-211 | Arranque · RN-13 · RN-18 · HU-16-C12 | el fichero de datos contiene la tarea 1, con `title=" A "` y `assigned_to=" Ana "`; la 2, con `assigned_to=""`; la 3, con `assigned_to="   "`; y la 4, con `assigned_to="\tLuis\n"`; arranco la aplicación | pido `GET /tasks` | recibo 200 y las cuatro tareas, con `assigned_to` igual a `"Ana"`, `null`, `null` y `"Luis"`; la 1 conserva `title=" A "` |
| CA-212 | Arranque · RN-13 · RN-18 · HU-16-C12 | el fichero de datos de CA-211 | arranco la aplicación y pido `GET /tasks` | recibo 200 y el fichero no cambia |
| CA-213 | Arranque · RN-12 · RN-18 · HU-16-C12 | el fichero de datos de CA-211; arranco la aplicación | envío `{"title": "B"}` a `POST /tasks` | recibo 201 y en el fichero de datos las tareas 1 a 4 tienen `assigned_to` igual a `"Ana"`, `null`, `null` y `"Luis"` |

### Persistencia

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-37 | Arranque · RN-08 · P-07 · HU-05-C1 | he creado la tarea 1, con `title="Preparar informe"`, y la 2, con todos los datos, y se reinicia la aplicación | pido `GET /tasks` | recibo 200 y un array con las dos tareas, iguales, campo a campo, a las respuestas que recibí al crearlas |
| CA-38 | Arranque · RN-08 · HU-05-C2 | existen las tareas 1 y 2 y se reinicia la aplicación | envío `{"title": "C"}` a `POST /tasks` | recibo 201 con `id=3` |
| CA-39 | Arranque · RN-08 · HU-05-C3 | no existe el fichero de datos y arranco la aplicación | pido `GET /tasks` | recibo 200 y `[]` |
| CA-40 | Arranque · RN-08 · HU-05-C3 | no existe el fichero de datos y arranco la aplicación | envío `{"title": "A"}` a `POST /tasks` | recibo 201 con `id=1` |
| CA-41 | Arranque · RN-08 · P-12 · HU-05-C4 | el fichero de datos contiene el texto `{"tareas": [` | arranco la aplicación | el arranque falla con un mensaje que empieza por `No se ha podido cargar <ruta>: `, con la ruta del fichero |
| CA-42 | Arranque · RN-08 · HU-05-C4 | el fichero de datos contiene el texto `{"tareas": [` y el arranque ha fallado | leo el fichero de datos | su contenido es idéntico, byte a byte, al que tenía |
| CA-43 | `storage.cargar()` · RN-08 · P-12 · HU-05-C4 | el fichero de datos contiene el texto `{"tareas": [` | llamo a `storage.cargar()` | lanza una excepción cuyo texto empieza por `No se ha podido cargar <ruta>: `, con la ruta del fichero, y sigue con el motivo, que no está vacío |
| CA-44 | Arranque · RN-08 · P-12 · HU-05-C5 | el fichero de datos contiene la tarea 1, válida, y la 2, con `effort_hours` igual a `Infinity` | arranco la aplicación | el arranque falla con un mensaje que empieza por `No se ha podido cargar <ruta>: `, con la ruta del fichero |
| CA-45 | Arranque · RN-08 · HU-05-C5 | el fichero de CA-44 y el arranque ha fallado | leo el fichero de datos | su contenido es idéntico, byte a byte, al que tenía |
| CA-46 | `storage.cargar()` · RN-08 · P-12 · HU-05-C5 | el fichero de CA-44 | llamo a `storage.cargar()` | lanza una excepción cuyo texto empieza por `No se ha podido cargar <ruta>: `, con la ruta del fichero, y contiene `effort_hours` |
| CA-47 | Arranque · RN-08 · P-08 · HU-05-C4 | el fichero de datos contiene, uno cada vez: `[]`, `{}`, `{"ultimo_id": "x", "tareas": []}`, `{"tareas": [{"id": 1, "title": "A"}, {"id": 1, "title": "B"}]}`, `{"tareas": [{"id": "1", "title": "A"}]}` y `{"tareas": [{"id": 0, "title": "A"}]}` | arranco la aplicación | en cada caso el arranque falla |
| CA-48 | Arranque · RN-13 · P-08 · HU-05-C1 · HU-13-C2 | el fichero de datos tiene el formato del sprint 1: `tareas` como única clave, con la tarea 1, `title="A"` y valores por defecto, la 2, con todos los datos, y la 3, que solo tiene `id` y `title="C"`; arranco la aplicación | pido `GET /tasks` | recibo 200 y un array con las tres tareas: la 1 y la 2, con todos sus datos, y la 3, con `title="C"` y los valores por defecto; las tres, con `parent_id=null` |
| CA-49 | Arranque · RN-08 · P-08 · HU-07-C5 | el fichero de datos tiene el formato del sprint 1, con las tareas 1 y 4; arranco la aplicación | envío `{"title": "C"}` a `POST /tasks` | recibo 201 con `id=5` |
| CA-88 | Arranque · RN-08 · P-11 · HU-04-C11 · HU-05-C1 | el fichero de datos contiene la tarea 1, válida, con `effort_hours` igual al texto `"2.5"`; arranco la aplicación | pido `GET /tasks/1` | recibo 200 y `effort_hours` es el número JSON `2.5`, no un texto |
| CA-89 | Arranque · RN-08 · P-08 · HU-07-C5 | el fichero de datos tiene `ultimo_id=1` y las tareas 1 y 4; arranco la aplicación | envío `{"title": "C"}` a `POST /tasks` | recibo 201 con `id=5` |
| CA-105 | Arranque · RN-08 · P-03 · HU-03-C1 · HU-05-C1 | el array `tareas` del fichero de datos contiene las tareas 3, 1 y 2, en ese orden; arranco la aplicación | pido `GET /tasks` | recibo 200 y las tareas 1, 2 y 3, en ese orden |
| CA-106 | Arranque · RN-08 · P-12 · HU-05-C4 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "X"}]}` con el byte `0xFF` en lugar de la X | arranco la aplicación | el arranque falla con el mensaje de P-12 |
| CA-107 | Arranque · RN-08 · P-12 · HU-05-C4 | la ruta del fichero de datos es una carpeta, así que no se puede leer | arranco la aplicación | el arranque falla con el mensaje de P-12 |
| CA-108 | Arranque · RN-08 · P-08 · P-12 · HU-05-C4 | el fichero de datos contiene `{"ultimo_id": U, "tareas": []}`, con U = `-1`, `1.5`, `true` y `null`, uno cada vez | arranco la aplicación | en cada caso el arranque falla con el mensaje de P-12 |
| CA-109 | Arranque · RN-08 · P-12 · HU-05-C4 | el fichero de datos contiene, uno cada vez: `{"tareas": {}}`, `{"tareas": [1]}`, `{"tareas": [{"title": "A"}]}` y `{"tareas": [{"id": true, "title": "A"}]}` | arranco la aplicación | en cada caso el arranque falla con el mensaje de P-12 |
| CA-110 | Arranque · RN-08 · P-12 · HU-05-C5 | el fichero de datos contiene una sola tarea, una cada vez: `{"id": 1}`, `{"id": 1, "title": "   "}`, `{"id": 1, "title": "A", "priority": "urgente"}`, `{"id": 1, "title": "A", "status": "cancelada"}`, `{"id": 1, "title": "A", "effort_hours": -1}` y `{"id": 1, "title": "A", "description": "\ud800"}` | arranco la aplicación | en cada caso el arranque falla con el mensaje de P-12, que nombra el campo incorrecto: `title`, `title`, `priority`, `status`, `effort_hours` y `description` |
| CA-111 | Arranque · RN-08 · HU-05-C3 | no existe el fichero de datos | arranco la aplicación y pido `GET /tasks` | el fichero de datos sigue sin existir |
| CA-112 | Arranque · RN-13 · HU-05-C1 · HU-13-C2 | el fichero de datos tiene el formato del sprint 1, con la tarea 1, válida | arranco la aplicación y pido `GET /tasks` | recibo 200 con la tarea 1, con `parent_id=null`, y el contenido del fichero de datos es idéntico, byte a byte, al que tenía |
| CA-113 | Arranque · RN-08 · RN-10 · P-08 · HU-07-C5 | el fichero de datos contiene `{"ultimo_id": 3, "tareas": []}`; arranco la aplicación | envío `{"title": "D"}` a `POST /tasks` | recibo 201 con `id=4` |
| CA-114 | Arranque · RN-12 · RN-13 · HU-04-C7 · HU-05-C1 · HU-13-C2 | el fichero de datos contiene la tarea 1, válida, con el campo desconocido `"color": "rojo"`; arranco la aplicación | envío `{"title": "B"}` a `POST /tasks` | recibo 201 y en el fichero de datos la tarea 1 tiene exactamente los ocho campos de `Task`, con `parent_id=null` |
| CA-115 | `storage.cargar()` · RN-13 · HU-05-C1 · HU-13-C2 | con la aplicación arrancada existe la tarea 1, con `title="A"`; después sustituyo el fichero de datos por otro que solo contiene la tarea 7, con `title="G"`, y llamo a `storage.cargar()` | pido `GET /tasks` | recibo 200 y un array solo con la tarea 7, con `parent_id=null` |
| CA-116 | Importación · RN-08 · HU-05-C4 | una carpeta temporal con un `db/tareas.json` que contiene el texto `{"tareas": [` | importo `app.main` en un proceso nuevo, como describe la sección 8 | el proceso termina sin error y el contenido del fichero es idéntico, byte a byte, al que tenía |
| CA-135 | Arranque · RN-12 · RN-13 · HU-13-C1 | una cadena de 3 niveles y se reinicia la aplicación | pido `GET /tasks` | recibo 200 y las tareas 1, 2 y 3, con `parent_id` igual a `null`, 1 y 2 |
| CA-136 | Arranque · RN-13 · HU-13-C2 | el fichero de datos tiene el formato del sprint 2: `ultimo_id=2` y las tareas 1, con `title="A"` y valores por defecto, y 2, con todos los datos, las dos sin `parent_id`; arranco la aplicación | pido `GET /tasks` | recibo 200 y las tareas 1 y 2, con todos los datos del fichero y `parent_id=null` |
| CA-137 | Arranque · RN-13 · P-12 · P-19 · HU-13-C3 · HU-13-C6 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A", "parent_id": 999}]}` | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea 1 tiene un padre que no existe` |
| CA-138 | Arranque · RN-13 · P-12 · P-19 · HU-13-C4 · HU-13-C6 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A", "parent_id": 2}, {"id": 2, "title": "B", "parent_id": 1}]}` | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea <id> forma parte de un ciclo`, con `<id>` igual a 1 o a 2 |
| CA-139 | Arranque · RN-13 · P-12 · P-19 · HU-13-C4 · HU-13-C6 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A", "parent_id": 1}]}` | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea 1 forma parte de un ciclo` |
| CA-140 | Arranque · RN-13 · RN-16 · P-12 · P-19 · HU-13-C5 · HU-13-C6 | el fichero de datos contiene una cadena de 11 niveles | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea 11 supera el máximo de 10 niveles` |
| CA-141 | Arranque · RN-13 · HU-13-C6 | los ficheros de CA-137, CA-138 y CA-140, uno cada vez, y el arranque ha fallado | leo el fichero de datos | en cada caso el fichero no cambia |
| CA-142 | Arranque · RN-13 · RN-16 · HU-13-C5 | el fichero de datos contiene una cadena de 10 niveles; arranco la aplicación | pido `GET /tasks` | recibo 200 y las diez tareas, cada una con el `parent_id` del fichero |
| CA-143 | Arranque · RN-13 · HU-13-C1 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A", "parent_id": 2}, {"id": 2, "title": "B"}]}`; arranco la aplicación | pido `GET /tasks` | recibo 200 y las tareas 1 y 2, en ese orden, con `parent_id` igual a 2 y a `null` |
| CA-144 | Arranque · RN-13 · P-12 · HU-05-C5 · HU-13-C6 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A"}, {"id": 2, "title": "B", "parent_id": V}]}`, con V = `"1"`, `0` y `true`, uno cada vez | arranco la aplicación | en cada caso el arranque falla con el mensaje de P-12, que nombra `parent_id` en el motivo |
| CA-201 | Arranque · RN-13 · P-12 · P-19 · HU-13-C4 · HU-13-C6 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A", "parent_id": 2}, {"id": 2, "title": "B", "parent_id": 3}, {"id": 3, "title": "C", "parent_id": 2}]}` | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea <id> forma parte de un ciclo`, con `<id>` igual a 2 o a 3 |
| CA-203 | Arranque · RN-13 · P-12 · P-19 · HU-13-C6 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A", "parent_id": 2}, {"id": 2, "title": "B", "parent_id": 1}, {"id": 3, "title": "C", "parent_id": 999}]}` | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea 3 tiene un padre que no existe`, no el del ciclo |
| CA-204 | Arranque · RN-13 · P-12 · P-19 · HU-13-C6 | el fichero de datos contiene una cadena de 11 niveles y, después, la tarea 12, con `parent_id=999` | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea 12 tiene un padre que no existe`, no el del máximo de niveles |
| CA-205 | Arranque · RN-13 · P-12 · P-19 · HU-13-C6 | el fichero de datos contiene una cadena de 11 niveles y, después, las tareas 12, con `parent_id=13`, y 13, con `parent_id=12` | arranco la aplicación | el arranque falla con el mensaje de P-12 y el motivo `parent_id: la tarea <id> forma parte de un ciclo`, con `<id>` igual a 12 o a 13, no el del máximo de niveles |

### Modificación

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-50 | `PUT /tasks/{id}` · RN-09 · HU-06-C1 · HU-11-C2 | existe la tarea 1, con todos los datos | envío a `PUT /tasks/1` todos los datos, con `status="completada"` | recibo 200 con `id=1`, los seis valores enviados y `parent_id=null` |
| CA-51 | `PUT /tasks/{id}` · RN-09 · HU-06-C1 · HU-11-C2 | existe la tarea 1, con todos los datos, y la he modificado con `status="completada"` | pido `GET /tasks/1` | recibo 200 con `id=1`, los seis valores de la modificación y `parent_id=null` |
| CA-52 | `PUT /tasks/{id}` · RN-09 · HU-06-C2 · HU-11-C2 | existe la tarea 1, creada con `{"title": "A"}` | envío todos los datos a `PUT /tasks/1` | recibo 200 con `id=1`, los seis valores enviados y `parent_id=null` |
| CA-53 | `PUT /tasks/{id}` · RN-09 · P-03 · HU-06-C3 · HU-11-C2 | existen las tareas 1, 2 y 3 y he modificado la 2 con todos los datos | pido `GET /tasks` | recibo 200 y las tareas 1, 2 y 3 en ese orden; la 1 y la 3, sin cambios, y la 2, con los seis valores enviados y `parent_id=null` |
| CA-54 | `PUT /tasks/{id}` · P-02 · HU-06-C4 | existe solo la tarea 1 | envío `{"title": "B"}` a `PUT /tasks/999` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-55 | `PUT /tasks/{id}` · RN-09 · HU-06-C4 | existe solo la tarea 1 y he enviado `{"title": "B"}` a `PUT /tasks/999` | pido `GET /tasks` | recibo 200 y un array solo con la tarea 1, sin cambios |
| CA-56 | `PUT /tasks/{id}` · RN-07 · HU-06-C5 | existe la tarea 1 | envío a `PUT /tasks/1`, uno cada vez: `{"description": "Sin título"}`, `{"title": "   "}`, `{"title": "B", "priority": "urgente"}`, `{"title": "B", "status": "cancelada"}` y `{"title": "B", "effort_hours": -1}` | en cada caso recibo 422 con un error en el campo incorrecto: `title`, `title`, `priority`, `status` y `effort_hours` |
| CA-57 | `PUT /tasks/{id}` · RN-04 · HU-06-C5 | existe la tarea 1 y se ha rechazado con 422 su modificación con `{"title": "B", "priority": "urgente"}` | pido `GET /tasks/1` | recibo 200 con los datos que tenía al crearla |
| CA-58 | `PUT /tasks/{id}` · RN-12 · RN-13 · HU-06-C6 · HU-11-C2 | existe la tarea 1, creada con `{"title": "A"}`; la he modificado con todos los datos y se reinicia la aplicación | pido `GET /tasks/1` | recibo 200 con `id=1`, los seis valores de la modificación y `parent_id=null` |
| CA-59 | `PUT /tasks/{id}` · RN-09 · HU-06-C7 · HU-11-C2 | existe la tarea 1, con todos los datos | envío `{"title": "B"}` a `PUT /tasks/1` | recibo 200 con `title="B"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"`, `assigned_to=null` y `parent_id=null` |
| CA-60 | `PUT /tasks/{id}` · RN-09 · HU-06-C8 · HU-11-C2 | existe solo la tarea 1 y he enviado `{"id": 50, "title": "B"}` a `PUT /tasks/1`, con respuesta 200 | pido `GET /tasks` | recibo 200 y un array con una sola tarea, con `id=1`, `title="B"` y los valores por defecto, incluido `parent_id=null` |
| CA-61 | `PUT /tasks/{id}` · RN-11 · P-09 · HU-06-C9 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` a `PUT /tasks/1` | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-62 | `PUT /tasks/{id}` · RN-11 · HU-06-C9 | existen las tareas 1 y 2 y ha fallado el guardado al enviar `{"title": "C"}` a `PUT /tasks/1` | pido `GET /tasks/1` | recibo 200 con los datos que tenía antes de la modificación |
| CA-63 | `PUT /tasks/{id}` · RN-11 · HU-06-C9 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` a `PUT /tasks/1` | el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-87 | `PUT /tasks/{id}` · RN-07 · P-11 · HU-04-C11 · HU-06-C5 | existe la tarea 1 | envío `{"title": "B", "effort_hours": "2.5"}` a `PUT /tasks/1` | recibo 200 y `effort_hours` es el número JSON `2.5`, no un texto |
| CA-91 | `PUT /tasks/{id}` · HU-02-C4 | — | envío `{"title": "B"}` a `PUT /tasks/abc` | recibo 422 |
| CA-92 | `PUT /tasks/{id}` · RN-07 · HU-06-C5 | existe solo la tarea 1 | envío `{"title": "B", "priority": "urgente"}` a `PUT /tasks/999` | recibo 422 con un error en `priority`, no 404 |
| CA-117 | `PUT /tasks/{id}` · HU-04-C10 · HU-06-C5 | existe la tarea 1 | envío a `PUT /tasks/1`, con `Content-Type: application/json`, el cuerpo `{"title": "X"}` con el byte `0xFF` en lugar de la X | recibo 400 con `{"detail": "There was an error parsing the body"}` |
| CA-118 | `PUT /tasks/{id}` · P-10 · HU-04-C10 · HU-06-C5 | existe la tarea 1 | envío a `PUT /tasks/1`, uno cada vez: el texto `{"title": ` y el texto `[]`, con `Content-Type: application/json`, una petición sin cuerpo y el cuerpo `{"title": "A"}` con `Content-Type: text/plain` | en cada caso recibo 422 en JSON, con errores con el formato de P-10 y un `loc` que empieza por `"body"` |
| CA-119 | `PUT /tasks/{id}` · RN-04 · HU-06-C4 · HU-06-C5 | existe solo la tarea 1 | envío, uno cada vez: `{"title": "B", "priority": "urgente"}` a `PUT /tasks/1` (422) y `{"title": "B"}` a `PUT /tasks/999` (404) | en cada caso el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-145 | `PUT /tasks/{id}` · RN-15 · HU-12-C1 | existen las tareas 1 y 2, y la 3 es subtarea de la 1 | muevo la tarea 3 a 2 | recibo 200 con `id=3`, `title="T"` y `parent_id=2` |
| CA-146 | `PUT /tasks/{id}` · RN-15 · HU-12-C1 · HU-12-C2 | existen las tareas 1 y 2, la 3 es subtarea de la 1 y la 4, de la 3; he movido la 3 a 2 | pido `GET /tasks` | recibo 200 y las cuatro tareas: la 3, con `parent_id=2`, y la 1, la 2 y la 4, iguales, campo a campo, a las respuestas que recibí al crearlas |
| CA-147 | `PUT /tasks/{id}` · RN-12 · RN-13 · HU-12-C1 · HU-13-C1 | existen las tareas 1 y 2, y la 3 es subtarea de la 1; he movido la 3 a 2 y se reinicia la aplicación | pido `GET /tasks/3` | recibo 200 con `parent_id=2` |
| CA-148 | `PUT /tasks/{id}` · RN-09 · HU-12-C3 | la tarea 2 es subtarea de la 1, también al empezar cada caso | envío a `PUT /tasks/2`, uno cada vez: `{"title": "B"}` y `{"title": "B", "parent_id": null}` | en cada caso recibo 200 con `parent_id=null` |
| CA-149 | `PUT /tasks/{id}` · RN-09 · RN-15 · HU-12-C1 | la tarea 2 es subtarea de la 1 | envío `{"title": "Nuevo", "parent_id": 1}` a `PUT /tasks/2` | recibo 200 con `title="Nuevo"` y `parent_id=1` |
| CA-150 | `PUT /tasks/{id}` · RN-15 · P-13 · HU-12-C4 | existe solo la tarea 1 | muevo la tarea 1 a 999 | recibo el error de padre inexistente |
| CA-151 | `PUT /tasks/{id}` · RN-17 · P-16 · HU-12-C5 | una cadena de 3 niveles | muevo la tarea 1, una vez cada uno, a 1, a 2 y a 3 | en cada caso recibo 409 con `{"detail": "Una tarea no puede colgar de sí misma ni de sus descendientes"}` |
| CA-152 | `PUT /tasks/{id}` · RN-16 · P-15 · HU-12-C6 | una cadena de 10 niveles y la tarea 11, principal | muevo la tarea 11 a 10 | recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}` |
| CA-153 | `PUT /tasks/{id}` · RN-16 · P-15 · HU-12-C6 | una cadena de 9 niveles, la tarea 10, principal, y la 11, subtarea de la 10 | muevo la tarea 10 a 9 | recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}` |
| CA-154 | `PUT /tasks/{id}` · RN-16 · HU-12-C6 | una cadena de 8 niveles, la tarea 9, principal, y la 10, subtarea de la 9 | muevo la tarea 9 a 8 | recibo 200 con `parent_id=8` |
| CA-155 | `PUT /tasks/{id}` · RN-16 · RN-17 · P-16 · HU-12-C5 | una cadena de 10 niveles | muevo la tarea 1 a 10 | recibo 409 con el texto del ciclo (P-16), no el del máximo de niveles |
| CA-156 | `PUT /tasks/{id}` · RN-04 · HU-12-C4 · HU-12-C5 · HU-12-C6 | una cadena de 10 niveles y la tarea 11, principal | muevo, uno cada vez: la tarea 11 a 999 (422), la 1 a 2 (409) y la 11 a 10 (409) | en cada caso el fichero no cambia |
| CA-157 | `PUT /tasks/{id}` · RN-04 · HU-12-C4 · HU-12-C5 · HU-12-C6 | una cadena de 10 niveles y la tarea 11, principal; se ha rechazado, uno cada vez, cada movimiento de CA-156 | pido `GET /tasks` | en cada caso recibo 200 y las once tareas, iguales, campo a campo, a las respuestas que recibí al crearlas |
| CA-158 | `PUT /tasks/{id}` · RN-15 · P-13 · HU-12-C7 | existe solo la tarea 1 | muevo la tarea 999 a 998 y a 999, uno cada vez | en cada caso recibo el error de padre inexistente, no 404 |
| CA-159 | `PUT /tasks/{id}` · RN-04 · HU-12-C7 | existe solo la tarea 1 | muevo la tarea 999 a 998 | recibo 422 y el fichero no cambia |
| CA-160 | `PUT /tasks/{id}` · P-02 · HU-06-C4 · HU-12-C7 | existe solo la tarea 1 | muevo la tarea 999 a 1 | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-161 | `PUT /tasks/{id}` · RN-07 · HU-06-C5 · HU-12-C4 | existen las tareas 1 y 2 | envío `{"title": "B", "parent_id": V}` a `PUT /tasks/2`, con V = `"1"`, `1.0` y `true` | en cada caso recibo 422 con un error en `parent_id` |
| CA-162 | `PUT /tasks/{id}` · RN-07 · RN-15 · P-17 · HU-12-C4 | existe la tarea 1 | envío `{"title": "B", "priority": "urgente", "parent_id": 999}` a `PUT /tasks/1` | recibo 422 con un error en `priority` y ninguno en `parent_id` |
| CA-163 | `PUT /tasks/{id}` · RN-11 · HU-06-C9 · HU-12-C1 | existen las tareas 1 y 2, la 3 es subtarea de la 1 y ha fallado el guardado al mover la 3 a 2, con respuesta 500 | pido `GET /tasks/3` | recibo 200 con `parent_id=1` |
| CA-200 | `PUT /tasks/{id}` · RN-16 · P-02 · HU-12-C7 | una cadena de 10 niveles | muevo la tarea 999 a 10 | recibo 404 con `{"detail": "Tarea no encontrada"}`, no 409 |
| CA-202 | `PUT /tasks/{id}` · RN-16 · P-15 · HU-12-C6 | una cadena de 8 niveles; la tarea 9, principal; la 10, la 11 y la 12, subtareas de la 9; y la 13, subtarea de la 11 | muevo la tarea 9 a 8 | recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}`, porque la 13 quedaría en el nivel 11 |

### Eliminación

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-64 | `DELETE /tasks/{id}` · RN-10 · HU-07-C1 | existe la tarea 1 | pido `DELETE /tasks/1` | recibo 204, sin cuerpo |
| CA-65 | `DELETE /tasks/{id}` · RN-10 · HU-07-C1 | existía solo la tarea 1 y la he eliminado | pido `GET /tasks` | recibo 200 y `[]` |
| CA-66 | `DELETE /tasks/{id}` · RN-10 · P-02 · HU-07-C1 | he eliminado la tarea 1 con respuesta 204 | pido `GET /tasks/1` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-67 | `DELETE /tasks/{id}` · RN-10 · HU-07-C2 | existían las tareas 1, 2 y 3 y he eliminado la 2 | pido `GET /tasks` | recibo 200 y un array con exactamente las tareas 1 y 3, sin cambios |
| CA-68 | `DELETE /tasks/{id}` · P-02 · HU-07-C3 | existe solo la tarea 1 | pido `DELETE /tasks/999` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-69 | `DELETE /tasks/{id}` · P-02 · HU-07-C3 | he eliminado la tarea 1 con respuesta 204 | pido otra vez `DELETE /tasks/1` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-70 | `DELETE /tasks/{id}` · RN-10 · HU-07-C4 | existían las tareas 1, 2 y 3 y he eliminado la 3 | envío `{"title": "D"}` a `POST /tasks` | recibo 201 con `id=4` |
| CA-71 | `DELETE /tasks/{id}` · RN-08 · RN-10 · P-08 · HU-07-C5 | existían las tareas 1, 2 y 3, he eliminado la 3 y se reinicia la aplicación | envío `{"title": "D"}` a `POST /tasks` | recibo 201 con `id=4` |
| CA-72 | `DELETE /tasks/{id}` · RN-06 · RN-10 · HU-07-C5 | existían las tareas 1, 2 y 3, he eliminado la 3 y se reinicia la aplicación | pido `GET /tasks` | recibo 200 y un array con exactamente las tareas 1 y 2, sin cambios |
| CA-73 | `DELETE /tasks/{id}` · RN-11 · P-09 · HU-07-C6 | existen las tareas 1 y 2 y el guardado falla | pido `DELETE /tasks/1` | recibo 500 con `{"detail": "No se ha podido eliminar la tarea"}` |
| CA-74 | `DELETE /tasks/{id}` · RN-11 · HU-07-C6 | existen las tareas 1 y 2 y ha fallado el guardado al pedir `DELETE /tasks/1` | pido `GET /tasks/1` | recibo 200 con la tarea 1, sin cambios |
| CA-75 | `DELETE /tasks/{id}` · RN-11 · HU-07-C6 | existen las tareas 1 y 2 y ha fallado el guardado al pedir `DELETE /tasks/1` | pido `GET /tasks` | recibo 200 y un array con exactamente las tareas 1 y 2, sin cambios |
| CA-76 | `DELETE /tasks/{id}` · RN-11 · HU-07-C6 | existen las tareas 1 y 2 y el guardado falla | pido `DELETE /tasks/1` | el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-93 | `DELETE /tasks/{id}` · HU-02-C4 | — | pido `DELETE /tasks/abc` | recibo 422 |
| CA-120 | `DELETE /tasks/{id}` · RN-04 · HU-07-C3 | existe solo la tarea 1 | pido `DELETE /tasks/999` | recibo 404 y el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-164 | `DELETE /tasks/{id}` · RN-14 · P-14 · HU-11-C5 · HU-15-C3 | la tarea 2 es subtarea de la 1 | pido `DELETE /tasks/1` | recibo 409 con `{"detail": "La tarea tiene subtareas"}` |
| CA-165 | `DELETE /tasks/{id}` · RN-04 · RN-14 · HU-11-C5 · HU-15-C3 | la tarea 2 es subtarea de la 1 y se ha rechazado con 409 `DELETE /tasks/1` | pido `GET /tasks` | recibo 200 y las tareas 1 y 2, sin cambios |
| CA-166 | `DELETE /tasks/{id}` · RN-04 · RN-14 · HU-11-C5 · HU-15-C3 | la tarea 2 es subtarea de la 1 | pido `DELETE /tasks/1` | recibo 409 y el fichero no cambia |
| CA-167 | `DELETE /tasks/{id}` · RN-14 · HU-11-C5 | la tarea 2 es subtarea de la 1 y he eliminado la 2 con respuesta 204 | pido `GET /tasks` | recibo 200 y un array solo con la tarea 1, sin cambios |
| CA-168 | `DELETE /tasks/{id}` · RN-14 · HU-11-C5 | la tarea 2, única subtarea de la 1, se ha eliminado | pido `DELETE /tasks/1` | recibo 204, sin cuerpo |
| CA-169 | `DELETE /tasks/{id}` · RN-14 · HU-15-C1 | el árbol de ejemplo | pido `DELETE /tasks/1?cascade=true` | recibo 204, sin cuerpo |
| CA-170 | `DELETE /tasks/{id}` · RN-14 · HU-15-C1 · HU-15-C2 | el árbol de ejemplo y he pedido `DELETE /tasks/1?cascade=true` | pido `GET /tasks` | recibo 200 y un array solo con la tarea 5, sin cambios |
| CA-171 | `DELETE /tasks/{id}` · RN-14 · HU-15-C2 | el árbol de ejemplo y he pedido `DELETE /tasks/2?cascade=true` | pido `GET /tasks` | recibo 200 y un array con exactamente las tareas 1, 3 y 5, sin cambios |
| CA-172 | `DELETE /tasks/{id}` · RN-12 · RN-14 · HU-15-C1 | el árbol de ejemplo, he pedido `DELETE /tasks/1?cascade=true` y se reinicia la aplicación | pido `GET /tasks` | recibo 200 y un array solo con la tarea 5, sin cambios |
| CA-173 | `DELETE /tasks/{id}` · RN-14 · HU-15-C1 | existe solo la tarea 1 | pido `DELETE /tasks/1?cascade=true` | recibo 204, sin cuerpo |
| CA-174 | `DELETE /tasks/{id}` · RN-14 · P-14 · P-18 · HU-15-C3 · HU-15-C7 | la tarea 2 es subtarea de la 1, también al empezar cada caso | pido `DELETE /tasks/1?cascade=V`, con V = `false`, `0`, `no`, `n`, `off`, `f` y `FALSE` | en cada caso recibo 409 con `{"detail": "La tarea tiene subtareas"}` |
| CA-175 | `DELETE /tasks/{id}` · P-02 · HU-15-C4 | el árbol de ejemplo | pido `DELETE /tasks/999?cascade=true` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-176 | `DELETE /tasks/{id}` · RN-04 · HU-15-C4 | el árbol de ejemplo | pido `DELETE /tasks/999?cascade=true` | recibo 404 y el fichero no cambia |
| CA-177 | `DELETE /tasks/{id}` · RN-11 · P-09 · HU-15-C5 | el árbol de ejemplo y el guardado falla | pido `DELETE /tasks/1?cascade=true` | recibo 500 con `{"detail": "No se ha podido eliminar la tarea"}` |
| CA-178 | `DELETE /tasks/{id}` · RN-11 · RN-14 · HU-15-C5 | el árbol de ejemplo y ha fallado el guardado al pedir `DELETE /tasks/1?cascade=true` | pido `GET /tasks` | recibo 200 y las cinco tareas, sin cambios |
| CA-179 | `DELETE /tasks/{id}` · RN-11 · HU-15-C5 | el árbol de ejemplo y el guardado falla | pido `DELETE /tasks/1?cascade=true` | recibo 500 y el fichero no cambia |
| CA-180 | `DELETE /tasks/{id}` · RN-14 · HU-15-C6 | una cadena de 3 niveles y he pedido `DELETE /tasks/1?cascade=true` | envío `{"title": "D"}` a `POST /tasks` | recibo 201 con `id=4` |
| CA-181 | `DELETE /tasks/{id}` · RN-13 · RN-14 · P-08 · HU-15-C6 | una cadena de 3 niveles, he pedido `DELETE /tasks/1?cascade=true` y se reinicia la aplicación | envío `{"title": "D"}` a `POST /tasks` | recibo 201 con `id=4` |
| CA-182 | `DELETE /tasks/{id}` · P-10 · P-18 · HU-15-C7 | la tarea 2 es subtarea de la 1 | pido `DELETE /tasks/1?cascade=V`, con V = `abc` y vacío | en cada caso recibo 422 en JSON, con errores con el formato de P-10 y `loc=["query", "cascade"]` |
| CA-183 | `DELETE /tasks/{id}` · RN-04 · HU-15-C7 | la tarea 2 es subtarea de la 1 | pido `DELETE /tasks/1?cascade=abc` | recibo 422 y el fichero no cambia |
| CA-184 | `DELETE /tasks/{id}` · HU-15-C4 · HU-15-C7 | existe solo la tarea 1 | pido `DELETE /tasks/999?cascade=abc` | recibo 422, no 404 |
| CA-185 | `DELETE /tasks/{id}` · RN-14 · P-18 · HU-15-C1 · HU-15-C7 | la tarea 2 es subtarea de la 1, también al empezar cada caso | pido `DELETE /tasks/1?cascade=V`, con V = `1`, `yes`, `y`, `on`, `t` y `TRUE` | en cada caso recibo 204, sin cuerpo |

### Documentación y entrega (comprobación manual)

**Estos CA no llevan prueba de pytest.** Por decisión expresa del humano para el
sprint 2, el `tester` no los prueba. Se comprueban a mano y la evidencia queda en
el informe del `qa-tester`. Se distinguen por la palabra `Manual`.

- **CA-78, CA-79 y CA-84:** los ejecuta la sesión principal, por encargo del
  humano, en una carpeta temporal. Pasa la evidencia al `qa-tester`, que la
  contrasta y la recoge en su informe.
- **CA-77 y CA-80 a CA-83:** los revisa el `qa-tester`. El listado del .zip
  también se le pasa.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-77 | Manual · `README.md` · HU-08-C1 | el `README.md` del proyecto | lo leo | contiene el comando que instala las dependencias a partir de `requirements.txt` y el que arranca la aplicación |
| CA-78 | Manual · `README.md` · HU-08-C2 | una copia limpia del proyecto, sin `.venv` | sigo las instrucciones del `README.md` | la aplicación arranca con `fastapi dev` sin errores y `GET /tasks` responde 200 |
| CA-79 | Manual · `README.md` · HU-08-C3 | el `README.md` del proyecto | lo leo | indica la dirección en la que se prueba la aplicación, y esa dirección responde con la aplicación arrancada |
| CA-80 | Manual · `README.md` · HU-09-C1 | el `README.md` del proyecto | lo leo | dice qué asistente de IA se ha utilizado |
| CA-81 | Manual · `README.md` · HU-09-C2 | el `README.md` del proyecto | lo leo | incluye dos o tres prompts representativos, y el humano confirma que se usaron en el proyecto |
| CA-82 | Manual · .zip · HU-10-C1 | el .zip de la entrega | listo su contenido | tiene la carpeta del proyecto con todos los ficheros Python de `app/`, `requirements.txt` y `README.md` |
| CA-83 | Manual · estructura · HU-10-C2 | el .zip de la entrega | reviso la carpeta `app/` | la entrada de la aplicación, los modelos y las rutas o el almacenamiento están en al menos tres ficheros distintos |
| CA-84 | Manual · .zip · HU-10-C3 | el .zip descomprimido en una carpeta nueva y la aplicación arrancada según el `README.md` | envío `{"title": "A"}` a `POST /tasks` y consulto la tarea con el `id` recibido | recibo 201 y después 200 con `title="A"` |

### Consulta

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-09 | `GET /tasks/{id}` · HU-02-C1 · HU-01-C2 · HU-11-C2 | he creado una tarea con todos los datos y ha recibido `id=1` | pido `GET /tasks/1` | recibo 200 y el cuerpo tiene `id=1`, los seis valores enviados y `parent_id=null` |
| CA-10 | `GET /tasks/{id}` · HU-02-C2 · HU-11-C2 | existen las tareas 1, 2 y 3, con `title` "A", "B" y "C" | pido `GET /tasks/2` | recibo 200 y un único objeto con `id=2`, `title="B"` y los valores por defecto, incluido `parent_id=null` |
| CA-11 | `GET /tasks/{id}` · P-02 · HU-02-C3 | existe solo la tarea 1 | pido `GET /tasks/999` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-12 | `GET /tasks/{id}` · HU-02-C4 | — | pido `GET /tasks/abc` | recibo 422 |

### Listado

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-13 | `GET /tasks` · P-03 · HU-03-C1 | he creado tres tareas: "A", "B" y una con todos los datos | pido `GET /tasks` | recibo 200 y un array con exactamente tres tareas, de `id` 1, 2 y 3 en ese orden, cada una igual, campo a campo, a la respuesta que recibí al crearla |
| CA-14 | `GET /tasks` · HU-03-C2 | no hay tareas | pido `GET /tasks` | recibo 200 y `[]` |
| CA-186 | `GET /tasks` · P-03 · HU-11-C6 | existen las tareas 1 y 2, la 3 es subtarea de la 1 y la 4 es principal | pido `GET /tasks` | recibo 200 y un array plano con las tareas 1, 2, 3 y 4, en ese orden, con `parent_id` igual a `null`, `null`, 1 y `null` |

### Filtros del listado

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-214 | `GET /tasks` · RN-20 · HU-16-C1 · HU-16-C5 | la lista de ejemplo | filtro con `status=S`, con S = `pendiente`, `en progreso`, `en revisión` y `completada` | en cada caso veo las tareas 1, 2, 6, 7 y 8; la 3; la 4; y la 5 |
| CA-215 | `GET /tasks` · RN-20 · HU-16-C1 · HU-16-C5 | la lista de ejemplo | filtro con `priority=P`, con P = `baja`, `media`, `alta` y `bloqueante` | en cada caso veo la tarea 3; la 7; las tareas 1, 2, 5, 6 y 8; y la 4 |
| CA-216 | `GET /tasks` · RN-20 · P-18 · HU-16-C2 | la lista de ejemplo | filtro con `root=V`, con V = `true`, `1`, `yes`, `y`, `on`, `t` y `TRUE` | en cada caso veo las tareas 1, 3, 5, 6, 7 y 8 |
| CA-217 | `GET /tasks` · RN-20 · P-18 · HU-16-C2 | la lista de ejemplo | filtro con `root=V`, con V = `false`, `0`, `no`, `n`, `off`, `f` y `FALSE` | en cada caso veo las ocho tareas, de la 1 a la 8 |
| CA-218 | `GET /tasks` · RN-20 · HU-16-C4 | la lista de ejemplo | filtro con `status=pendiente&priority=alta&root=true` | veo las tareas 1, 6 y 8 |
| CA-219 | `GET /tasks` · RN-20 · HU-16-C5 | la lista de ejemplo | filtro con `status=completada&priority=baja` | recibo 200 y `[]` |
| CA-220 | `GET /tasks` · P-10 · P-18 · HU-16-C7 | la lista de ejemplo | filtro, uno cada vez, con `status` igual a `cancelada`, a `Pendiente` y vacío; `priority` igual a `urgente`, a `Alta` y vacío; y `root` igual a `abc` y vacío | en cada caso recibo 422 en JSON, con errores con el formato de P-10 y `loc=["query", F]`, con F igual al filtro enviado |
| CA-221 | `GET /tasks` · P-10 · HU-16-C7 | la lista de ejemplo | filtro con `status=cancelada&priority=urgente&root=abc` | recibo 422 en JSON, con un error en cada uno: `["query", "status"]`, `["query", "priority"]` y `["query", "root"]` |
| CA-222 | `GET /tasks` · RN-20 · HU-16-C10 | la lista de ejemplo | filtro con `estado=pendiente` y con `estado=pendiente&status=completada`, uno cada vez | veo las ocho tareas, de la 1 a la 8, y la tarea 5 |
| CA-223 | `GET /tasks` · RN-20 · HU-16-C13 | la lista de ejemplo | filtro, uno cada vez, con `status=pendiente&status=completada`, `priority=alta&priority=baja`, `root=true&root=false` y `root=false&root=true` | en cada caso veo la tarea 5; la 3; las ocho tareas, de la 1 a la 8; y las tareas 1, 3, 5, 6, 7 y 8 |
| CA-224 | `GET /tasks` · RN-20 · HU-16-C13 | la lista de ejemplo | filtro, uno cada vez, con `status=cancelada&status=completada`, `priority=urgente&priority=baja` y `root=abc&root=true` | en cada caso veo la tarea 5; la 3; y las tareas 1, 3, 5, 6, 7 y 8 |
| CA-225 | `GET /tasks` · RN-20 · P-10 · HU-16-C7 · HU-16-C13 | la lista de ejemplo | filtro, uno cada vez, con `status=completada&status=cancelada`, `priority=baja&priority=urgente` y `root=true&root=abc` | en cada caso recibo 422 con `loc` igual a `["query", "status"]`, `["query", "priority"]` y `["query", "root"]` |
| CA-226 | `GET /tasks` · RN-20 · P-03 · HU-16-C6 | la lista de ejemplo | pido `GET /tasks` | veo las ocho tareas, de la 1 a la 8 |
| CA-227 | `GET /tasks` · RN-20 · HU-16-C1 | la lista de ejemplo | filtro con `status=pendiente&root=true` | recibo 200 y el fichero no cambia |
| CA-228 | `GET /tasks` · RN-19 · RN-20 · HU-16-C1 | la lista de ejemplo | filtro con `assigned_to=Ana` | veo las tareas 1, 2, 5, 7 y 8, sin la 3, que es de "Ana María" |
| CA-229 | `GET /tasks` · RN-19 · HU-16-C8 | las tareas 1 a 4, de `José`, `Jose`, `JOSE` y `José Luis` | filtro con `assigned_to=N`, con N = `jose`, `JOSÉ` y `Jose\u0301` | en cada caso veo las tareas 1, 2 y 3, cada una con su propio `assigned_to` |
| CA-230 | `GET /tasks` · RN-19 · HU-16-C8 | las tareas 1 a 4, de `Peña`, `Pena`, `PEÑA` y `Pen\u0303a` | filtro con `assigned_to=N`, con N = `Pena`, `peña` y `Pen\u0303a` | en cada caso veo la tarea 2; las tareas 1, 3 y 4; y las tareas 1, 3 y 4 |
| CA-231 | `GET /tasks` · RN-19 · HU-16-C8 | las tareas 1 a 4, de `Conceição`, `Conceicao`, `Agüero` y `Aguero` | filtro con `assigned_to=N`, con N = `Conceicao`, `conceição`, `aguero` y `AGÜERO` | en cada caso veo las tareas 1 y 2; 1 y 2; 3 y 4; y 3 y 4 |
| CA-232 | `GET /tasks` · RN-19 · HU-16-C8 · HU-16-C11 | la lista de ejemplo | filtro con `assigned_to` igual a `Ana` seguido de un espacio, precedido de un espacio, y entre `\t` y `\n`, uno cada vez | en cada caso veo las tareas 1, 2, 5, 7 y 8 |
| CA-233 | `GET /tasks` · RN-19 · HU-16-C8 | la tarea 1, de `José Luis` | filtro con `assigned_to=N`, con N = `jose luis`, `JoséLuis` y `José  Luis` (con dos espacios) | en cada caso veo la tarea 1; `[]`; y `[]` |
| CA-234 | `GET /tasks` · RN-20 · HU-16-C9 · HU-16-C11 | la lista de ejemplo | filtro con `assigned_to` vacío, igual a tres espacios e igual a `\t\n`, uno cada vez | en cada caso veo la tarea 4 |
| CA-235 | `GET /tasks` · RN-19 · RN-20 · HU-16-C3 | la lista de ejemplo | filtro con `q=informe` y con `q=INFORME`, uno cada vez | en cada caso veo las tareas 1, 2, 5, 6 y 7 |
| CA-236 | `GET /tasks` · RN-19 · HU-16-C3 | las tareas 1 a 4, con `title` igual a `Revisión`, `El pingüino`, `Fração` y `revision final` | filtro con `q=T`, con T = `revision`, `REVISIÓN`, `revisio\u0301n`, `pinguino` y `fracao` | en cada caso veo las tareas 1 y 4; 1 y 4; 1 y 4; la 2; y la 3 |
| CA-237 | `GET /tasks` · RN-19 · HU-16-C3 | las tareas 1 a 3, con `title` igual a `Fin de año`, `Ano nuevo` y `AN\u0303O` | filtro con `q=T`, con T = `ano`, `an`, `año` y `an\u0303o` | en cada caso veo la tarea 2; la 2; las tareas 1 y 3; y las tareas 1 y 3 |
| CA-238 | `GET /tasks` · RN-19 · HU-16-C3 | la lista de ejemplo | filtro con `q` igual a `informe` seguido de un espacio y con `q` igual a un solo espacio, uno cada vez | veo las tareas 2, 5 y 7, y las tareas 1, 2, 4, 5, 6 y 7 |
| CA-239 | `GET /tasks` · RN-20 · HU-16-C3 | la lista de ejemplo | filtro con `q` vacío | veo las ocho tareas, de la 1 a la 8 |
| CA-240 | `GET /tasks` · RN-20 · HU-16-C3 | existe solo la tarea 1, con `title="A"`, `description="informe"` y `assigned_to="informe"` | filtro con `q=informe` | recibo 200 y `[]` |
| CA-241 | `GET /tasks` · RN-20 · HU-16-C4 | la lista de ejemplo | filtro con `status=pendiente&priority=alta&assigned_to=ana&root=true&q=informe` | veo la tarea 1 |
| CA-242 | `GET /tasks` · RN-20 · HU-16-C13 | la lista de ejemplo | filtro, uno cada vez, con `assigned_to=Ana&assigned_to=Luis`, `assigned_to=Ana&assigned_to=`, `q=informe&q=material` y `q=informe&q=` | en cada caso veo la tarea 6; la 4; la 4; y las ocho tareas, de la 1 a la 8 |

### Progreso

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-245 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C1 · HU-17-C2 · HU-17-C3 · HU-20-C7 | el fichero de datos contiene el trabajo de ejemplo; arranco la aplicación | pido `GET /tasks/1/progress` | recibo 200 con exactamente `{"total_descendants": 4, "descendants_by_status": {"pendiente": 1, "en progreso": 1, "en revisión": 1, "completada": 1}, "completed_percentage": 25.0, "total_hours": 8.0, "pending_hours": 5.0}` |
| CA-246 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C1 · HU-17-C2 · HU-17-C3 · HU-20-C7 | el fichero de datos contiene el trabajo de ejemplo; arranco la aplicación | pido `GET /tasks/2/progress` | recibo 200 con exactamente `{"total_descendants": 2, "descendants_by_status": {"pendiente": 1, "en progreso": 0, "en revisión": 1, "completada": 0}, "completed_percentage": 0.0, "total_hours": 4.5, "pending_hours": 1.5}`: la propia tarea, completada, no cuenta en el porcentaje |
| CA-247 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C2 | la tarea 1, `pendiente`, con 2 horas, y sus subtareas 2, `completada`, con 3, y 3, `pendiente`, con 1.5 | pido `GET /tasks/1/progress` | recibo 200 con `total_hours=6.5` y `pending_hours=3.5` |
| CA-248 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C2 | la tarea 1, `pendiente`, con 0.1 horas, y su subtarea 2, `pendiente`, con 0.2 | pido `GET /tasks/1/progress` | recibo 200 con `total_hours` y `pending_hours` iguales a `0.3`, sin tolerancia |
| CA-249 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C3 | el fichero de datos contiene la tarea 1, `pendiente`, y T subtareas suyas, C `completada` y las demás `pendiente`; arranco la aplicación. C y T son, uno cada vez: 1 de 2, 1 de 3, 2 de 3, 1 de 16, 1 de 3000, 1999 de 2000 y 2000 de 2000 | pido `GET /tasks/1/progress` | en cada caso recibo 200 con `completed_percentage` igual a `50.0`, `33.3`, `66.7`, `6.3`, `0.0`, `99.9` y `100.0` |
| CA-250 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C1 · HU-17-C3 | existe solo la tarea 1, con `status=S`, con S = `pendiente`, `en progreso`, `en revisión` y `completada`, uno cada vez | pido `GET /tasks/1/progress` | en cada caso recibo 200 con `total_descendants=0`, los cuatro estados a 0 y `completed_percentage` igual a 0, 0, 0 y 100 |
| CA-251 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C2 | existe solo la tarea 1, con 2.5 horas y `status=S`, con S = `pendiente`, `en progreso`, `en revisión` y `completada`, uno cada vez | pido `GET /tasks/1/progress` | en cada caso recibo 200 con `total_hours=2.5` y `pending_hours` igual a 2.5, 2.5, 2.5 y 0 |
| CA-252 | `GET /tasks/{id}/progress` · RN-21 · P-20 · HU-17-C2 · HU-17-C3 | la tarea 1, `pendiente`, con 2 horas, y su subtarea 2, `completada`, con 3 | pido `GET /tasks/1/progress` | recibo 200 con `completed_percentage=100` y `pending_hours=2` |
| CA-253 | `GET /tasks/{id}/progress` · RN-21 · HU-17-C4 · HU-20-C7 | el fichero de datos contiene el trabajo de ejemplo; arranco la aplicación y he pedido `GET /tasks/1/progress`, con respuesta 200 | pido `GET /tasks` | recibo 200 y las seis tareas, de la 1 a la 6, en ese orden y con los datos del fichero, incluidas sus `effort_hours`, y el fichero no cambia |
| CA-254 | `GET /tasks/{id}/progress` · P-02 · HU-17-C5 | existe solo la tarea 1 | pido `GET /tasks/999/progress` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-255 | `GET /tasks/{id}/progress` · P-10 · HU-04-C10 · HU-17-C5 | — | pido `GET /tasks/abc/progress` | recibo 422 en JSON, con errores con el formato de P-10 y `loc=["path", "id"]` |

### Árbol

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-257 | `GET /tasks/{id}/tree` · RN-22 · P-21 · HU-18-C1 · HU-18-C2 · HU-18-C3 | el árbol de ejemplo | pido `GET /tasks/1/tree` | recibo 200 con la tarea 1, cuyo `subtasks` contiene la 2 y la 3, en ese orden; el de la 2 contiene solo la 4; y los de la 3 y la 4 son `[]`. Cada tarea tiene exactamente `subtasks` y los ocho campos de `Task`, iguales a los de la respuesta que recibí al crearla |
| CA-258 | `GET /tasks/{id}/tree` · RN-22 · P-21 · HU-18-C2 | existen las tareas 1 a 5; he movido la 2 a 1 y, después, la 5, la 3 y la 4 a 2, en ese orden | pido `GET /tasks/1/tree` | recibo 200 y el `subtasks` de la tarea 2 contiene las tareas 3, 4 y 5, en ese orden |
| CA-259 | `GET /tasks/{id}/tree` · RN-22 · P-21 · HU-18-C3 | el árbol de ejemplo | pido `GET /tasks/5/tree` | recibo 200 con los ocho campos de la tarea 5 y `subtasks=[]` |
| CA-260 | `GET /tasks/{id}/tree` · RN-22 · P-21 · HU-18-C4 | el árbol de ejemplo | pido `GET /tasks/2/tree` | recibo 200 con la tarea 2, con `parent_id=1`, y su `subtasks` contiene solo la 4, con `parent_id=2` y `subtasks=[]` |
| CA-261 | `GET /tasks/{id}/tree` · RN-16 · RN-22 · P-21 · HU-18-C1 | una cadena de 10 niveles | pido `GET /tasks/1/tree` | recibo 200 y las diez tareas anidadas, cada una como único elemento del `subtasks` de la anterior; el de la 10 es `[]` |
| CA-262 | `GET /tasks/{id}/tree` · RN-22 · HU-18-C1 | el árbol de ejemplo | pido `GET /tasks/1/tree` | recibo 200 y el fichero no cambia |
| CA-263 | `GET /tasks/{id}/tree` · P-02 · HU-18-C5 | existe solo la tarea 1 | pido `GET /tasks/999/tree` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-264 | `GET /tasks/{id}/tree` · P-10 · HU-04-C10 · HU-18-C5 | — | pido `GET /tasks/abc/tree` | recibo 422 en JSON, con errores con el formato de P-10 y `loc=["path", "id"]` |

### Resumen

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-266 | `GET /tasks/summary` · RN-23 · P-22 · HU-19-C2 · HU-19-C3 | no hay tareas | pido `GET /tasks/summary` | recibo 200 con exactamente `{"by_status": {"pendiente": {"tasks": 0, "hours": 0}, "en progreso": {"tasks": 0, "hours": 0}, "en revisión": {"tasks": 0, "hours": 0}, "completada": {"tasks": 0, "hours": 0}}, "by_person": [{"assigned_to": null, "tasks": 0, "hours": 0}]}` |
| CA-267 | `GET /tasks/summary` · RN-23 · P-22 · HU-19-C1 · HU-20-C7 | el fichero de datos contiene el trabajo de ejemplo; arranco la aplicación | pido `GET /tasks/summary` | recibo 200 con `by_status` igual a `{"pendiente": {"tasks": 2, "hours": 3}, "en progreso": {"tasks": 1, "hours": 1.5}, "en revisión": {"tasks": 1, "hours": 0.5}, "completada": {"tasks": 2, "hours": 11}}` |
| CA-268 | `GET /tasks/summary` · RN-19 · RN-23 · P-22 · HU-19-C2 · HU-19-C4 | la tarea 1, de `José`, con 2 horas, y la 2, de `JOSE`, con 3 | pido `GET /tasks/summary` | recibo 200 con `by_person` igual a `[{"assigned_to": "José", "tasks": 2, "hours": 5}, {"assigned_to": null, "tasks": 0, "hours": 0}]` |
| CA-269 | `GET /tasks/summary` · RN-23 · P-22 · HU-19-C1 · HU-19-C2 | la tarea 1, de `Ana`, con 2 horas; la 2, subtarea de la 1, sin asignar, con 1.5; y la 3, de `Ana`, `completada`, con 1 | pido `GET /tasks/summary` | recibo 200 con `by_person` igual a `[{"assigned_to": "Ana", "tasks": 2, "hours": 3}, {"assigned_to": null, "tasks": 1, "hours": 1.5}]` |
| CA-270 | `GET /tasks/summary` · RN-21 · RN-23 · P-22 · HU-19-C1 | las tareas 1 y 2, `pendiente` y de `Ana`, con 0.1 y 0.2 horas | pido `GET /tasks/summary` | recibo 200 y las `hours` del estado `pendiente` y las de `Ana` son iguales a `0.3`, sin tolerancia |
| CA-271 | `GET /tasks/summary` · RN-23 · P-22 · HU-19-C4 | las tareas 1, 2 y 3, de `Ana`, `JOSE` y `José`; he modificado la 1 con `{"title": "T", "assigned_to": "jose"}` | pido `GET /tasks/summary` | recibo 200 y `by_person` tiene solo dos elementos: el de `jose`, con 3 tareas, y el de `null`, con 0 |
| CA-272 | `GET /tasks/summary` · RN-19 · RN-23 · P-22 · HU-19-C4 | las tareas 1 a 9, de `Peña`, `Pena`, `PEN\u0303A`, `Ana`, `Ana` seguido de un espacio, `José`, `José Luis`, `Conceição` y `Conceicao` | pido `GET /tasks/summary` | recibo 200 y `by_person` tiene exactamente estos grupos, con este número de tareas: `Ana`, 2; `Conceição`, 2; `José`, 1; `José Luis`, 1; `Pena`, 1; `Peña`, 2; y `null`, 0 |
| CA-273 | `GET /tasks/summary` · RN-19 · RN-23 · HU-19-C4 | la tarea 1, de `José`, y la 2, de `JOSE`; he pedido `GET /tasks/summary`, con respuesta 200 | pido `GET /tasks/2` | recibo 200 con `assigned_to="JOSE"`, y el fichero no cambia |
| CA-274 | `GET /tasks/summary` · RN-23 · P-22 · HU-19-C5 | las tareas 1, 2 y 3: de `Luis`, sin asignar y de `Ana` | pido `GET /tasks/summary` | recibo 200 y los `assigned_to` de `by_person` son `Ana`, `Luis` y `null`, en ese orden |
| CA-275 | `GET /tasks/summary` · RN-23 · P-22 · HU-19-C5 | las tareas 1 a 4, de `Peoria`, `Peña`, `Penzo` y `Penka`, creadas en ese orden | pido `GET /tasks/summary` | recibo 200 y los `assigned_to` de `by_person` son `Penka`, `Penzo`, `Peña`, `Peoria` y `null`, en ese orden |
| CA-276 | `GET /tasks/summary` · RN-19 · RN-23 · P-22 · HU-19-C5 | las tareas 1, 2 y 3, de `Zoe`, `beto` y `Ángel` | pido `GET /tasks/summary` | recibo 200 y los `assigned_to` de `by_person` son `Ángel`, `beto`, `Zoe` y `null`, en ese orden |
| CA-277 | `GET /tasks/summary` · RN-23 · P-22 · P-23 · HU-19-C5 | las tareas 1, 2 y 3, de `Anabel`, `Ana María` y `Ana` | pido `GET /tasks/summary` | recibo 200 y los `assigned_to` de `by_person` son `Ana`, `Ana María`, `Anabel` y `null`, en ese orden |

### Subtareas y ruta

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-187 | `GET /tasks/{id}/subtasks` · P-03 · HU-14-C1 | el árbol de ejemplo | pido `GET /tasks/1/subtasks` | recibo 200 y un array con exactamente las tareas 2 y 3, en ese orden, iguales, campo a campo, a las respuestas que recibí al crearlas |
| CA-188 | `GET /tasks/{id}/subtasks` · P-03 · HU-14-C1 | existen las tareas 1, 2 y 3; he movido la 3 a 1 y después la 2 a 1 | pido `GET /tasks/1/subtasks` | recibo 200 y las tareas 2 y 3, en ese orden |
| CA-189 | `GET /tasks/{id}/subtasks` · HU-14-C2 | el árbol de ejemplo | pido `GET /tasks/4/subtasks` | recibo 200 y `[]` |
| CA-190 | `GET /tasks/{id}/ancestors` · HU-14-C3 | el árbol de ejemplo | pido `GET /tasks/4/ancestors` | recibo 200 y un array con exactamente las tareas 1 y 2, en ese orden, iguales, campo a campo, a las respuestas que recibí al crearlas |
| CA-191 | `GET /tasks/{id}/ancestors` · HU-14-C3 | existen las tareas 1, 2 y 3; he movido la 2 a 3 y después la 1 a 2 | pido `GET /tasks/1/ancestors` | recibo 200 y las tareas 3 y 2, en ese orden |
| CA-192 | `GET /tasks/{id}/ancestors` · HU-14-C4 | el árbol de ejemplo | pido `GET /tasks/1/ancestors` | recibo 200 y `[]` |
| CA-193 | `GET /tasks/{id}/subtasks` y `/ancestors` · P-02 · HU-14-C5 | existe solo la tarea 1 | pido `GET /tasks/999/subtasks` y `GET /tasks/999/ancestors`, uno cada vez | en cada caso recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-194 | `GET /tasks/{id}/subtasks` y `/ancestors` · P-10 · HU-04-C10 · HU-14-C5 | — | pido `GET /tasks/abc/subtasks` y `GET /tasks/abc/ancestors`, uno cada vez | en cada caso recibo 422 en JSON, con errores con el formato de P-10 y `loc=["path", "id"]` |

### Estado completado

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-279 | `PUT /tasks/{id}` · RN-24 · HU-20-C1 | la tarea 1, `pendiente`; sus subtareas 2 y 3, y la 4, subtarea de la 2, las tres `completada` | envío `{"title": "T", "status": "completada"}` a `PUT /tasks/1` | recibo 200 con `status="completada"` |
| CA-280 | `PUT /tasks/{id}` · RN-24 · P-24 · HU-20-C2 | la tarea 1, `pendiente`, y su subtarea 2, con `status=S`, con S = `pendiente`, `en progreso` y `en revisión`, uno cada vez | envío `{"title": "T", "status": "completada"}` a `PUT /tasks/1` | en cada caso recibo 409 con `{"detail": "La tarea tiene descendientes sin completar"}` |
| CA-281 | `PUT /tasks/{id}` · RN-24 · P-24 · HU-20-C2 | el fichero de datos contiene la tarea 1, `pendiente`; la 2, `completada`, subtarea de la 1; y la 3, `pendiente`, subtarea de la 2; arranco la aplicación | envío `{"title": "T", "status": "completada"}` a `PUT /tasks/1` | recibo 409 con `{"detail": "La tarea tiene descendientes sin completar"}` |
| CA-282 | `PUT /tasks/{id}` · RN-04 · RN-24 · HU-20-C2 | una cadena de 2 niveles | envío `{"title": "Nuevo", "status": "completada"}` a `PUT /tasks/1` | recibo 409 y nada cambia |
| CA-283 | `POST /tasks` · RN-24 · P-25 · HU-20-C3 | existe solo la tarea 1, `completada` | envío, uno cada vez, `{"title": "S", "parent_id": 1}` sin `status` y con `status` igual a `pendiente`, `en progreso` y `en revisión` | en cada caso recibo 409 con `{"detail": "La tarea padre está completada"}` |
| CA-284 | `POST /tasks` · RN-04 · RN-24 · HU-20-C3 | existe solo la tarea 1, `completada` | creo una subtarea de 1 | recibo 409 y nada cambia |
| CA-285 | `POST /tasks` · RN-02 · RN-24 · HU-20-C3 | existe solo la tarea 1, `completada`, y se ha rechazado con 409 crear una subtarea de 1 | envío `{"title": "B"}` | recibo 201 con `id=2` |
| CA-286 | `POST /tasks` · RN-24 · HU-20-C3 | existe solo la tarea 1, `completada` | envío `{"title": "S", "parent_id": 1, "status": "completada"}` | recibo 201 con `parent_id=1` y `status="completada"` |
| CA-287 | `PUT /tasks/{id}` · RN-24 · P-25 · HU-20-C4 | las tareas 1, `completada`, y 2, principal, con `status=S`, con S = `pendiente`, `en progreso` y `en revisión`, uno cada vez | envío `{"title": "T", "parent_id": 1, "status": S}` a `PUT /tasks/2` | en cada caso recibo 409 con `{"detail": "La tarea padre está completada"}` |
| CA-288 | `PUT /tasks/{id}` · RN-04 · RN-24 · HU-20-C4 | las tareas 1, `completada`, y 2, principal y `pendiente` | muevo la tarea 2 a 1 | recibo 409 y nada cambia |
| CA-289 | `PUT /tasks/{id}` · RN-24 · P-25 · HU-20-C5 | la tarea 1 y su subtarea 2, las dos `completada` | envío `{"title": "T", "parent_id": 1, "status": S}` a `PUT /tasks/2`, con S = `pendiente`, `en progreso` y `en revisión`, uno cada vez | en cada caso recibo 409 con `{"detail": "La tarea padre está completada"}` |
| CA-290 | `PUT /tasks/{id}` · RN-04 · RN-24 · HU-20-C5 | la tarea 1 y su subtarea 2, las dos `completada` | envío `{"title": "Nuevo", "parent_id": 1, "status": "en progreso"}` a `PUT /tasks/2` | recibo 409 y nada cambia |
| CA-291 | `PUT /tasks/{id}` · RN-24 · HU-20-C5 | la tarea 1, `pendiente`, y su subtarea 2, `completada` | envío `{"title": "T", "parent_id": 1, "status": "pendiente"}` a `PUT /tasks/2` | recibo 200 con `parent_id=1` y `status="pendiente"` |
| CA-292 | `PUT /tasks/{id}` · RN-24 · HU-20-C6 | una cadena de 2 niveles; he enviado `{"title": "S", "parent_id": 1, "status": "completada"}` a `PUT /tasks/2`, con respuesta 200 | pido `GET /tasks/1` | recibo 200 con la tarea 1, sin cambios, con `status="pendiente"` |
| CA-293 | Arranque · RN-13 · RN-24 · HU-20-C7 | los datos anteriores | pido `GET /tasks` | recibo 200 y las cinco tareas, con los datos del fichero, y el fichero no cambia |
| CA-294 | `PUT /tasks/{id}` · RN-24 · HU-20-C8 | los datos anteriores | envío `{"title": "Nuevo", "status": "completada"}` a `PUT /tasks/1` | recibo 200 con `title="Nuevo"` y `status="completada"` |
| CA-295 | `PUT /tasks/{id}` · RN-24 · HU-20-C8 | los datos anteriores | envío `{"title": "Nuevo", "parent_id": 1, "status": "pendiente"}` a `PUT /tasks/2` | recibo 200 con `title="Nuevo"`, `parent_id=1` y `status="pendiente"` |
| CA-296 | `PUT /tasks/{id}` · RN-24 · HU-20-C8 | los datos anteriores | envío `{"title": "T", "parent_id": 1, "status": "en progreso"}` a `PUT /tasks/2` | recibo 200 con `parent_id=1` y `status="en progreso"`, no 409 |
| CA-297 | `PUT /tasks/{id}` · RN-24 · HU-20-C1 · HU-20-C8 | los datos anteriores | envío `{"title": "T", "parent_id": 1, "status": "completada"}` a `PUT /tasks/2` | recibo 200 con `parent_id=1` y `status="completada"` |
| CA-298 | `POST /tasks` · RN-24 · HU-20-C9 | los datos anteriores | creo una subtarea de 2 | recibo 201 con `id=6`, `parent_id=2` y `status="pendiente"` |
| CA-299 | `PUT /tasks/{id}` · RN-24 · HU-20-C9 | los datos anteriores, también al empezar cada caso | muevo a 2, una cada vez, la tarea 5, que estaba `pendiente`, y la 3, que ya colgaba de 2 y así se reabre | en cada caso recibo 200 con `parent_id=2` y `status="pendiente"` |
| CA-300 | `POST /tasks` · RN-16 · RN-24 · P-15 · P-26 · HU-20-C10 | una cadena completada de 10 niveles | creo una subtarea de 10 | recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}` |
| CA-301 | `PUT /tasks/{id}` · RN-16 · RN-24 · P-15 · P-26 · HU-20-C10 | una cadena completada de 10 niveles; la tarea 11, principal, y la 12, subtarea de la 11, las dos `pendiente` | envío a `PUT /tasks/11`, uno cada vez, `{"title": "T", "parent_id": 10}` y `{"title": "T", "parent_id": 10, "status": "completada"}` | en cada caso recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}` |
| CA-302 | `PUT /tasks/{id}` · RN-17 · RN-24 · P-16 · P-26 · HU-20-C10 | dos casos: una cadena completada de 2 niveles y una cadena de 2 niveles, `pendiente` | en el primero, muevo la tarea 1 a 2; en el segundo, envío `{"title": "T", "parent_id": 2, "status": "completada"}` a `PUT /tasks/1` | en cada caso recibo 409 con `{"detail": "Una tarea no puede colgar de sí misma ni de sus descendientes"}` |
| CA-303 | `PUT /tasks/{id}` · RN-24 · P-02 · P-26 · HU-20-C10 | existe solo la tarea 1, `completada` | muevo la tarea 999 a 1 | recibo 404 con `{"detail": "Tarea no encontrada"}`, no 409 |
| CA-304 | `PUT /tasks/{id}` · RN-24 · HU-20-C11 | los datos anteriores, también al empezar cada caso | envío `{"title": "T", "parent_id": P, "status": "completada"}` a `PUT /tasks/1`, con P = 4, `completada`, y 5, `pendiente` | en cada caso recibo 200 con `parent_id=P` y `status="completada"` |
| CA-305 | `PUT /tasks/{id}` · RN-24 · HU-20-C12 | las tareas 1, `completada`, y 2, principal, `pendiente` y sin subtareas | envío `{"title": "T", "parent_id": 1, "status": "completada"}` a `PUT /tasks/2` | recibo 200 con `parent_id=1` y `status="completada"` |
| CA-306 | `PUT /tasks/{id}` · RN-24 · P-25 · HU-20-C12 | las tareas 1 y 2, principales y `completada` | envío `{"title": "T", "parent_id": 1, "status": "pendiente"}` a `PUT /tasks/2` | recibo 409 con `{"detail": "La tarea padre está completada"}` |
| CA-307 | `PUT /tasks/{id}` · RN-24 · P-24 · HU-20-C2 · HU-20-C12 | las tareas 1, `completada`, y 2, principal y `pendiente`, con su subtarea 3, `pendiente` | envío `{"title": "T", "parent_id": 1, "status": "completada"}` a `PUT /tasks/2` | recibo 409 con `{"detail": "La tarea tiene descendientes sin completar"}` |
| CA-308 | `PUT /tasks/{id}` · RN-09 · RN-24 · P-25 · P-30 · HU-20-C13 | dos casos: la tarea 1 y su subtarea 2, las dos `completada`; y las tareas 1 y 2, principales y `completada`, con la 3, `completada`, subtarea de la 1 | en el primero, envío `{"title": "Nuevo", "parent_id": 1}`, sin `status`, a `PUT /tasks/2`; en el segundo, `{"title": "Nuevo", "parent_id": 2}`, sin `status`, a `PUT /tasks/3` | en cada caso recibo 409 con `{"detail": "La tarea padre está completada"}` |
| CA-309 | `PUT /tasks/{id}` · RN-09 · RN-24 · P-30 · HU-20-C12 · HU-20-C13 | la tarea 1 y su subtarea 2, las dos `completada` | envío `{"title": "Nuevo"}`, sin `parent_id` ni `status`, a `PUT /tasks/2` | recibo 200 con `title="Nuevo"`, `parent_id=null` y `status="pendiente"` |

### Completar todo de una vez

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-310 | `POST /tasks/{id}/complete` · RN-25 · P-27 · HU-21-C1 | el fichero de datos contiene el trabajo de ejemplo; arranco la aplicación | completo todo en 1 | recibo 200 con la tarea 1, cuyo `subtasks` contiene la 2 y la 3, en ese orden; el de la 2, solo la 4; el de la 4, solo la 5; y los de la 3 y la 5 son `[]`. Las cinco tienen `status="completada"`, exactamente `subtasks` y los ocho campos de `Task`, y los demás datos del fichero |
| CA-311 | `POST /tasks/{id}/complete` · RN-22 · RN-25 · HU-21-C1 | el árbol de ejemplo y he completado todo en 1, con respuesta 200 | pido `GET /tasks/1/tree` | recibo 200 con un cuerpo igual al de la respuesta que recibí al completar |
| CA-312 | `POST /tasks/{id}/complete` · RN-25 · HU-21-C2 | la tarea 1, principal; la 2, con todos los datos y `parent_id=1`; la 3, subtarea de la 2; y la 4, principal; he completado todo en 2, con respuesta 200 | pido `GET /tasks` | recibo 200 y las cuatro tareas: la 1 y la 4, sin cambios, y la 2 y la 3, con `status="completada"` y los demás datos sin cambios |
| CA-313 | `POST /tasks/{id}/complete` · RN-12 · RN-13 · RN-28 · HU-21-C1 | una cadena de 3 niveles, he completado todo en 1 y se reinicia la aplicación | pido `GET /tasks` | recibo 200 y las tareas 1, 2 y 3, las tres con `status="completada"` y sus demás datos sin cambios |
| CA-314 | `POST /tasks/{id}/complete` · RN-28 · P-28 · HU-21-C3 | una cadena de 3 niveles y el guardado falla | completo todo en 1 | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-315 | `POST /tasks/{id}/complete` · RN-28 · HU-21-C3 | una cadena de 3 niveles, creada con la API, y el guardado admite 1 byte más: cabe completar una tarea, pero no las tres | completo todo en 1 | recibo 500 y nada cambia |
| CA-316 | `POST /tasks/{id}/complete` · RN-04 · P-02 · HU-21-C4 | existe solo la tarea 1 | completo todo en 999 | recibo 404 con `{"detail": "Tarea no encontrada"}` y nada cambia |
| CA-317 | `POST /tasks/{id}/complete` · P-10 · HU-04-C10 · HU-21-C4 | — | completo todo en `abc` | recibo 422 en JSON, con errores con el formato de P-10 y `loc=["path", "id"]` |
| CA-318 | `POST /tasks/{id}/complete` · RN-25 · HU-21-C6 | los datos anteriores, con una tarea más en el fichero: la 6, `pendiente`, subtarea de la 3, con `ultimo_id=6` | completo todo en 2 | recibo 200 con la tarea 2, que contiene la 3, que contiene la 6, las tres con `status="completada"` |
| CA-319 | `POST /tasks/{id}/complete` · RN-25 · HU-21-C1 | los datos anteriores | completo todo en 1, que ya estaba completada | recibo 200 con la tarea 1, que contiene la 2, que contiene la 3, las tres con `status="completada"` |
| CA-320 | `POST /tasks/{id}/complete` · RN-25 · HU-21-C7 | el fichero de datos contiene `{"tareas": [{"id": 1, "title": "A", "status": "completada"}, {"id": 2, "title": "B", "status": "completada", "parent_id": 1}]}`; arranco la aplicación | completo todo en 1 | recibo 200 con la tarea 1, que contiene la 2, las dos con `status="completada"`, y nada cambia |
| CA-370 | `POST /tasks/{id}/complete` · RN-02 · RN-14 · RN-25 · HU-21-C2 | existían las tareas 1 y 2, principales, y he eliminado la 2; he completado todo en 1, con respuesta 200, y se reinicia la aplicación | envío `{"title": "Z"}` a `POST /tasks` | recibo 201 con `id=3` |

### Crear varias subtareas a la vez

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-321 | `POST /tasks/{id}/subtasks` · RN-26 · P-27 · HU-22-C1 | existe solo la tarea 1 | envío a 1 la lista `[{"title": "A"}, {"title": "B"}, {"title": "C"}]` | recibo 201 y un array con exactamente tres tareas, "A", "B" y "C", en ese orden, con `id` igual a 2, 3 y 4, y `parent_id=1` |
| CA-322 | `POST /tasks/{id}/subtasks` · RN-26 · HU-22-C1 | existe solo la tarea 1 y he enviado a 1 la lista `[{"title": "A"}, {"title": "B"}]`, con respuesta 201 | pido `GET /tasks` | recibo 200 y las tareas 1, 2 y 3: la 1, sin cambios, y las otras dos, iguales, campo a campo, a las de la respuesta 201 |
| CA-323 | `POST /tasks/{id}/subtasks` · RN-12 · RN-28 · HU-22-C1 | existe solo la tarea 1 | envío a 1 la lista `[{"title": "A"}, {"title": "B"}]` | el fichero de datos tiene `ultimo_id=3` y exactamente las tareas 1, 2 y 3, la 2 y la 3 con `parent_id=1` |
| CA-324 | `POST /tasks/{id}/subtasks` · RN-01 · RN-26 · HU-22-C2 | existe solo la tarea 1 | envío a 1 una lista con `{"title": "A"}` y todos los datos | recibo 201; la primera tiene `title="A"` y los valores por defecto, salvo `parent_id=1`; la segunda, los seis valores enviados y `parent_id=1` |
| CA-325 | `POST /tasks/{id}/subtasks` · RN-18 · RN-26 · P-11 · HU-22-C2 · HU-22-C9 | existe solo la tarea 1 | envío a 1 la lista `[{"id": 50, "title": " A ", "effort_hours": "2.5", "assigned_to": " Ana ", "color": "rojo"}]` | recibo 201 y una tarea con exactamente los ocho campos de `Task`, con `id=2`, `title=" A "`, `effort_hours` igual al número `2.5` y `assigned_to="Ana"` |
| CA-326 | `POST /tasks/{id}/subtasks` · RN-07 · RN-26 · HU-22-C2 · HU-22-C3 | existe solo la tarea 1 | envío a 1 la lista `[{"title": "A"}, X]`, con X, uno cada vez: `{}`, `{"title": "   "}`, `{"title": "\ud800"}`, `{"title": "B", "priority": "urgente"}`, `{"title": "B", "status": "cancelada"}`, `{"title": "B", "effort_hours": -1}` y `{"title": "B", "assigned_to": 123}` | en cada caso recibo 422 con un solo `loc`, `["body", 1, F]`, con F igual a `title`, `title`, `title`, `priority`, `status`, `effort_hours` y `assigned_to` |
| CA-327 | `POST /tasks/{id}/subtasks` · RN-07 · RN-26 · P-10 · HU-22-C3 | existe solo la tarea 1 | envío a 1 la lista `[{"title": "A", "priority": "urgente"}, {"title": "B"}, {"effort_hours": -1}]` | recibo 422, con errores con el formato de P-10 y exactamente estos `loc`, en cualquier orden: `["body", 0, "priority"]`, `["body", 2, "title"]` y `["body", 2, "effort_hours"]` |
| CA-328 | `POST /tasks/{id}/subtasks` · RN-04 · RN-26 · HU-22-C3 | existe solo la tarea 1 | envío a 1 la lista `[{"title": "A"}, {"description": "Sin título"}]` | recibo 422 y nada cambia |
| CA-329 | `POST /tasks/{id}/subtasks` · RN-02 · RN-26 · HU-22-C3 | existe solo la tarea 1 y se ha rechazado con 422 la lista de CA-328 | envío `{"title": "B"}` a `POST /tasks` | recibo 201 con `id=2` |
| CA-330 | `POST /tasks/{id}/subtasks` · P-10 · HU-22-C3 | existe solo la tarea 1 | envío a 1 la lista `[{"title": "A"}, 1]` | recibo 422 con errores con el formato de P-10 y `loc=["body", 1]` |
| CA-331 | `POST /tasks/{id}/subtasks` · RN-04 · RN-26 · P-02 · HU-22-C4 | existe solo la tarea 1 | envío a 999 la lista `[{"title": "A"}]` | recibo 404 con `{"detail": "Tarea no encontrada"}` y nada cambia |
| CA-332 | `POST /tasks/{id}/subtasks` · RN-16 · RN-26 · HU-22-C5 | una cadena de 9 niveles | envío a 9 la lista `[{"title": "A"}, {"title": "B"}]` | recibo 201 y las tareas 10 y 11, con `parent_id=9` |
| CA-333 | `POST /tasks/{id}/subtasks` · RN-04 · RN-16 · RN-26 · P-15 · HU-22-C5 | una cadena de 10 niveles | envío a 10 la lista `[{"title": "A"}, {"title": "B"}]` | recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}` y nada cambia |
| CA-334 | `POST /tasks/{id}/subtasks` · RN-04 · RN-24 · RN-26 · P-25 · HU-22-C6 | existe solo la tarea 1, `completada` | envío a 1 la lista `[{"title": "A", "status": "completada"}, {"title": "B"}]` | recibo 409 con `{"detail": "La tarea padre está completada"}` y nada cambia |
| CA-335 | `POST /tasks/{id}/subtasks` · RN-24 · RN-26 · HU-22-C6 | existe solo la tarea 1, `completada` | envío a 1 la lista `[{"title": "A", "status": "completada"}, {"title": "B", "status": "completada"}]` | recibo 201 y las tareas 2 y 3, con `parent_id=1` y `status="completada"` |
| CA-336 | `POST /tasks/{id}/subtasks` · RN-28 · P-28 · HU-22-C7 | existe solo la tarea 1 y el guardado falla | envío a 1 la lista `[{"title": "A"}, {"title": "B"}]` | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-337 | `POST /tasks/{id}/subtasks` · RN-28 · HU-22-C7 | existe solo la tarea 1 y el guardado admite 5000 bytes más: caben las dos primeras tareas de la lista, pero no la tercera | envío a 1 una lista con `{"title": "A"}`, `{"title": "B"}` y `{"title": "C", "description": D}`, con D igual a 10 000 letras `a` | recibo 500 y nada cambia |
| CA-338 | `POST /tasks/{id}/subtasks` · RN-02 · RN-28 · HU-22-C7 | existe solo la tarea 1, ha fallado el guardado al enviar a 1 la lista `[{"title": "A"}, {"title": "B"}]` y el guardado ya no falla | envío `{"title": "C"}` a `POST /tasks` | recibo 201 con `id=2` |
| CA-339 | `POST /tasks/{id}/subtasks` · RN-04 · P-10 · HU-22-C8 | existe solo la tarea 1 | envío a 1 la lista `[]` | recibo 422, con errores con el formato de P-10 y `loc=["body"]`, y nada cambia |
| CA-340 | `POST /tasks/{id}/subtasks` · P-10 · HU-04-C10 · HU-22-C2 | existe solo la tarea 1 | envío a `POST /tasks/1/subtasks`, uno cada vez: una petición sin cuerpo y, con `Content-Type: application/json`, los textos `{"title": "A"}` y `[{"title": ` | en cada caso recibo 422 en JSON, con errores con el formato de P-10 y un `loc` que empieza por `"body"` |
| CA-341 | `POST /tasks/{id}/subtasks` · HU-04-C10 · HU-22-C2 | existe solo la tarea 1 | envío a `POST /tasks/1/subtasks`, con `Content-Type: application/json`, el cuerpo `[{"title": "X"}]` con el byte `0xFF` en lugar de la X | recibo 400 con `{"detail": "There was an error parsing the body"}` |
| CA-342 | `POST /tasks/{id}/subtasks` · RN-26 · HU-22-C9 | existen solo las tareas 1 y 2, principales, también al empezar cada caso | envío a 1 la lista `[{"title": "A", "parent_id": V}]`, con V = `2`, `999`, `null`, `"abc"`, `1.5` y `true` | en cada caso recibo 201 y la tarea 3, con `parent_id=1` |
| CA-343 | `POST /tasks/{id}/subtasks` · RN-07 · P-26 · HU-22-C10 | existe solo la tarea 1 | envío a 999 la lista `[{"title": "A"}, {}]` | recibo 422 con `loc=["body", 1, "title"]`, no 404 |
| CA-344 | `POST /tasks/{id}/subtasks` · RN-16 · RN-24 · P-15 · P-26 · HU-22-C10 | una cadena completada de 10 niveles | envío a 10 la lista `[{"title": "A"}]` | recibo 409 con `{"detail": "Se supera el máximo de 10 niveles"}` |
| CA-345 | `POST /tasks/{id}/subtasks` · P-10 · HU-04-C10 · HU-22-C10 | — | envío a `abc`, una cada vez, las listas `[{"title": "A"}]` y `[{}]` | en cada caso recibo 422 en JSON, con errores con el formato de P-10; en el primero, solo con `loc=["path", "id"]`; en el segundo, con `["path", "id"]` y `["body", 0, "title"]` |
| CA-346 | `POST /tasks/{id}/subtasks` · RN-28 · HU-22-C11 | el fichero de datos contiene 2000 tareas principales, de la 1 a la 2000, con `ultimo_id=2000`; arranco la aplicación | envío a 1, a la vez, ocho listas de cinco tareas, las 40 con títulos distintos, como describe la sección 8, y después pido `GET /tasks` | las ocho respuestas son 201; los cinco `id` de cada una son consecutivos, en el orden de su lista; los 40 `id` son, sin repetir, del 2001 al 2040; y `GET /tasks` contiene 2040 tareas, con las 40 nuevas iguales a las de las respuestas |
| CA-347 | `POST /tasks/{id}/subtasks` · RN-12 · RN-28 · HU-22-C11 | el fichero de CA-346; arranco la aplicación y he enviado a 1, a la vez, las ocho listas de CA-346 | leo el fichero de datos | tiene `ultimo_id=2040` y exactamente las tareas 1 a 2040, con las 40 nuevas iguales a las de las respuestas |
| CA-368 | `POST /tasks/{id}/subtasks` · RN-02 · RN-14 · RN-26 · HU-22-C1 | existían las tareas 1 y 2, principales, y he eliminado la 2 | envío a 1 la lista `[{"title": "A"}]` | recibo 201 y una sola tarea, con `id=3` |

### Duplicar una tarea

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-348 | `POST /tasks/{id}/duplicate` · RN-27 · P-27 · HU-23-C1 · HU-23-C8 | la rama de ejemplo | duplico la tarea 1 | recibo 201 con la tarea 5, "A", con `parent_id=null`, cuyo `subtasks` contiene la 6, "B", y la 7, "D", en ese orden y con `parent_id=5`; el de la 6 contiene solo la 8, "C", con `parent_id=6`; y los de la 7 y la 8 son `[]`. Cada tarea tiene exactamente `subtasks` y los ocho campos de `Task` |
| CA-349 | `POST /tasks/{id}/duplicate` · RN-27 · HU-23-C8 | la tarea 1; sus subtareas 2, "B", y 3, "C"; la 4, "D", subtarea de la 3; y la 5, "E", subtarea de la 2 | duplico la tarea 1 | recibo 201 con la tarea 6, cuyas subtareas son la 7, "B", y la 8, "C"; la 9, "D", es subtarea de la 8, y la 10, "E", de la 7 |
| CA-350 | `POST /tasks/{id}/duplicate` · RN-22 · RN-27 · HU-23-C1 | la rama de ejemplo y he duplicado la tarea 1, con respuesta 201 | pido `GET /tasks/5/tree` | recibo 200 con un cuerpo igual al de la respuesta que recibí al duplicar |
| CA-351 | `POST /tasks/{id}/duplicate` · RN-27 · HU-23-C4 | la rama de ejemplo y he duplicado la tarea 1, con respuesta 201 | pido `GET /tasks` | recibo 200 y ocho tareas, de la 1 a la 8; las cuatro primeras, iguales, campo a campo, a las respuestas que recibí al crearlas |
| CA-352 | `POST /tasks/{id}/duplicate` · RN-27 · HU-23-C2 | el fichero de datos contiene el trabajo de ejemplo; arranco la aplicación | duplico la tarea 1 | recibo 201 y las cinco copias, de la 7 a la 11, tienen `status="pendiente"` y `effort_hours` igual a 2, 3, 1.5, 0.5 y 1, en ese orden de `id` |
| CA-353 | `POST /tasks/{id}/duplicate` · RN-27 · HU-23-C2 | existe solo la tarea 1, con todos los datos | duplico la tarea 1 | recibo 201 con `id=2`, `status="pendiente"`, `parent_id=null`, `subtasks=[]` y los otros cinco valores iguales a los de la tarea 1 |
| CA-354 | `POST /tasks/{id}/duplicate` · RN-27 · HU-23-C3 | la rama de ejemplo | duplico la tarea 2 | recibo 201 con la tarea 5, "B", con `parent_id=1`, y su `subtasks` contiene solo la 6, "C", con `parent_id=5` |
| CA-355 | `POST /tasks/{id}/duplicate` · RN-16 · RN-27 · HU-23-C3 | una cadena de 10 niveles | duplico la tarea 2 | recibo 201 con la tarea 11, con `parent_id=1`, y las otras ocho copias anidadas, cada una dentro de la anterior |
| CA-356 | `POST /tasks/{id}/duplicate` · RN-12 · RN-13 · RN-28 · HU-23-C1 | la rama de ejemplo, he duplicado la tarea 1 con respuesta 201 y se reinicia la aplicación | pido `GET /tasks/5/tree` | recibo 200 con un cuerpo igual al de la respuesta que recibí al duplicar |
| CA-357 | `POST /tasks/{id}/duplicate` · RN-02 · RN-27 · HU-23-C1 | la rama de ejemplo y he duplicado la tarea 1, con respuesta 201 | envío `{"title": "Z"}` a `POST /tasks` | recibo 201 con `id=9` |
| CA-358 | `POST /tasks/{id}/duplicate` · RN-28 · P-28 · HU-23-C5 | la rama de ejemplo y el guardado falla | duplico la tarea 1 | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-359 | `POST /tasks/{id}/duplicate` · RN-28 · HU-23-C5 | las tareas 1; 2, subtarea de la 1; y 3, subtarea de la 2, con una `description` de 10 000 letras `a`; el guardado admite 5000 bytes más: caben las dos primeras copias, pero no la tercera | duplico la tarea 1 | recibo 500 y nada cambia |
| CA-360 | `POST /tasks/{id}/duplicate` · RN-02 · RN-28 · HU-23-C5 | la rama de ejemplo, ha fallado el guardado al duplicar la tarea 1 y el guardado ya no falla | envío `{"title": "Z"}` a `POST /tasks` | recibo 201 con `id=5` |
| CA-361 | `POST /tasks/{id}/duplicate` · RN-04 · P-02 · HU-23-C6 | existe solo la tarea 1 | duplico la tarea 999 | recibo 404 con `{"detail": "Tarea no encontrada"}` y nada cambia |
| CA-362 | `POST /tasks/{id}/duplicate` · P-10 · HU-04-C10 · HU-23-C6 | — | duplico la tarea `abc` | recibo 422 en JSON, con errores con el formato de P-10 y `loc=["path", "id"]` |
| CA-363 | `POST /tasks/{id}/duplicate` · RN-04 · RN-27 · P-25 · HU-23-C7 | la tarea 1 y su subtarea 2, las dos `completada` | duplico la tarea 2 | recibo 409 con `{"detail": "La tarea padre está completada"}` y nada cambia |
| CA-364 | `POST /tasks/{id}/duplicate` · RN-27 · HU-23-C2 · HU-23-C7 | la tarea 1, principal, y su subtarea 2, las dos `completada` | duplico la tarea 1 | recibo 201 con la tarea 3, que contiene la 4, las dos con `status="pendiente"` |
| CA-365 | `POST /tasks/{id}/duplicate` · RN-24 · RN-27 · HU-20-C9 · HU-23-C7 | los datos anteriores | duplico la tarea 3, cuyo padre está `pendiente`, aunque la 1 esté `completada` | recibo 201 con `id=6`, `parent_id=2` y `status="pendiente"` |
| CA-369 | `POST /tasks/{id}/duplicate` · RN-02 · RN-14 · RN-27 · HU-23-C1 | existían las tareas 1 y 2, principales, y he eliminado la 2 | duplico la tarea 1 | recibo 201 con `id=3` |

### Documentación interactiva

Todos piden `GET /openapi.json`, como indica la sección 5.9.

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-195 | `/docs` · sección 5.9 · HU-11-C4 · HU-11-C5 · HU-12-C5 · HU-14-C5 · HU-16-C7 · HU-17-C5 · HU-18-C5 · HU-19-C1 · HU-21-C1 · HU-22-C1 · HU-23-C1 | — | pido el esquema | `/tasks`, `/tasks/{id}`, `/tasks/{id}/subtasks`, `/tasks/{id}/ancestors`, `/tasks/{id}/progress`, `/tasks/{id}/tree`, `/tasks/summary`, `/tasks/{id}/complete` y `/tasks/{id}/duplicate` tienen exactamente las trece operaciones de la sección 5.9, cada una con exactamente los códigos de su tabla |
| CA-196 | `/docs` · sección 5.9 · HU-11-C1 | — | pido el esquema | `TaskCreate` tiene exactamente los siete campos de entrada de la sección 4 y `Task`, los ocho de salida, los dos con `parent_id` |
| CA-197 | `/docs` · sección 5.9 · P-14 · P-15 · P-16 · P-24 · P-25 · HU-11-C4 · HU-11-C5 · HU-12-C5 · HU-12-C6 · HU-20-C2 · HU-20-C3 · HU-20-C4 · HU-22-C5 · HU-22-C6 · HU-23-C7 | — | pido el esquema | la respuesta 409 contiene, en `POST /tasks`, los textos de P-15 y P-25; en `PUT /tasks/{id}`, los de P-15, P-16, P-24 y P-25; en `DELETE /tasks/{id}`, el de P-14; en `POST /tasks/{id}/subtasks`, los de P-15 y P-25; y en `POST /tasks/{id}/duplicate`, el de P-25 |
| CA-198 | `/docs` · sección 5.9 · HU-11-C2 | — | pido el esquema | el ejemplo de `TaskCreate` tiene sus siete campos, con `parent_id=null`, y el de `Task`, sus ocho campos |
| CA-199 | `/docs` · sección 5.9 · P-18 · HU-15-C1 | — | pido el esquema | `DELETE /tasks/{id}` tiene el parámetro `cascade`, en la consulta, no obligatorio, de tipo `boolean` y con `false` por defecto |
| CA-243 | `/docs` · sección 5.9 · HU-16-C1 · HU-16-C2 · HU-16-C3 | — | pido el esquema | `GET /tasks` tiene exactamente los parámetros `status`, `priority`, `assigned_to`, `root` y `q`, los cinco en la consulta y no obligatorios |
| CA-244 | `/docs` · sección 5.9 · HU-16-C1 · HU-16-C2 | — | pido el esquema | en `GET /tasks`, el esquema de `status` contiene los cuatro estados; el de `priority`, las cuatro prioridades; y el de `root` es de tipo `boolean`, con `false` por defecto |
| CA-256 | `/docs` · sección 5.9 · P-20 · HU-17-C1 | — | pido el esquema | la respuesta 200 de `GET /tasks/{id}/progress` tiene exactamente los campos `total_descendants`, `descendants_by_status`, `completed_percentage`, `total_hours` y `pending_hours` |
| CA-265 | `/docs` · sección 5.9 · P-21 · HU-18-C1 | — | pido el esquema | la respuesta 200 de `GET /tasks/{id}/tree` tiene exactamente los ocho campos de `Task` y `subtasks`, un array cuyos elementos tienen ese mismo esquema; si ese esquema lleva un ejemplo, el ejemplo incluye `subtasks` |
| CA-278 | `/docs` · sección 5.9 · P-22 · HU-19-C1 | — | pido el esquema | la respuesta 200 de `GET /tasks/summary` tiene exactamente los campos `by_status` y `by_person`; cada grupo de `by_status`, `tasks` y `hours`; y los elementos de `by_person`, `assigned_to`, `tasks` y `hours` |
| CA-366 | `/docs` · sección 5.9 · RN-26 · HU-22-C1 · HU-22-C8 · HU-22-C9 | — | pido el esquema | el cuerpo de `POST /tasks/{id}/subtasks` es obligatorio y es un array con `minItems` igual a 1; sus elementos tienen exactamente los campos `title`, `description`, `priority`, `effort_hours`, `status` y `assigned_to`, y solo `title` es obligatorio; si ese esquema lleva un ejemplo, el ejemplo no incluye `parent_id` |
| CA-367 | `/docs` · sección 5.9 · P-27 · HU-21-C1 · HU-22-C1 · HU-23-C1 | — | pido el esquema | la respuesta 200 de `POST /tasks/{id}/complete` y la 201 de `POST /tasks/{id}/duplicate` tienen el mismo esquema que la 200 de `GET /tasks/{id}/tree`, y ninguna de las dos operaciones tiene cuerpo de entrada; la 201 de `POST /tasks/{id}/subtasks` es un array de `Task` |

## 8. Requisitos no funcionales

- Interfaz de pruebas, en `app/storage.py`:
  - `storage.RUTA_DB`: ruta del fichero de datos (`db/tareas.json`).
  - `storage.reset()`: reinicia el estado. Las pruebas la usan para empezar
    desde cero.
  - `storage.cargar()`: carga los datos desde `storage.RUTA_DB`. Las pruebas la
    usan para comprobar la carga inicial.
  - Las pruebas que crean tareas DEBEN cambiar `storage.RUTA_DB` por una ruta
    temporal: cada guardado DEBE usar el valor que tenga en ese momento.
  - `storage.reset()` deja la lista vacía y hace que el siguiente `id` sea el 1.
    No lee ni modifica el fichero de datos (P-04).
  - `storage.cargar()` lee la ruta que tenga `storage.RUTA_DB` en ese momento y
    sustituye el estado en memoria por el del fichero, según RN-13, con los
    nombres de persona corregidos según RN-18. Si no puede, lanza una excepción
    con el texto
    `No se ha podido cargar <ruta>: <motivo>` (P-12). Si una tarea no es válida,
    el motivo nombra el campo incorrecto. Nunca escribe en el fichero.
  - La carga ocurre solo al arrancar la aplicación: importar `app` NO lee ni
    escribe el fichero de datos.
  - Arrancar la aplicación en una prueba es abrir `TestClient(app)` como gestor
    de contexto (`with`). "El arranque falla" significa que al abrirlo se lanza
    una excepción. Toda prueba DEBE fijar antes una ruta temporal en
    `storage.RUTA_DB`, para que ninguna lea ni escriba `db/tareas.json`.
  - Reiniciar la aplicación en una prueba es cerrar ese `TestClient`, llamar a
    `storage.reset()` y abrir otro con la misma `storage.RUTA_DB`.
  - Fallo de guardado provocado: con las tareas ya guardadas, la prueba limita
    el tamaño máximo de los ficheros que puede escribir el proceso
    (`RLIMIT_FSIZE`, con `resource.setrlimit`) al tamaño que tiene en ese momento
    el fichero de datos. Guardar una tarea más supera el límite, y el sistema
    corta la escritura a la mitad con un error, como con el disco lleno. La
    prueba cambia solo el límite blando, únicamente durante la petición que debe
    fallar, y lo restaura siempre. No depende de cómo guarde `storage`. En
    Windows no existe ese límite: allí estas pruebas se omiten.
  - Al modificar o eliminar, el fichero nuevo puede ocupar menos que el actual,
    así que ese límite no bastaría: en esas pruebas se fija en 1 byte. También
    al crear la primera tarea si el fichero de datos no existe, porque no hay un
    tamaño actual. Y al completar todo, si el CA dice "el guardado falla".
  - "El guardado admite N bytes más" usa ese mismo límite, fijado en el tamaño
    actual del fichero de datos más N. Así cabe una parte del cambio, pero no
    entero, y la prueba detecta si se guarda más de una vez (RN-28). El fichero
    tiene que haberlo escrito antes la propia aplicación.
  - Peticiones a la vez (CA-346 y CA-347): ocho hilos usan la misma aplicación, ya
    arrancada una sola vez, y esperan en una barrera antes de enviar cada uno su
    lista. Las 2000 tareas previas alargan cada guardado, de modo que, si comprobar
    y guardar no fueran indivisibles, las peticiones se mezclarían. El resultado
    esperado no depende de qué lista llegue primero.
  - Importar la aplicación en un proceso nuevo es ejecutar `import app.main` con
    el mismo intérprete, con la carpeta temporal como directorio de trabajo y la
    raíz del proyecto en `PYTHONPATH`. Así, la ruta relativa `db/tareas.json`
    apunta a la carpeta temporal.
- Persistencia: provisional, en el fichero JSON de RN-12.
- Arranque: la aplicación carga las tareas del fichero de datos (RN-13, P-07).
  También lo hace en las recargas automáticas de `fastapi dev`.
- Entrega: el humano escribe el `README.md` y prepara el .zip. El definitivo no
  lleva `.venv` ni `.git`, y su `db/tareas.json` no tiene tareas. El .zip se
  genera con `git archive --format=zip` y DEBE incluir la carpeta `db/`. El
  humano repite CA-82 y CA-84 con el definitivo.
- Autenticación: N/A.
- Entorno: Python 3.13 o 3.14. La aplicación DEBE arrancar con `fastapi dev`.
- Idioma: los mensajes propios de la API están en español. Los errores 422 usan
  el formato de la sección 5.6 y PUEDEN llevar el texto estándar de FastAPI, en
  inglés.

## 9. Preguntas abiertas

No queda ninguna abierta. El humano decidió P-01 a P-06 el 2026-12-29, y P-07
al aprobar HU-05 y el sprint 2. P-08 a P-12 se decidieron el 2026-12-29 en la
sesión principal, por delegación expresa del humano. P-13 a P-19, del sprint 3,
las decidió el humano el 2026-12-29, y P-20 a P-23, del sprint 4, y P-24 a P-30,
del sprint 5, el 2026-12-30.

- [x] **P-01:** ¿cómo se representa una tarea sin asignar? *Decisión:*
  `assigned_to` es `null`. Afecta a CA-01 y CA-02.
- [x] **P-02:** ¿qué texto avisa de que una tarea no existe? *Decisión:* 404 con
  `{"detail": "Tarea no encontrada"}`. Afecta a CA-11.
- [x] **P-03:** ¿en qué orden se listan las tareas? *Decisión:* en orden
  creciente de `id`, que es el de creación. Afecta a CA-13.
- [x] **P-04:** ¿`storage.reset()` borra también el fichero de datos?
  *Decisión:* no, solo reinicia el estado en memoria, para que las pruebas no
  puedan borrar datos por accidente. No afecta al usuario.
- [x] **P-05:** *Sustituida por P-07 (sprint 2).* ¿Qué pasa al arrancar si el fichero ya contiene tareas, mientras
  HU-05 está pendiente? *Decisión:* no se cargan. La aplicación empieza vacía y
  la primera tarea que se crea sustituye el contenido del fichero, por lo que
  **las tareas de la sesión anterior se pierden**. Es una excepción temporal
  hasta HU-05, prevista para el sprint 2 (aún sin planificar).
- [x] **P-06:** ¿con qué código y qué texto se avisa de que la tarea no se ha
  podido guardar? *Decisión:* 500 con
  `{"detail": "No se ha podido guardar la tarea"}`, porque el fallo es del
  servidor y no de los datos enviados. Afecta a CA-16.
- [x] **P-07:** ¿qué pasa al arrancar si el fichero ya contiene tareas?
  *Decisión:* se cargan todas y los `id` continúan donde iban (HU-05). Sustituye
  a P-05. Afecta a CA-37.
- [x] **P-08:** ¿cómo se conserva el último `id` asignado, para no reutilizar el
  de una tarea eliminada? *Decisión:* con una clave nueva y opcional en el
  fichero de datos, `ultimo_id`. Si falta o es menor que el mayor `id`, se usa el
  mayor `id`. Afecta a CA-02, CA-07, CA-15, CA-47, CA-48, CA-49, CA-71,
  CA-89, CA-108, CA-113 y CA-368 a CA-370.
- [x] **P-09:** ¿con qué código y qué texto se avisa de que no se ha podido
  guardar una modificación o una eliminación? *Decisión:* 500, como al crear. Al
  modificar, el mismo texto que al crear; al eliminar,
  `{"detail": "No se ha podido eliminar la tarea"}`. Afecta a CA-61 y CA-73.
- [x] **P-10:** ¿qué contiene un error 422? *Decisión:* el formato estándar de
  FastAPI reducido a `type`, `loc` y `msg`, sin repetir el dato recibido, porque
  algunos datos no válidos no se pueden escribir en la respuesta. Afecta a
  CA-34, CA-35, CA-36, CA-90, CA-95, CA-102, CA-103 y CA-118.
- [x] **P-11:** ¿se aceptan como horas valores que se podrían convertir en un
  número, como `"2.5"` o `true`? *Decisión:* un texto que represente un número
  decimal, sí, con la regla de la sección 4 (HU-04-C11); `true` y `false`, no
  (HU-04-C4). Ningún otro campo se convierte. Difiere del supuesto inicial de la
  versión 2.0, que rechazaba también los textos. Afecta a CA-28, CA-85, CA-86,
  CA-87, CA-88, CA-100 y CA-101.
- [x] **P-12:** ¿con qué texto se explica que no se ha podido cargar el fichero?
  *Decisión:* `No se ha podido cargar <ruta>: <motivo>`, que se ve en la consola
  al arrancar. Afecta a CA-41, CA-43, CA-44, CA-46 y CA-106 a CA-110.
- [x] **P-13:** ¿con qué texto se avisa de que el padre no existe? *Decisión:* 422
  con el formato de la sección 5.6, `type` igual a `value_error`, `loc` igual a
  `["body", "parent_id"]` y `msg` igual a `La tarea padre no existe`. Afecta a
  CA-125, CA-128, CA-150 y CA-158.
- [x] **P-14:** ¿con qué texto se rechaza eliminar una tarea con subtareas?
  *Decisión:* 409 con `{"detail": "La tarea tiene subtareas"}`. Afecta a CA-164,
  CA-174 y CA-197.
- [x] **P-15:** ¿con qué texto se avisa de que se pasa del nivel 10? *Decisión:*
  409 con `{"detail": "Se supera el máximo de 10 niveles"}`, igual al crear y al
  mover. Afecta a CA-130, CA-152, CA-153, CA-197, CA-202, CA-300, CA-301, CA-333 y
  CA-344.
- [x] **P-16:** ¿con qué texto se avisa de un ciclo? *Decisión:* 409 con
  `{"detail": "Una tarea no puede colgar de sí misma ni de sus descendientes"}`.
  Afecta a CA-151, CA-155, CA-197 y CA-302.
- [x] **P-17:** si el padre no existe y además hay otros datos no válidos, ¿se
  avisa de todo a la vez? *Decisión:* no; el 422 señala solo los otros datos, y
  el padre se comprueba cuando estos son correctos. Afecta a CA-134 y CA-162.
- [x] **P-18:** ¿qué valores admite `cascade`, además de `true` y `false`?
  *Decisión:* los que FastAPI admite como booleano, sin distinguir mayúsculas:
  `1`, `yes`, `y`, `on` y `t` equivalen a `true`, y `0`, `no`, `n`, `off` y `f`,
  a `false`. Cualquier otro valor, también vacío, da 422. Desde el sprint 4 rige
  también el filtro `root` de `GET /tasks`. Afecta a CA-174, CA-182, CA-185,
  CA-199, CA-216, CA-217 y CA-220.
- [x] **P-19:** ¿con qué motivo se explica que las relaciones del fichero no son
  válidas? *Decisión:* uno de estos, detrás del texto de P-12:
  `parent_id: la tarea <id> tiene un padre que no existe`,
  `parent_id: la tarea <id> forma parte de un ciclo` o
  `parent_id: la tarea <id> supera el máximo de 10 niveles`. Si hay varias tareas
  afectadas, basta con señalar una; en un ciclo, una que esté dentro de él, no una
  que solo cuelgue de él. Si hay varios de estos problemas, se avisa del primero
  en este orden: padre inexistente, ciclo y máximo de niveles. Afecta a CA-137 a
  CA-140, CA-201 y CA-203 a CA-205.
- [x] **P-20:** ¿qué nombres y qué forma tienen los datos del progreso?
  *Decisión:* un objeto con `total_descendants`, `descendants_by_status` (un
  objeto con los cuatro estados como claves), `completed_percentage`,
  `total_hours` y `pending_hours`. Afecta a CA-245 a CA-252 y CA-256.
- [x] **P-21:** ¿cómo se llama en el árbol la lista de subtareas anidadas?
  *Decisión:* `subtasks`, como la ruta que ya existe. Afecta a CA-257 a CA-261 y
  CA-265.
- [x] **P-22:** ¿qué nombres y qué forma tienen los datos del resumen?
  *Decisión:* `by_status`, un objeto con los cuatro estados como claves, y
  `by_person`, un array, porque `null` no puede ser una clave en JSON. Cada grupo
  lleva `tasks` y `hours`, y cada persona, además, `assigned_to`. Afecta a CA-266
  a CA-272 y CA-274 a CA-278.
- [x] **P-23:** en el orden alfabético del resumen, ¿dónde va un espacio?
  *Decisión:* antes que cualquier letra: "Ana", "Ana María" y "Anabel". La
  posición de otros caracteres, como guiones, apóstrofos y cifras, no forma parte
  del contrato. Afecta a CA-277.
- [x] **P-24:** ¿con qué texto se rechaza completar una tarea que tiene
  descendientes sin completar? *Decisión:* 409 con
  `{"detail": "La tarea tiene descendientes sin completar"}`. Afecta a CA-197,
  CA-280, CA-281 y CA-307.
- [x] **P-25:** ¿con qué texto se rechaza dejar una tarea sin completar dentro de una
  completada? *Decisión:* 409 con `{"detail": "La tarea padre está completada"}`,
  igual al crear una o varias, al mover, al reabrir y al duplicar. Afecta a CA-197,
  CA-283, CA-287, CA-289, CA-306, CA-308, CA-334 y CA-363.
- [x] **P-26:** si coinciden varios motivos de rechazo, ¿de cuál se avisa?
  *Decisión:* del primero en este orden. Al crear y al modificar, el estado
  completado va detrás de todos los que ya había, con el ciclo antes que el máximo
  de niveles; sus dos textos nunca coinciden, porque uno exige que la tarea quede
  completada y el otro, que no. Al crear varias subtareas: datos no válidos (422),
  padre inexistente (404), máximo de niveles (409) y padre completado (409). Afecta
  a CA-300 a CA-303 y CA-343 a CA-344.
- [x] **P-27:** ¿qué forma tienen la entrada y la respuesta de las operaciones con
  varias tareas? *Decisión:* completar todo (200) y duplicar (201) devuelven el
  árbol, como en `GET /tasks/{id}/tree`. Crear varias subtareas recibe directamente
  la lista y devuelve la lista de las tareas creadas (201), en el mismo orden. Afecta
  a CA-310, CA-321, CA-348 y CA-367.
- [x] **P-28:** ¿con qué código y qué texto se avisa de que no se ha podido guardar
  una de esas operaciones? *Decisión:* 500 con
  `{"detail": "No se ha podido guardar la tarea"}`, como al crear. Afecta a CA-314,
  CA-336 y CA-358.
- [x] **P-29:** ¿se corrigen los cuatro límites conocidos que contradecían a esta
  spec? *Decisión:* no; se aceptan y se describen en la sección 5.16. No afecta a
  ningún CA.
- [x] **P-30:** modificar sin `status` una subtarea completada dentro de un padre
  completado se rechaza (HU-20-C13). ¿También si tampoco se envía `parent_id`?
  *Decisión:* no; recibe 200 y queda como principal (HU-12-C3) y `pendiente`, porque
  cuenta el resultado final (HU-20-C12). El 409 "La tarea padre está completada" se
  aplica si se envía el mismo `parent_id` o el de otro padre completado. Afecta a
  CA-308 y CA-309.

## 10. Historial de cambios

| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
| 0.0 | 2026-12-29 | Plantilla sin rellenar (sprint 0) | — |
| 1.0 | 2026-12-29 | Sprint 01: crear, consultar y listar tareas (HU-01, HU-02, HU-03) | Nuevos: CA-01…CA-08 (HU-01), CA-09…CA-12 (HU-02), CA-13 y CA-14 (HU-03). Modificados: ninguno. Eliminados: ninguno |
| 1.1 | 2026-12-29 | Sprint 01, correcciones tras el `criticator` (HU-01): P-01 a P-05 decididas, limitación de arranque detallada, ruta temporal obligatoria en las pruebas y alcance de las restricciones de la sección 4 | Nuevos: CA-15 (HU-01). Modificados: ninguno. Eliminados: ninguno |
| 1.2 | 2026-12-29 | Sprint 01, corrección tras el KO del `qa-tester` (HU-01, criterio HU-01-C6): qué ocurre si falla el guardado al crear (RN-05), error 500 en `POST /tasks`, P-06 abierta y fallo de guardado provocado en la interfaz de pruebas | Nuevos: CA-16…CA-20 (HU-01). Modificados: ninguno. Eliminados: ninguno |
| 1.3 | 2026-12-29 | Sprint 01, correcciones tras el `criticator` (HU-01): P-06 decidida, textos con Unicode no válido y horas no finitas fuera de alcance hasta HU-04, y RN-05 precisa el caso en que el fichero de datos no existía | Nuevos: ninguno. Modificados: ninguno. Eliminados: ninguno |
| 2.0 | 2026-12-29 | Sprint 02 (`último sprint`): validación, carga al arrancar, modificar, eliminar, documentación y entrega (HU-04 a HU-10). RN-03 sustituida por RN-06 y P-05 por P-07. El fichero de datos añade `ultimo_id` | Nuevos: CA-21…CA-36 (HU-04), CA-37…CA-48 (HU-05), CA-49 (HU-07), CA-50…CA-63 (HU-06), CA-64…CA-76 (HU-07), CA-77…CA-79 (HU-08), CA-80 y CA-81 (HU-09), CA-82…CA-84 (HU-10). Modificados: CA-02, CA-07 y CA-15 (HU-07, por `ultimo_id`). Eliminados: ninguno |
| 2.1 | 2026-12-29 | Sprint 02, cierre de las preguntas abiertas: P-08, P-09, P-10 y P-12 decididas con su supuesto, y P-11 cambiada: `effort_hours` acepta también un número decimal escrito como texto (HU-04-C11). CA-28 se limita a `true` y `false`; sigue siendo Nuevo en el sprint | Nuevos: CA-85 y CA-86 (HU-04), CA-87 (HU-06) y CA-88 (HU-05). Modificados: ninguno. Eliminados: ninguno |
| 2.2 | 2026-12-29 | Sprint 02, correcciones tras el `criticator`: reparto de la comprobación manual y generación del .zip, cuerpos no válidos enteros (422) o que no están en UTF-8 (400), campos desconocidos, textos sin recortar, orden al cargar y redacción de RN-02. Se amplían CA-27, CA-33, CA-41, CA-44, CA-47 y CA-48, que siguen siendo Nuevos en el sprint | Nuevos: CA-89 (HU-07), CA-90 (HU-04), CA-91 y CA-92 (HU-06) y CA-93 (HU-07). Modificados: ninguno. Eliminados: ninguno |
| 2.3 | 2026-12-29 | Sprint 02, cobertura de reglas que no tenían CA, a petición del `tester`. No cambia ninguna regla ni el contrato. La sección 8 precisa cómo provocar el fallo de guardado sin fichero y cómo probar la importación | Nuevos: CA-94…CA-102 (HU-04; CA-97, HU-01), CA-103 (HU-02), CA-104 (HU-01), CA-105…CA-112 (HU-05), CA-113 (HU-07), CA-114…CA-116 (HU-05), CA-117…CA-119 (HU-06) y CA-120 (HU-07). Modificados: ninguno. Eliminados: ninguno |
| 3.0 | 2026-12-29 | Sprint 03: subtareas (HU-11 a HU-15). `Task` añade `parent_id`, también en el fichero de datos. RN-06 sustituida por RN-12, RN-08 por RN-13 y RN-10 por RN-14. RN-15 a RN-17 nuevas. Rutas nuevas `/tasks/{id}/subtasks` y `/tasks/{id}/ancestors`, `cascade` al eliminar y contenido de `/docs` (sección 5.9). P-13 a P-19 abiertas | Nuevos: CA-121…CA-134 y CA-186 (HU-11), CA-135…CA-144 (HU-13), CA-145…CA-163 (HU-12), CA-164…CA-168 (HU-11; CA-164…CA-166, también HU-15), CA-169…CA-185 (HU-15), CA-187…CA-194 (HU-14), CA-195 (HU-11, HU-12 y HU-14), CA-196 y CA-198 (HU-11), CA-197 (HU-11 y HU-12) y CA-199 (HU-15). Modificados: CA-01, CA-02, CA-03, CA-04, CA-07, CA-09, CA-10, CA-15, CA-50, CA-51, CA-52, CA-53, CA-58, CA-59, CA-60 y CA-96 (HU-11), CA-48, CA-112, CA-114 y CA-115 (HU-13), todos por `parent_id`. Eliminados: ninguno |
| 3.1 | 2026-12-29 | Sprint 03, correcciones tras el `criticator` (HU-12, HU-13 y HU-15): P-13 a P-19 decididas; RN-13 y P-19 precisan qué tarea se señala en un ciclo y el orden de los motivos. Se amplían CA-148 y CA-161 (HU-12) y CA-174 y CA-185 (HU-15), que siguen siendo Nuevos en el sprint | Nuevos: CA-200 y CA-202 (HU-12), CA-201 y CA-203…CA-205 (HU-13). Modificados: ninguno. Eliminados: ninguno |
| 4.0 | 2026-12-30 | Sprint 04: filtros del listado, progreso, árbol y resumen (HU-16 a HU-19). `assigned_to` se guarda sin espacios alrededor, y vacío es `null`, también al cargar. "Buscar o filtrar tareas" sale de "Fuera de alcance". RN-18 a RN-23 nuevas; RN-18 completa a RN-13, que sigue vigente. Rutas nuevas `/tasks/{id}/progress`, `/tasks/{id}/tree` y `/tasks/summary`. P-20 a P-23 abiertas | Nuevos: CA-206…CA-244 (HU-16), CA-245…CA-256 (HU-17), CA-257…CA-265 (HU-18) y CA-266…CA-278 (HU-19). Modificados: CA-97 (HU-16) y CA-195 (HU-16, HU-17, HU-18 y HU-19). Eliminados: ninguno |
| 4.1 | 2026-12-30 | Sprint 04, correcciones tras el `criticator` (HU-16, HU-18 y HU-19): P-20 a P-23 decididas con su supuesto; P-18 rige también `root`; RN-13 y la sección 8 citan RN-18; RN-23 y P-23 dejan fuera del contrato la posición de otros caracteres; la sección 5.9 precisa el ejemplo del árbol. Se amplían CA-224 y CA-225 (HU-16), CA-265 (HU-18) y CA-275 y CA-278 (HU-19), que siguen siendo Nuevos en el sprint; CA-220 (HU-16) solo añade la referencia a P-18 | Nuevos: ninguno. Modificados: ninguno. Eliminados: ninguno |
| 5.0 | 2026-12-30 | Sprint 05 (`último sprint`): control del estado completado, completar todo, crear varias subtareas y duplicar (HU-20 a HU-23). RN-24 a RN-28 nuevas; RN-24 completa a RN-13, y RN-25 es una excepción a RN-09, que sigue vigente; ninguna regla se sustituye. Rutas nuevas `POST /tasks/{id}/complete`, `/subtasks` y `/duplicate`. Límites conocidos en la sección 5.16, citados en RN-07 y en las secciones 5, 5.1, 5.4 y 5.6. El "Trabajo de ejemplo" se carga desde el fichero. P-24 a P-29 decididas y P-30 abierta | Nuevos: CA-279…CA-309 (HU-20), CA-310…CA-320 (HU-21), CA-321…CA-347 (HU-22), CA-348…CA-365 (HU-23; CA-365, también HU-20), CA-366 (HU-22) y CA-367 (HU-21, HU-22 y HU-23). Modificados: CA-195 (HU-21, HU-22 y HU-23), CA-197 (HU-20, HU-22 y HU-23), CA-245, CA-246, CA-253 y CA-267 (HU-20). Eliminados: ninguno |
| 5.1 | 2026-12-30 | Sprint 05, correcciones tras el `criticator` (HU-20 a HU-23): P-30 decidida; se comprueba que completar todo, crear varias subtareas y duplicar no reutilizan el `id` de una tarea eliminada (RN-02 y RN-14). No cambia ninguna regla ni el contrato. Se amplía CA-308 (HU-20) y se precisa CA-346 (HU-22), que siguen siendo Nuevos en el sprint | Nuevos: CA-368 (HU-22), CA-369 (HU-23) y CA-370 (HU-21). Modificados: ninguno. Eliminados: ninguno |
