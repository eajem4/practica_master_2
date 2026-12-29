# SPEC — Gestor de tareas

**Versión:** 2.3
**Estado:** Aprobada (2026-12-29)
**Última actualización:** 2026-12-29

## 1. Objetivo

API REST para gestionar tareas de trabajo, dirigida a quien necesita registrar
el trabajo pendiente y saber en qué estado está. El usuario puede crear,
consultar, listar, modificar y eliminar tareas, con datos validados que se
conservan al reiniciar la aplicación. Es la base de un proyecto que crecerá en entregas posteriores.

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

### Fuera de alcance

Todo el enunciado está ya incluido. No se hará:

- Modificar solo algunos datos de una tarea: la modificación sustituye la tarea
  entera (RN-09).
- Recuperar tareas eliminadas: la eliminación es definitiva (RN-10).
- Reparar un fichero de datos dañado o con tareas no válidas: hay que corregirlo
  a mano (RN-08).
- Conservar los permisos puestos a mano en el fichero de datos.
- Buscar o filtrar tareas, y gestionar usuarios o permisos.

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
| assigned_to | str o `null` | No | `null` (P-01) | Unicode válido | Nombre de la persona asignada |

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

Los textos se guardan como se envían, sin recortar espacios. Los campos
desconocidos se ignoran, también al cargar el fichero de datos, y no se
conservan.

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|
| `TaskCreate` | Entrada en `POST /tasks` y en `PUT /tasks/{id}` | title, description, priority, effort_hours, status, assigned_to |
| `Task` | Salida de todos los endpoints, salvo `DELETE /tasks/{id}` | id, title, description, priority, effort_hours, status, assigned_to |

## 5. Contrato de la API

### 5.1 `POST /tasks` — Crear una tarea

- **Entrada:** `TaskCreate` en JSON. Si se envía un `id`, se ignora.
- **Respuesta OK:** `201 Created` → `Task`, con todos sus campos.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | El cuerpo no está en UTF-8 | `{"detail": "There was an error parsing the body"}`, estándar de FastAPI |
  | 422 | Falta `title`, algún dato no es válido (RN-07) o el cuerpo entero no es válido | Formato de la sección 5.6 |
  | 500 | La tarea no se puede guardar (RN-05) | `{"detail": "No se ha podido guardar la tarea"}` (P-06) |

### 5.2 `GET /tasks/{id}` — Consultar una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `200 OK` → `Task`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |

### 5.3 `GET /tasks` — Listar todas las tareas

- **Entrada:** ninguna.
- **Respuesta OK:** `200 OK` → array JSON de `Task`, en orden creciente de `id`
  (P-03). Sin tareas, el array está vacío: `[]`.
- **Errores:** ninguno definido; el usuario no envía datos.

### 5.4 `PUT /tasks/{id}` — Modificar una tarea

- **Entrada:** `id` en la ruta, entero, y `TaskCreate` en JSON. Si el cuerpo
  incluye un `id`, se ignora.
- **Respuesta OK:** `200 OK` → `Task`, con los datos nuevos.
- **Errores:** si el `id` no existe y además algún dato no es válido, se responde
  422.

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 400 | El cuerpo no está en UTF-8 | `{"detail": "There was an error parsing the body"}`, estándar de FastAPI |
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero, falta `title`, algún dato no es válido (RN-07) o el cuerpo entero no es válido | Formato de la sección 5.6 |
  | 500 | La modificación no se puede guardar (RN-11) | `{"detail": "No se ha podido guardar la tarea"}` (P-09) |

### 5.5 `DELETE /tasks/{id}` — Eliminar una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `204 No Content`, sin cuerpo.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato de la sección 5.6 |
  | 500 | La eliminación no se puede guardar (RN-11) | `{"detail": "No se ha podido eliminar la tarea"}` (P-09) |

### 5.6 Formato de los errores 422

El cuerpo es JSON: `{"detail": [...]}`, con al menos un elemento por cada dato
incorrecto. Cada elemento tiene exactamente estos campos del formato estándar de
FastAPI (P-10):

| Campo | Contenido |
|-------|-----------|
| `type` | Tipo de error |
| `loc` | Dónde está el error: `["body", "<campo>"]` para un campo del cuerpo y `["path", "id"]` para el `id` de la ruta |
| `msg` | Explicación legible. Su texto no forma parte del contrato |

