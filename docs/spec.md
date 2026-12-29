# SPEC — Gestor de tareas

**Versión:** 1.3
**Estado:** Aprobada (2026-12-29)
**Última actualización:** 2026-12-29

## 1. Objetivo

API REST para gestionar tareas de trabajo, dirigida a quien necesita registrar
el trabajo pendiente y saber en qué estado está. En esta versión el usuario
puede crear tareas, consultar una por su identificador y ver la lista completa.
Es la base de un proyecto que crecerá en entregas posteriores.

## 2. Alcance

### Incluido

- Crear una tarea (HU-01).
- Consultar una tarea por su identificador (HU-02).
- Listar todas las tareas (HU-03).

### Fuera de alcance

El resto del enunciado está en `docs/backlog.md` y se especificará en el sprint
de cada historia:

- La respuesta ante prioridades, estados u horas no válidos (también las horas no
  finitas), tipos incorrectos, títulos en blanco o textos con caracteres Unicode
  no válidos, y ante un `id` enviado al crear (HU-04). Hasta entonces
  esos casos no forman parte del contrato: en esta versión solo se exige
  rechazar una tarea sin título. Si mientras tanto alguno provoca un fallo al
  guardar, se aplica RN-05.
- Conservar las tareas al reiniciar la aplicación (HU-05).
- Modificar (HU-06) y eliminar tareas (HU-07).
- Documentación de instalación, arranque y uso de IA, y entrega (HU-08, HU-09,
  HU-10).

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

## 4. Modelo de datos

### Task

| Campo | Tipo | Obligatorio | Por defecto | Restricciones | Descripción |
|-------|------|-------------|-------------|---------------|-------------|
| id | int | Sí (generado) | — | ≥ 1, único | Identificador de la tarea |
| title | str | Sí | — | Debe enviarse | Título breve |
| description | str | No | `""` | Puede estar vacía | Texto que describe la tarea |
| priority | str | No | `"media"` | `baja`, `media`, `alta` o `bloqueante` | Prioridad |
| effort_hours | float | No | `0` | ≥ 0, admite decimales | Horas estimadas |
| status | str | No | `"pendiente"` | `pendiente`, `en progreso`, `en revisión` o `completada` | Estado |
| assigned_to | str o `null` | No | `null` (P-01) | — | Nombre de la persona asignada |

Los valores de `priority` y `status` se escriben exactamente así, con el espacio
y el acento. `effort_hours` se compara como número: `0` y `0.0` son iguales.

La columna "Restricciones" describe los datos válidos. El rechazo de los que no
la cumplen se especificará con HU-04; en esta versión solo se rechaza una tarea
sin `title`.

### Esquemas de la API

| Esquema | Uso | Campos |
|---------|-----|--------|
| `TaskCreate` | Entrada en `POST /tasks` | title, description, priority, effort_hours, status, assigned_to |
| `Task` | Salida de todos los endpoints | id, title, description, priority, effort_hours, status, assigned_to |

## 5. Contrato de la API

### 5.1 `POST /tasks` — Crear una tarea

- **Entrada:** `TaskCreate` en JSON.
- **Respuesta OK:** `201 Created` → `Task`, con todos sus campos.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 422 | Falta `title` | Formato estándar de FastAPI |
  | 500 | La tarea no se puede guardar (RN-05) | `{"detail": "No se ha podido guardar la tarea"}` (P-06) |

### 5.2 `GET /tasks/{id}` — Consultar una tarea

- **Entrada:** `id` en la ruta, entero.
- **Respuesta OK:** `200 OK` → `Task`.
- **Errores:**

  | Código | Cuándo | Cuerpo |
  |--------|--------|--------|
  | 404 | Ninguna tarea tiene ese `id` | `{"detail": "Tarea no encontrada"}` (P-02) |
  | 422 | `id` no es un número entero | Formato estándar de FastAPI |

### 5.3 `GET /tasks` — Listar todas las tareas

- **Entrada:** ninguna.
- **Respuesta OK:** `200 OK` → array JSON de `Task`, en orden creciente de `id`
  (P-03). Sin tareas, el array está vacío: `[]`.
- **Errores:** ninguno definido; el usuario no envía datos.

## 6. Reglas de negocio

- **RN-01:** al crear una tarea, solo `title` es obligatorio. Los campos
  opcionales que no se envían DEBEN tomar el valor por defecto de la sección 4.
