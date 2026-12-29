# Sprint 01

**Estado:** Cerrado
**Inicio:** 2026-12-29
**Cierre:** 2026-12-29

## Objetivo

El usuario podrá crear tareas, consultar una por su identificador y ver la lista completa.

## Historias

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-01 | Crear una tarea | M | Terminada |
| HU-02 | Consultar una tarea | S | Terminada |
| HU-03 | Listar todas las tareas | S | Terminada |

El detalle y los criterios están en `docs/backlog.md`.

## Fuera del sprint

- Rechazar prioridades, estados, horas o títulos en blanco no válidos, e ignorar el identificador enviado al crear (HU-04). En este sprint solo se exige rechazar una tarea sin título.
- Garantizar que las tareas se conservan al reiniciar la aplicación (HU-05).
- Modificar tareas (HU-06) y eliminarlas (HU-07).
- Las instrucciones completas de instalación y arranque (HU-08) y la documentación del uso de IA (HU-09). El `README.md` sí debe describir lo que se añade en este sprint.

## Tareas

### S1-T01 — Modelos de la tarea

- **Qué:** definir `Task` y `TaskCreate` con los campos, tipos básicos y valores por defecto de la sección 4 de la spec. El rechazo de valores no válidos queda para HU-04. No cubre ningún CA por sí sola: es la base de las tareas siguientes.
- **Ficheros:** `app/models.py` (se crea)
- **Criterios:** ninguno (justificado en "Qué")
- **Hecho cuando:** `TaskCreate` con solo `title` toma los valores por defecto de la sección 4, y `Task` tiene los siete campos.

### S1-T02 — Almacenamiento de las tareas

- **Qué:** mantener las tareas y el siguiente `id`, guardarlas en `storage.RUTA_DB` con el formato de RN-03 y dar contenido a `storage.reset()`; `storage.cargar()` no cambia. No cubre ningún CA por sí sola: los CA se comprueban a través de los endpoints.
- **Ficheros:** `app/storage.py` (se modifica)
- **Criterios:** ninguno (justificado en "Qué")
- **Hecho cuando:** guardar una tarea la escribe en la ruta que tenga `storage.RUTA_DB` en ese momento, y `storage.reset()` deja la lista vacía y el siguiente `id` en 1 sin tocar el fichero.

### S1-T03 — Crear una tarea

- **Qué:** añadir `POST /tasks` y registrar el router en la aplicación.
- **Ficheros:** `app/routers/tareas.py` (se crea), `app/main.py` (se modifica)
- **Criterios:** CA-01, CA-02, CA-03, CA-04, CA-05, CA-06, CA-07, CA-08, CA-15
- **Hecho cuando:** pasan los tests de CA-01 a CA-08 y de CA-15, y `POST /tasks` aparece en `/docs`.

### S1-T04 — Consultar una tarea

- **Qué:** añadir `GET /tasks/{id}`, con el 404 cuando la tarea no existe.
- **Ficheros:** `app/routers/tareas.py` y, si hace falta, `app/storage.py` (se modifican)
- **Criterios:** CA-09, CA-10, CA-11, CA-12
- **Hecho cuando:** pasan los tests de CA-09 a CA-12.

### S1-T05 — Listar las tareas

- **Qué:** añadir `GET /tasks`, con las tareas en orden creciente de `id`.
- **Ficheros:** `app/routers/tareas.py` y, si hace falta, `app/storage.py` (se modifican)
- **Criterios:** CA-13, CA-14
- **Hecho cuando:** pasan los tests de CA-13 y CA-14, y la suite completa está en verde.

### S1-T06 — Fallo al guardar una tarea nueva

- **Qué:** hacer que un guardado fallido, por cualquier causa y no solo por errores de disco, conserve el fichero de datos anterior y que `POST /tasks` responda con el error 500 de la sección 5.1 (RN-05).
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-16, CA-17, CA-18, CA-19, CA-20
- **Hecho cuando:** pasan los tests de CA-16 a CA-20 y la suite completa sigue en verde.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-01 | Nuevo | HU-01-C1 | S1-T03 |
| CA-02 | Nuevo | HU-01-C1 | S1-T03 |
| CA-03 | Nuevo | HU-01-C2 | S1-T03 |
| CA-04 | Nuevo | HU-01-C3 | S1-T03 |
| CA-05 | Nuevo | HU-01-C4 | S1-T03 |
| CA-06 | Nuevo | HU-01-C5 | S1-T03 |
| CA-07 | Nuevo | HU-01-C5 | S1-T03 |
| CA-08 | Nuevo | HU-01-C4 | S1-T03 |
| CA-09 | Nuevo | HU-02-C1, HU-01-C2 | S1-T04 |
| CA-10 | Nuevo | HU-02-C2 | S1-T04 |
| CA-11 | Nuevo | HU-02-C3 | S1-T04 |
| CA-12 | Nuevo | HU-02-C4 | S1-T04 |
| CA-13 | Nuevo | HU-03-C1 | S1-T05 |
| CA-14 | Nuevo | HU-03-C2 | S1-T05 |
| CA-15 | Nuevo | HU-01-C2 | S1-T03 |
| CA-16 | Nuevo | HU-01-C6 | S1-T06 |
| CA-17 | Nuevo | HU-01-C6 | S1-T06 |
| CA-18 | Nuevo | HU-01-C6 | S1-T06 |
| CA-19 | Nuevo | HU-01-C6 | S1-T06 |
| CA-20 | Nuevo | HU-01-C6 | S1-T06 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-01, HU-02 y HU-03.
- **Vuelven al backlog, y por qué:** ninguna. Entra en el backlog un criterio nuevo, HU-04-C10: responder siempre de forma legible a una petición no válida (sugerencia S1 del `criticator`).
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - Tests y mypy, según el `qa-tester`: 20 pruebas en verde y `mypy app` sin errores.
  - `qa-tester`, primera auditoría (spec 1.1): KO, porque un guardado fallido dejaba vacío el fichero de datos. Se resolvió con HU-01-C6, RN-05, CA-16 a CA-20 y S1-T06.
  - `qa-tester`, segunda auditoría (spec 1.3): OK con 2 WARNING. 20 CA OK y 0 KO.
  - `criticator` (`final`): APTO, sin BLOQUEANTE, RIESGO RÚBRICA ni INCOHERENCIA, con cuatro SUGERENCIA.
- **Deuda técnica:** al guardar se sustituye `db/tareas.json` y se pierden los permisos que se le hayan puesto a mano. El humano acepta sin más acción que pueda quedar un fichero `.tmp` si el proceso muere al guardar (ya está en `.gitignore`) y que nueve líneas de `tests/` superen los 79 caracteres.
- **Qué ha funcionado:** la auditoría del `qa-tester` probó más allá de los CA y encontró una pérdida de datos con los 15 CA de entonces en verde. Corregirla a través de la spec dejó el caso cubierto con criterios y pruebas.
- **Qué cambiar en el próximo sprint:**
  - Si una historia guarda datos, sus criterios incluyen desde el principio qué pasa si falla el guardado. En este sprint faltaba, apareció en el paso 7 y obligó a repetir los pasos 2 a 7.
  - Si un agente detecta un riesgo de perder datos, el humano decide sobre él antes del paso siguiente y no se aplaza como deuda técnica. El `refactorizador` ya había señalado este en el paso 6 y se propuso aplazarlo a HU-05.
  - Antes de lanzar agentes que ejecuten las pruebas, comprobar que `db/tareas.json` no tiene tareas, sobre todo si se ha probado el ejemplo del `README.md`.