Si el cuerpo entero no es válido (JSON mal escrito, ausente, una lista o sin
`Content-Type` de JSON), `loc` empieza por `"body"` y puede no llevar un campo:
`["body"]` o `["body", <posición>]`.

El dato recibido no se repite en la respuesta.

## 6. Reglas de negocio

- **RN-01:** al crear una tarea, solo `title` es obligatorio. Los campos
  opcionales que no se envían DEBEN tomar el valor por defecto de la sección 4.
- **RN-02:** el sistema asigna el `id`. Si no se ha asignado ningún `id`, la
  primera tarea recibe el 1 y cada tarea creada recibe el siguiente entero, como
  precisa RN-10. Una petición rechazada NO consume ningún `id`.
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
- **RN-06:** todo cambio (crear, modificar o eliminar) DEBE quedar guardado en el
  fichero de datos antes de responder. El fichero es un objeto JSON en UTF-8 con
  dos claves (P-08): `ultimo_id`, el último identificador asignado, y `tareas`,
  el array de todas las tareas, cada una con los siete campos de `Task`:
  `{"ultimo_id": 1, "tareas": [{"id": 1, "title": "Preparar informe", ...}]}`.
  Si el fichero no existe al guardar, se crea. Sustituye a RN-03.
- **RN-07:** los datos de una tarea DEBEN cumplir la sección 4 al crear y al
  modificar. Si alguno no la cumple, la petición se rechaza con 422, nunca con un
  500, y la respuesta señala todos los datos incorrectos, aunque sean varios.
- **RN-08:** al arrancar, antes de atender peticiones, la aplicación DEBE cargar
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
- **RN-10:** eliminar borra la tarea de forma definitiva. Las demás no cambian.
  Su `id` NO se reutiliza, tampoco después de reiniciar: la siguiente tarea
  recibe `ultimo_id` + 1.
- **RN-11:** si al modificar o eliminar falla el guardado, sea cual sea la causa
  y aunque falle a mitad de la escritura, la API DEBE responder con el error 500
  de la sección 5.4 o 5.5 y el cambio NO se da por hecho: el fichero de datos
  conserva el contenido que tenía antes de la petición y las tareas no cambian.

## 7. Criterios de aceptación

Salvo que "Dado" diga otra cosa, se parte del estado vacío, sin tareas.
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