- **RN-02:** el sistema asigna el `id`. Con el estado vacío, la primera tarea
  recibe el 1 y cada tarea creada recibe el siguiente entero. Una petición
  rechazada NO consume ningún `id`.
- **RN-03:** una tarea creada DEBE quedar guardada en el fichero de datos antes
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

## 7. Criterios de aceptación

Salvo que "Dado" diga otra cosa, se parte del estado vacío, sin tareas.
"Todos los datos" es este cuerpo: `{"title": "Revisar contrato", "description":
"Leer las cláusulas", "priority": "alta", "effort_hours": 2.5, "status": "en
progreso", "assigned_to": "Ana"}`.
"El guardado falla" es el fallo provocado que describe la sección 8.

### Alta

| ID | Endpoint / Regla | Dado | Cuando | Entonces |
|----|------------------|------|--------|----------|
| CA-01 | `POST /tasks` · RN-01 · P-01 · HU-01-C1 | no hay tareas | envío `{"title": "Preparar informe"}` | el cuerpo de la respuesta tiene `title="Preparar informe"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"` y `assigned_to=null` |
| CA-02 | `POST /tasks` · RN-03 · P-01 · HU-01-C1 | no hay tareas | envío `{"title": "Preparar informe"}` | el array `tareas` del fichero de datos contiene una sola tarea: `id=1`, `title="Preparar informe"`, `description=""`, `priority="media"`, `effort_hours=0`, `status="pendiente"` y `assigned_to=null` |
| CA-03 | `POST /tasks` · HU-01-C2 | no hay tareas | envío todos los datos | el cuerpo de la respuesta tiene esos mismos seis valores |
| CA-04 | `POST /tasks` · HU-01-C3 | no hay tareas | envío `{"title": "Preparar informe"}` | recibo 201 y el cuerpo tiene exactamente los campos `id`, `title`, `description`, `priority`, `effort_hours`, `status` y `assigned_to`, con `id=1` |
| CA-05 | `POST /tasks` · RN-02 · HU-01-C4 | no hay tareas | creo dos tareas seguidas | la primera recibe `id=1` y la segunda `id=2` |
| CA-06 | `POST /tasks` · RN-01 · HU-01-C5 | no hay tareas | envío `{"description": "Sin título"}` | recibo 422 |
| CA-07 | `POST /tasks` · RN-04 · HU-01-C5 | existe la tarea 1, con `title="A"` | envío `{"description": "Sin título"}` | el array `tareas` del fichero de datos sigue conteniendo solo la tarea 1, sin cambios |
| CA-08 | `POST /tasks` · RN-02 · HU-01-C4 | existe la tarea 1 y después se ha rechazado una petición sin `title` | envío `{"title": "B"}` | la nueva tarea recibe `id=2` |
| CA-15 | `POST /tasks` · RN-03 · HU-01-C2 | existe la tarea 1, con `title="A"` | envío todos los datos | el array `tareas` del fichero de datos contiene exactamente las tareas 1 y 2, y la segunda tiene los seis valores enviados |
| CA-16 | `POST /tasks` · RN-05 · P-06 · HU-01-C6 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` | recibo 500 con `{"detail": "No se ha podido guardar la tarea"}` |
| CA-17 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2 y el guardado falla | envío `{"title": "C"}` | el contenido del fichero de datos es idéntico, byte a byte, al que tenía antes de la petición |
| CA-18 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2, y ha fallado el guardado al enviar `{"title": "C"}` | pido `GET /tasks` | recibo 200 y un array con exactamente las tareas 1 y 2, sin cambios |
| CA-19 | `POST /tasks` · RN-05 · P-02 · HU-01-C6 | existen las tareas 1 y 2, y ha fallado el guardado al enviar `{"title": "C"}` | pido `GET /tasks/3` | recibo 404 con `{"detail": "Tarea no encontrada"}` |
| CA-20 | `POST /tasks` · RN-05 · HU-01-C6 | existen las tareas 1 y 2, ha fallado el guardado al enviar `{"title": "C"}` y el guardado ya no falla | envío `{"title": "D"}` | recibo 201 y la nueva tarea tiene `id=3` |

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
  - El comportamiento de `storage.cargar()` se especificará con HU-05. En esta
    versión ningún CA depende de ella.
  - Fallo de guardado provocado: con las tareas ya guardadas, la prueba limita
    el tamaño máximo de los ficheros que puede escribir el proceso
    (`RLIMIT_FSIZE`, con `resource.setrlimit`) al tamaño que tiene en ese momento
    el fichero de datos. Guardar una tarea más supera el límite, y el sistema
    corta la escritura a la mitad con un error, como con el disco lleno. La
    prueba cambia solo el límite blando, únicamente durante la petición que debe
    fallar, y lo restaura siempre. No depende de cómo guarde `storage`. En
    Windows no existe ese límite: allí estas pruebas se omiten.
- Persistencia: provisional, en el fichero JSON de RN-03.
- Arranque: en esta versión la aplicación arranca con el estado vacío y no lee
  el fichero de datos (P-05). Es una limitación conocida, aprobada por el humano
  hasta HU-05: tras cada arranque, la primera tarea creada sobrescribe el
  contenido del fichero, las tareas anteriores se pierden y los `id` vuelven a
  empezar en 1. También ocurre con las recargas automáticas de `fastapi dev`.
- Autenticación: N/A.
- Entorno: Python 3.13 o 3.14. La aplicación DEBE arrancar con `fastapi dev`.
- Idioma: los mensajes propios de la API están en español. Los errores 422 usan
  el formato y el texto estándar de FastAPI.

## 9. Preguntas abiertas

No queda ninguna abierta. El humano decidió P-01 a P-06 el 2026-12-29.

- [x] **P-01:** ¿cómo se representa una tarea sin asignar? *Decisión:*
  `assigned_to` es `null`. Afecta a CA-01 y CA-02.
- [x] **P-02:** ¿qué texto avisa de que una tarea no existe? *Decisión:* 404 con
  `{"detail": "Tarea no encontrada"}`. Afecta a CA-11.
- [x] **P-03:** ¿en qué orden se listan las tareas? *Decisión:* en orden
  creciente de `id`, que es el de creación. Afecta a CA-13.
- [x] **P-04:** ¿`storage.reset()` borra también el fichero de datos?
  *Decisión:* no, solo reinicia el estado en memoria, para que las pruebas no
  puedan borrar datos por accidente. No afecta al usuario.
- [x] **P-05:** ¿qué pasa al arrancar si el fichero ya contiene tareas, mientras
  HU-05 está pendiente? *Decisión:* no se cargan. La aplicación empieza vacía y
  la primera tarea que se crea sustituye el contenido del fichero, por lo que
  **las tareas de la sesión anterior se pierden**. Es una excepción temporal
  hasta HU-05, prevista para el sprint 2 (aún sin planificar).
- [x] **P-06:** ¿con qué código y qué texto se avisa de que la tarea no se ha
  podido guardar? *Decisión:* 500 con
  `{"detail": "No se ha podido guardar la tarea"}`, porque el fallo es del
  servidor y no de los datos enviados. Afecta a CA-16.

## 10. Historial de cambios

| Versión | Fecha | Cambio | CA afectados |
|---------|-------|--------|--------------|
| 0.0 | 2026-12-29 | Plantilla sin rellenar (sprint 0) | — |
| 1.0 | 2026-12-29 | Sprint 01: crear, consultar y listar tareas (HU-01, HU-02, HU-03) | Nuevos: CA-01…CA-08 (HU-01), CA-09…CA-12 (HU-02), CA-13 y CA-14 (HU-03). Modificados: ninguno. Eliminados: ninguno |
| 1.1 | 2026-12-29 | Sprint 01, correcciones tras el `criticator` (HU-01): P-01 a P-05 decididas, limitación de arranque detallada, ruta temporal obligatoria en las pruebas y alcance de las restricciones de la sección 4 | Nuevos: CA-15 (HU-01). Modificados: ninguno. Eliminados: ninguno |
| 1.2 | 2026-12-29 | Sprint 01, corrección tras el KO del `qa-tester` (HU-01, criterio HU-01-C6): qué ocurre si falla el guardado al crear (RN-05), error 500 en `POST /tasks`, P-06 abierta y fallo de guardado provocado en la interfaz de pruebas | Nuevos: CA-16…CA-20 (HU-01). Modificados: ninguno. Eliminados: ninguno |
| 1.3 | 2026-12-29 | Sprint 01, correcciones tras el `criticator` (HU-01): P-06 decidida, textos con Unicode no válido y horas no finitas fuera de alcance hasta HU-04, y RN-05 precisa el caso en que el fichero de datos no existía | Nuevos: ninguno. Modificados: ninguno. Eliminados: ninguno |