### Alta

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-01 | `POST /tasks` · RN-01 · P-01 · HU-01-C1 | no hay tareas | envío `{"title": "Preparar informe"}` | el cuerpo de la respuesta tiene `title="Preparar informe"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"` y `assigned_to=null` |
| CA-02 | `POST /tasks` · RN-06 · P-01 · P-08 · HU-01-C1 | no hay tareas | envío `{"title": "Preparar informe"}` | el fichero de datos tiene solo las claves `ultimo_id`, con valor 1, y `tareas`, cuyo array contiene una sola tarea: `id=1`, `title="Preparar informe"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"` y `assigned_to=null` |
| CA-03 | `POST /tasks` · HU-01-C2 | no hay tareas | envío todos los datos | el cuerpo de la respuesta tiene esos mismos seis valores |
| CA-04 | `POST /tasks` · HU-01-C3 | no hay tareas | envío `{"title": "Preparar informe"}` | recibo 201 y el cuerpo tiene exactamente los campos `id`, `title`, `description`, `priority`, `effort_hours`, `status` y `assigned_to`, con `id=1` |
| CA-05 | `POST /tasks` · RN-02 · HU-01-C4 | no hay tareas | creo dos tareas seguidas | la primera recibe `id=1` y la segunda `id=2` |
| CA-06 | `POST /tasks` · RN-01 · HU-01-C5 | no hay tareas | envío `{"description": "Sin título"}` | recibo 422 |
| CA-07 | `POST /tasks` · RN-04 · RN-06 · P-08 · HU-01-C5 | existe la tarea 1, con `title="A"` | envío `{"description": "Sin título"}` | el fichero de datos sigue teniendo `ultimo_id=1` y su array `tareas` sigue conteniendo solo la tarea 1, sin cambios |
| CA-08 | `POST /tasks` · RN-02 · HU-01-C4 | existe la tarea 1 y después se ha rechazado una petición sin `title` | envío `{"title": "B"}` | la nueva tarea recibe `id=2` |
| CA-15 | `POST /tasks` · RN-06 · P-08 · HU-01-C2 | existe la tarea 1, con `title="A"` | envío todos los datos | el fichero de datos tiene `ultimo_id=2` y su array `tareas` contiene exactamente las tareas 1 y 2, y la segunda tiene los seis valores enviados |
| CA-16 | `POST /tasks` · RN-05 · P-06 · HU-01-C6 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-17 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` | el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-18 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2, y ha fallado el guardado al enviar `{"title": "C"}` | pido `GET /tasks` | recibo 200 y un array con exactamente las tareas 1 y 2, sin cambios |
| CA-19 | `POST /tasks` · RN-05 · P-02 · HU-01-C6 | existen las tareas 1 y 2, y ha fallado el guardado al enviar `{"title": "C"}` | pido `GET /tasks/3` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-20 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2, ha fallado el guardado al enviar `{"title": "C"}` y el guardado ya no falla | envío `{"title": "D"}` | recibo 201 y la nueva tarea tiene `id=3` |
| CA-104 | `POST /tasks` · RN-05 · HU-01-C6 | no hay tareas, no existe el fichero de datos y el guardado falla | envío `{"title": "A"}` | recibo 500 y el fichero de datos sigue sin existir |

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
| CA-96 | `POST /tasks` · RN-06 · HU-04-C7 | no hay tareas | envío `{"title": "A", "color": "rojo"}` | recibo 201 y la tarea guardada en el fichero de datos tiene exactamente los siete campos de `Task` |
| CA-97 | `POST /tasks` · HU-01-C2 | — | envío `{"title": " A ", "description": " B ", "assigned_to": " Ana "}` | recibo 201 y los tres campos tienen los valores enviados, con sus espacios |
| CA-98 | `POST /tasks` · RN-07 · HU-04-C6 | — | envío `{"title": "\t\n"}` (tabulador y salto de línea) | recibo 422 con un error en `title` |
| CA-99 | `POST /tasks` · RN-07 · HU-04-C4 | — | envío `{"title": "A"}` y además, uno cada vez: `"priority": null`, `"status": null`, `"effort_hours": null` y `"assigned_to": 123` | en cada caso recibo 422 con un error en ese campo |
| CA-100 | `POST /tasks` · RN-07 · P-11 · HU-04-C11 | — | envío `{"title": "A", "effort_hours": H}`, con H = `"5."`, `".5"`, `"+1"`, `"2.5\n"` (con salto de línea final) y `"٢"` (cifra que no está entre 0 y 9) | en cada caso recibo 422 con un error en `effort_hours` |
| CA-101 | `POST /tasks` · RN-06 · P-11 · HU-04-C11 | no hay tareas | envío `{"title": "A", "effort_hours": "2.5"}` | recibo 201 y en el fichero de datos `effort_hours` es el número JSON `2.5`, no un texto |
| CA-102 | `POST /tasks` · P-10 · HU-04-C5 | — | envío `{"title": "A", "priority": "valor-recibido-123"}` | recibo 422 y el cuerpo de la respuesta no contiene el texto `valor-recibido-123` |
| CA-103 | `GET /tasks/{id}` · P-10 · HU-02-C4 | — | pido `GET /tasks/abc` | recibo 422 en JSON, con errores con el formato de P-10 y `loc=["path", "id"]` |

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
| CA-48 | Arranque · RN-08 · P-08 · HU-05-C1 | el fichero de datos tiene el formato del sprint 1: `tareas` como única clave, con la tarea 1, `title="A"` y valores por defecto, la 2, con todos los datos, y la 3, que solo tiene `id` y `title="C"`; arranco la aplicación | pido `GET /tasks` | recibo 200 y un array con las tres tareas: la 1 y la 2, con todos sus datos, y la 3, con `title="C"` y los valores por defecto |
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
| CA-112 | Arranque · RN-08 · HU-05-C1 | el fichero de datos tiene el formato del sprint 1, con la tarea 1, válida | arranco la aplicación y pido `GET /tasks` | recibo 200 y el contenido del fichero de datos es idéntico, byte a byte, al que tenía |
| CA-113 | Arranque · RN-08 · RN-10 · P-08 · HU-07-C5 | el fichero de datos contiene `{"ultimo_id": 3, "tareas": []}`; arranco la aplicación | envío `{"title": "D"}` a `POST /tasks` | recibo 201 con `id=4` |
| CA-114 | Arranque · RN-06 · RN-08 · HU-04-C7 · HU-05-C1 | el fichero de datos contiene la tarea 1, válida, con el campo desconocido `"color": "rojo"`; arranco la aplicación | envío `{"title": "B"}` a `POST /tasks` | recibo 201 y en el fichero de datos la tarea 1 tiene exactamente los siete campos de `Task` |
| CA-115 | `storage.cargar()` · RN-08 · HU-05-C1 | con la aplicación arrancada existe la tarea 1, con `title="A"`; después sustituyo el fichero de datos por otro que solo contiene la tarea 7, con `title="G"`, y llamo a `storage.cargar()` | pido `GET /tasks` | recibo 200 y un array solo con la tarea 7 |
| CA-116 | Importación · RN-08 · HU-05-C4 | una carpeta temporal con un `db/tareas.json` que contiene el texto `{"tareas": [` | importo `app.main` en un proceso nuevo, como describe la sección 8 | el proceso termina sin error y el contenido del fichero es idéntico, byte a byte, al que tenía |

### Modificación

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-50 | `PUT /tasks/{id}` · RN-09 · HU-06-C1 | existe la tarea 1, con todos los datos | envío a `PUT /tasks/1` todos los datos, con `status="completada"` | recibo 200 con `id=1` y los seis valores enviados |
| CA-51 | `PUT /tasks/{id}` · RN-09 · HU-06-C1 | existe la tarea 1, con todos los datos, y la he modificado con `status="completada"` | pido `GET /tasks/1` | recibo 200 con `id=1` y los seis valores de la modificación |
| CA-52 | `PUT /tasks/{id}` · RN-09 · HU-06-C2 | existe la tarea 1, creada con `{"title": "A"}` | envío todos los datos a `PUT /tasks/1` | recibo 200 con `id=1` y los seis valores enviados |
| CA-53 | `PUT /tasks/{id}` · RN-09 · P-03 · HU-06-C3 | existen las tareas 1, 2 y 3 y he modificado la 2 con todos los datos | pido `GET /tasks` | recibo 200 y las tareas 1, 2 y 3 en ese orden; la 1 y la 3, sin cambios |
| CA-54 | `PUT /tasks/{id}` · P-02 · HU-06-C4 | existe solo la tarea 1 | envío `{"title": "B"}` a `PUT /tasks/999` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-55 | `PUT /tasks/{id}` · RN-09 · HU-06-C4 | existe solo la tarea 1 y he enviado `{"title": "B"}` a `PUT /tasks/999` | pido `GET /tasks` | recibo 200 y un array solo con la tarea 1, sin cambios |
| CA-56 | `PUT /tasks/{id}` · RN-07 · HU-06-C5 | existe la tarea 1 | envío a `PUT /tasks/1`, uno cada vez: `{"description": "Sin título"}`, `{"title": "   "}`, `{"title": "B", "priority": "urgente"}`, `{"title": "B", "status": "cancelada"}` y `{"title": "B", "effort_hours": -1}` | en cada caso recibo 422 con un error en el campo incorrecto: `title`, `title`, `priority`, `status` y `effort_hours` |
| CA-57 | `PUT /tasks/{id}` · RN-04 · HU-06-C5 | existe la tarea 1 y se ha rechazado con 422 su modificación con `{"title": "B", "priority": "urgente"}` | pido `GET /tasks/1` | recibo 200 con los datos que tenía al crearla |
| CA-58 | `PUT /tasks/{id}` · RN-06 · RN-08 · HU-06-C6 | existe la tarea 1, creada con `{"title": "A"}`; la he modificado con todos los datos y se reinicia la aplicación | pido `GET /tasks/1` | recibo 200 con `id=1` y los seis valores de la modificación |
| CA-59 | `PUT /tasks/{id}` · RN-09 · HU-06-C7 | existe la tarea 1, con todos los datos | envío `{"title": "B"}` a `PUT /tasks/1` | recibo 200 con `title="B"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"` y `assigned_to=null` |
| CA-60 | `PUT /tasks/{id}` · RN-09 · HU-06-C8 | existe solo la tarea 1 y he enviado `{"id": 50, "title": "B"}` a `PUT /tasks/1`, con respuesta 200 | pido `GET /tasks` | recibo 200 y un array con una sola tarea, con `id=1` y `title="B"` |
| CA-61 | `PUT /tasks/{id}` · RN-11 · P-09 · HU-06-C9 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` a `PUT /tasks/1` | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-62 | `PUT /tasks/{id}` · RN-11 · HU-06-C9 | existen las tareas 1 y 2 y ha fallado el guardado al enviar `{"title": "C"}` a `PUT /tasks/1` | pido `GET /tasks/1` | recibo 200 con los datos que tenía antes de la modificación |
| CA-63 | `PUT /tasks/{id}` · RN-11 · HU-06-C9 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` a `PUT /tasks/1` | el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-87 | `PUT /tasks/{id}` · RN-07 · P-11 · HU-04-C11 · HU-06-C5 | existe la tarea 1 | envío `{"title": "B", "effort_hours": "2.5"}` a `PUT /tasks/1` | recibo 200 y `effort_hours` es el número JSON `2.5`, no un texto |
| CA-91 | `PUT /tasks/{id}` · HU-02-C4 | — | envío `{"title": "B"}` a `PUT /tasks/abc` | recibo 422 |
| CA-92 | `PUT /tasks/{id}` · RN-07 · HU-06-C5 | existe solo la tarea 1 | envío `{"title": "B", "priority": "urgente"}` a `PUT /tasks/999` | recibo 422 con un error en `priority`, no 404 |
| CA-117 | `PUT /tasks/{id}` · HU-04-C10 · HU-06-C5 | existe la tarea 1 | envío a `PUT /tasks/1`, con `Content-Type: application/json`, el cuerpo `{"title": "X"}` con el byte `0xFF` en lugar de la X | recibo 400 con `{"detail": "There was an error parsing the body"}` |
| CA-118 | `PUT /tasks/{id}` · P-10 · HU-04-C10 · HU-06-C5 | existe la tarea 1 | envío a `PUT /tasks/1`, uno cada vez: el texto `{"title": ` y el texto `[]`, con `Content-Type: application/json`, una petición sin cuerpo y el cuerpo `{"title": "A"}` con `Content-Type: text/plain` | en cada caso recibo 422 en JSON, con errores con el formato de P-10 y un `loc` que empieza por `"body"` |
| CA-119 | `PUT /tasks/{id}` · RN-04 · HU-06-C4 · HU-06-C5 | existe solo la tarea 1 | envío, uno cada vez: `{"title": "B", "priority": "urgente"}` a `PUT /tasks/1` (422) y `{"title": "B"}` a `PUT /tasks/999` (404) | en cada caso el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |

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
| CA-09 | `GET /tasks/{id}` · HU-02-C1 · HU-01-C2 | he creado una tarea con todos los datos y ha recibido `id=1` | pido `GET /tasks/1` | recibo 200 y el cuerpo tiene `id=1` y los seis valores enviados |
| CA-10 | `GET /tasks/{id}` · HU-02-C2 | existen las tareas 1, 2 y 3, con `title` "A", "B" y "C" | pido `GET /tasks/2` | recibo 200 y un único objeto con `id=2` y `title="B"` |
| CA-11 | `GET /tasks/{id}` · P-02 · HU-02-C3 | existe solo la tarea 1 | pido `GET /tasks/999` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-12 | `GET /tasks/{id}` · HU-02-C4 | — | pido `GET /tasks/abc` | recibo 422 |

### Listado

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-13 | `GET /tasks` · P-03 · HU-03-C1 | he creado tres tareas: "A", "B" y una con todos los datos | pido `GET /tasks` | recibo 200 y un array con exactamente tres tareas, de `id` 1, 2 y 3 en ese orden, cada una igual, campo a campo, a la respuesta que recibí al crearla |
| CA-14 | `GET /tasks` · HU-03-C2 | no hay tareas | pido `GET /tasks` | recibo 200 y `[]` |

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
    sustituye el estado en memoria por el del fichero, según RN-08. Si no puede,
    lanza una excepción con el texto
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
    tamaño actual.
  - Importar la aplicación en un proceso nuevo es ejecutar `import app.main` con
    el mismo intérprete, con la carpeta temporal como directorio de trabajo y la
    raíz del proyecto en `PYTHONPATH`. Así, la ruta relativa `db/tareas.json`
    apunta a la carpeta temporal.
- Persistencia: provisional, en el fichero JSON de RN-06.
- Arranque: la aplicación carga las tareas del fichero de datos (RN-08, P-07).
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
sesión principal, por delegación expresa del humano.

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
  CA-89, CA-108 y CA-113.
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
