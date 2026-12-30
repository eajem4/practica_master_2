# Sprint 05

**Estado:** Cerrado
**Inicio:** 2026-12-30
**Cierre:** 2026-12-30

Es el `último sprint`.

## Objetivo

El usuario podrá fiarse de que una tarea completada no deja trabajo pendiente en sus subtareas, y completar, crear y duplicar varias tareas de una vez, con el proyecto listo para entregar.

## Historias

En orden de trabajo, el de `docs/propuesta-subtareas.md` (bloque 5):

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-20 | Controlar el estado completado | M | Terminada |
| HU-21 | Completar todo de una vez | S | Terminada |
| HU-22 | Crear varias subtareas a la vez | M | Terminada |
| HU-23 | Duplicar una tarea | M | Terminada |

El detalle y los criterios están en `docs/backlog.md`, junto con las reglas comunes de la ampliación ("Ampliación de subtareas: común a HU-11 a HU-23").

HU-21, HU-22 y HU-23 dependen de HU-20. El formato del fichero de datos no cambia, y los ficheros actuales se siguen cargando aunque tengan tareas completadas con descendientes sin completar (HU-20-C7).

## Decisiones del humano para este sprint

Tomadas el 2026-12-29:

1. **El bloque 5 entero va en este sprint**, aunque lo habitual es de 1 a 3 historias.
2. **Excepción aprobada en la spec:** completar todo de una vez cambia solo el estado, aunque "Fuera de alcance" descarta modificar solo algunos datos. RN-09 sigue igual para `PUT` (HU-21).

Tomadas el 2026-12-30:

3. **Es el `último sprint`.**
4. **Detalles visibles de HU-20 a HU-23:** están en sus criterios, en el backlog.
5. **Orden de los identificadores al duplicar:** confirmado como está en HU-23-C8, nivel a nivel y, dentro de cada nivel, en el orden de los identificadores de las originales.

Tomadas el 2026-12-30, al aprobar el sprint:

6. **Sprint aprobado:** el objetivo y las cuatro historias, HU-20 a HU-23.
7. **Límites conocidos que se aceptan y se anotan en la spec:** un número de más de 4300 cifras da 400 y no 422; `/tasks/1.0` se trata como la tarea 1; se aceptan cuerpos en UTF-16 y UTF-32; y `/docs` muestra en los 422 los campos `input` y `ctx`, que la API no envía.
8. **Deuda menor que se acepta sin cambios:**
   - al guardar se pierden los permisos puestos a mano en el fichero de datos;
   - un corte de luz podría perder el último guardado;
   - varias consultas sueltas durante una eliminación en cascada pueden ver unas tareas borradas y otras no;
   - el límite de 10 niveles está escrito en dos sitios;
   - `app/main.py` sustituye `app.openapi`;
   - nueve líneas de `tests/` son demasiado largas;
   - los límites ya aceptados en el sprint 04: suma de horas no finita, "ø" y "ł", y `q` formado solo por marcas.
9. **Dos casos precisados:** un `parent_id` no válido dentro de la lista también se ignora (HU-22-C9), y con datos anteriores una subtarea pendiente puede pasar a `en progreso` aunque su padre esté completado (HU-20-C8).
10. **Descartado por el humano:** probar con Python 3.13 y decir en el `README.md` que solo se ha probado en Linux.

Tomada el 2026-12-30, al revisar el borrador de la spec:

11. **`PUT` sin `status` ni `parent_id` (P-30):** si se envía a una subtarea completada con el padre completado, se acepta (200): vuelve a `pendiente` y pasa a ser principal (HU-12-C3), porque cuenta el resultado final (HU-20-C12). El 409 "La tarea padre está completada" se aplica cuando se envía el mismo `parent_id` o el de otro padre completado. Precisa HU-20-C13, sin criterios nuevos.

**Medidas para compensar el tamaño**, de `docs/propuesta-subtareas.md`:

- Antes de aprobar la spec, comprobar que cada regla y cada error tienen un CA.
- Incluir en la spec qué debe mostrar `/docs`, y comprobar que FastAPI lo permite (lección del sprint 03).
- Llevar al backlog cada comportamiento visible en cuanto se decida.
- Hacer un commit por tarea al programar, con la suite en verde para las tareas ya hechas. Los commits los hace el humano.

**Lecciones del sprint 04:**

- Resolver los detalles visibles antes de aprobar el sprint: hecho el 2026-12-30.
- Revisar qué datos de ejemplo de la spec y de las pruebas dejan de ser válidos, y declarar sus CA como `Modificado`: ver los avisos siguientes.
- Repasar las advertencias de cada tarea antes de darla por hecha. En el sprint 04, las pruebas no detectaron que se había incumplido una.

## Avisos para el arquitecto

- **Trabajo de ejemplo:** el de la sección 7 de la spec, que también usa `tests/utilidades.py`, crea la tarea 4 sin completar dentro de la 2, completada, y HU-20-C3 lo rechazará. CA-245, CA-246, CA-253 y CA-267 pasan a `Modificado`. Lo más sencillo, según el `criticator`, es cargar ese ejemplo desde un fichero, que HU-20-C7 permite. Hay que revisar también los demás datos de ejemplo.
- **`/docs`:** CA-195 pasa a `Modificado`, porque exige exactamente diez operaciones y ahora serán trece. CA-197 también, porque debe comprobar los textos nuevos de los 409: "La tarea padre está completada" en `POST /tasks` y `PUT /tasks/{id}`, y "La tarea tiene descendientes sin completar" en `PUT /tasks/{id}`. Los 409 de las rutas nuevas también deben mostrar todos sus textos.
- **Un solo guardado:** en HU-21, HU-22 y HU-23, la comprobación, el guardado y el cambio en memoria van dentro del cerrojo, con un solo guardado para todas las tareas. O se hace todo o no cambia nada.
- **Uso simultáneo:** HU-22-C11 necesita una prueba con varias listas creadas a la vez.
- **Errores en una lista:** la sección 5.6 de la spec describe `loc` para un solo dato; HU-22-C3 añade la posición en la lista, por ejemplo `["body", 1, "title"]`.
- **Límites conocidos:** anotar en la spec los cuatro de la decisión 7, sin cambiar el comportamiento. Según el cierre del sprint 02, hoy la spec pide otra cosa en RN-07 (números), la sección 5 (`id` de la ruta) y las secciones 5.1 y 5.4 (codificación del cuerpo); los campos `input` y `ctx` se tratan en la 5.6.
- **Dos casos que necesitan un CA:**
  - HU-22-C9: en la lista, una tarea con un `parent_id` no válido, como `"abc"`, se crea dentro de la tarea de la ruta; no da 422.
  - HU-20-C8: con datos anteriores, una subtarea pendiente pasa a `en progreso` aunque su padre esté completado; no da 409.

## Entrega

Por ser el `último sprint`, antes de cerrarlo:

- **Rúbrica:** los cinco criterios deben estar cubiertos y comprobados. Lo pendiente cuenta como BLOQUEANTE.

  | Criterio | Qué se comprueba |
  |----------|------------------|
  | 1. Estructura | Al menos tres archivos, `requirements.txt` y `README.md` (CA-77, CA-82, CA-83) |
  | 2. Modelo `Task` | Los siete campos del enunciado, los tipos y el rechazo de prioridades y estados no válidos |
  | 3. Endpoints CRUD | Los cinco siguen respondiendo 201, 200, 204 y 404; las tareas sin padre ni subtareas funcionan igual que antes |
  | 4. Persistencia | Lo creado se recupera al consultarlo y después de reiniciar |
  | 5. Arranque y uso de IA | `fastapi dev` arranca sin errores y el `README.md` dice qué asistente se ha usado, con dos o tres prompts (CA-78 a CA-81) |

- **Comprobación manual, a cargo del humano:** CA-77 a CA-84. Son el `README.md`, el arranque con `fastapi dev` desde una copia limpia y el .zip. No llevan prueba automática. La sección 7 de la spec dice quién ejecuta y quién revisa cada uno; la evidencia se recoge en el informe del `qa-tester`.
- **.zip definitivo:** lo genera el humano desde la etiqueta `cierre-05`, y repite con él CA-82 y CA-84. No lleva `.venv` ni `.git`, incluye la carpeta `db/` y su `db/tareas.json` no tiene tareas.
- **`README.md`:** lo escribe el humano antes del paso 8. Debe describir:
  - las tres operaciones nuevas: completar todo, crear varias subtareas y duplicar;
  - la regla del estado completado y los nuevos motivos del error 409;
  - que un `PUT` sin `status` devuelve la tarea a `pendiente`, es decir, reabre una tarea completada, con los dos casos de una subtarea cuyo padre está completado (HU-20-C13): si se envía el mismo `parent_id`, o el de otro padre completado, se rechaza (409); si tampoco se envía `parent_id`, se acepta y la tarea pasa a ser principal.

## Fuera del sprint

- Completar el padre automáticamente al completar la última subtarea (HU-20-C6).
- Corregir los datos anteriores que no cumplan la regla del estado completado: se cargan sin cambios (HU-20-C7).
- Lo demás que la propuesta descarta: sumar horas dentro de `effort_hours`, dependencias entre tareas, usuarios con contraseña, base de datos y Docker.
- Corregir la deuda técnica de los sprints 02, 03 y 04, aceptada en las decisiones 7 y 8. Solo se añade la prueba de uso simultáneo de HU-22-C11.

## Tareas

Cada tarea se puede guardar en un commit propio: al terminarla, están en verde sus CA, los de las tareas anteriores y los de los sprints 1 a 4 que este sprint no modifica. Los CA de las tareas siguientes pueden seguir en rojo.

**CA modificados:**

- CA-245, CA-246, CA-253 y CA-267: siguen en verde desde que el `tester` carga el "Trabajo de ejemplo" desde un fichero (paso 4), y no necesitan cambios en `app/`. S5-T01 debe mantenerlos en verde.
- CA-195 y CA-197: en rojo hasta S5-T04, que añade la última ruta. Si sus pruebas están separadas por ruta, cada caso pasa a verde con la tarea que toca esa ruta.

**CA nuevos que ya pasan antes de programar:** los que comprueban que algo se permite o se carga, o un orden que ya se cumple: CA-279, CA-286, CA-291 a CA-305 y CA-309. Es lo esperado: protegen de que HU-20 rechace de más.

### S5-T01 — Controlar el estado completado

- **Qué:** rechazar con 409, al crear y al modificar, los cambios que no cumplen RN-24, detrás del ciclo y del máximo de niveles, y mostrar en `/docs` los textos nuevos de los 409 de `POST /tasks` y `PUT /tasks/{id}`. Advertencias:
  - Comprobar dentro del mismo cerrojo en el que se guarda.
  - Completar mira todas las descendientes; crear, mover y reabrir, solo el padre directo.
  - Comparar la tarea guardada con el resultado final: si no cambian ni el padre ni el paso a `completada` o desde ella, no se rechaza nada.
  - No comprobar RN-24 al cargar el fichero.
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-245, CA-246, CA-253, CA-267, CA-279, CA-280, CA-281, CA-282, CA-283, CA-284, CA-285, CA-286, CA-287, CA-288, CA-289, CA-290, CA-291, CA-292, CA-293, CA-294, CA-295, CA-296, CA-297, CA-298, CA-299, CA-300, CA-301, CA-302, CA-303, CA-304, CA-305, CA-306, CA-307, CA-308, CA-309
- **Hecho cuando:** pasan los tests de esos CA, y los de los sprints 1 a 4 siguen en verde, salvo CA-195 y CA-197.

### S5-T02 — Completar todo de una vez

- **Qué:** añadir `POST /tasks/{id}/complete` (sección 5.13, RN-25 y RN-28). Advertencias:
  - Comprobar, guardar una sola vez y cambiar la memoria, todo dentro del mismo cerrojo; primero el fichero y después la memoria. Las pruebas no detectan si algo queda fuera del cerrojo: se revisa leyendo el código.
  - Preparar también el árbol de la respuesta dentro de ese cerrojo: si se suelta antes, otra petición puede cambiar o eliminar la tarea. El `Lock` no es reentrante, así que llamar dentro a `construir_arbol`, que lo toma, bloquea la aplicación: hay que separar la parte que no lo toma.
  - No modificar las tareas guardadas en memoria antes de que el guardado termine bien.
  - Si ya estaba todo completado, no escribir en el fichero.
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-310, CA-311, CA-312, CA-313, CA-314, CA-315, CA-316, CA-317, CA-318, CA-319, CA-320, CA-370
- **Hecho cuando:** pasan los tests de CA-310 a CA-320 y CA-370, y los de S5-T01 y los sprints 1 a 4 siguen en verde, salvo CA-195 y CA-197.

### S5-T03 — Crear varias subtareas a la vez

- **Qué:** añadir `POST /tasks/{id}/subtasks` (sección 5.14, RN-26 y RN-28), con una lista de una tarea como mínimo y una prueba de uso simultáneo. Advertencias:
  - El modelo de cada elemento no debe tener `parent_id`: con `TaskCreate`, `"abc"` daría 422 (CA-342). Las validaciones se comparten con `TaskCreate`, sin copiarlas. `TaskCreate` y `Task` conservan sus campos y sus ejemplos (CA-196 y CA-198), y el modelo nuevo no hereda un ejemplo con `parent_id`.
  - Calcular los identificadores, comprobar, guardar una sola vez y cambiar la memoria, todo dentro del mismo cerrojo. No llamar a `crear` por cada tarea: guardaría varias veces y, dentro del cerrojo, bloquearía la aplicación.
  - Cambiar el siguiente identificador solo después de guardar.
  - Aquí el padre inexistente da 404, no el 422 de `POST /tasks`.
- **Ficheros:** `app/models.py`, `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-321, CA-322, CA-323, CA-324, CA-325, CA-326, CA-327, CA-328, CA-329, CA-330, CA-331, CA-332, CA-333, CA-334, CA-335, CA-336, CA-337, CA-338, CA-339, CA-340, CA-341, CA-342, CA-343, CA-344, CA-345, CA-346, CA-347, CA-366, CA-368
- **Hecho cuando:** pasan los tests de CA-321 a CA-347, CA-366 y CA-368, y los de las tareas anteriores y los sprints 1 a 4 siguen en verde, salvo CA-195 y CA-197.

### S5-T04 — Duplicar una tarea

- **Qué:** añadir `POST /tasks/{id}/duplicate` (sección 5.15, RN-27 y RN-28). Es la última ruta, así que completa los códigos, los textos de los 409 y las respuestas de `/docs`. Advertencias:
  - Comprobar, calcular los identificadores, guardar una sola vez, cambiar la memoria y preparar el árbol de la respuesta, todo dentro del mismo cerrojo, que no es reentrante. Las pruebas no detectan si algo queda fuera del cerrojo: se revisa leyendo el código.
  - Dentro de cada nivel, ordenar las originales por identificador, no por padre (CA-349). `calcular_rama` da conjuntos, que no tienen orden.
  - Cambiar el siguiente identificador solo después de guardar.
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-195, CA-197, CA-348, CA-349, CA-350, CA-351, CA-352, CA-353, CA-354, CA-355, CA-356, CA-357, CA-358, CA-359, CA-360, CA-361, CA-362, CA-363, CA-364, CA-365, CA-367, CA-369
- **Hecho cuando:** pasan los tests de esos CA, y la suite completa está en verde.

### Cobertura

HU-21-C5 está retirado: no lleva CA. HU-20-C1 lo cubre también CA-50, de un sprint anterior y sin cambios, para una tarea sin descendientes.

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-195 | Modificado | HU-21-C1, HU-22-C1, HU-23-C1 (antes HU-11-C4, HU-11-C5, HU-12-C5, HU-14-C5, HU-16-C7, HU-17-C5, HU-18-C5, HU-19-C1) | S5-T04 |
| CA-197 | Modificado | HU-20-C2, HU-20-C3, HU-20-C4, HU-22-C5, HU-22-C6, HU-23-C7 (antes HU-11-C4, HU-11-C5, HU-12-C5, HU-12-C6) | S5-T04 |
| CA-245 | Modificado | HU-20-C7 (antes HU-17-C1, HU-17-C2, HU-17-C3) | S5-T01 |
| CA-246 | Modificado | HU-20-C7 (antes HU-17-C1, HU-17-C2, HU-17-C3) | S5-T01 |
| CA-253 | Modificado | HU-20-C7 (antes HU-17-C4) | S5-T01 |
| CA-267 | Modificado | HU-20-C7 (antes HU-19-C1) | S5-T01 |
| CA-279 | Nuevo | HU-20-C1 | S5-T01 |
| CA-280 | Nuevo | HU-20-C2 | S5-T01 |
| CA-281 | Nuevo | HU-20-C2 | S5-T01 |
| CA-282 | Nuevo | HU-20-C2 | S5-T01 |
| CA-283 | Nuevo | HU-20-C3 | S5-T01 |
| CA-284 | Nuevo | HU-20-C3 | S5-T01 |
| CA-285 | Nuevo | HU-20-C3 | S5-T01 |
| CA-286 | Nuevo | HU-20-C3 | S5-T01 |
| CA-287 | Nuevo | HU-20-C4 | S5-T01 |
| CA-288 | Nuevo | HU-20-C4 | S5-T01 |
| CA-289 | Nuevo | HU-20-C5 | S5-T01 |
| CA-290 | Nuevo | HU-20-C5 | S5-T01 |
| CA-291 | Nuevo | HU-20-C5 | S5-T01 |
| CA-292 | Nuevo | HU-20-C6 | S5-T01 |
| CA-293 | Nuevo | HU-20-C7 | S5-T01 |
| CA-294 | Nuevo | HU-20-C8 | S5-T01 |
| CA-295 | Nuevo | HU-20-C8 | S5-T01 |
| CA-296 | Nuevo | HU-20-C8 | S5-T01 |
| CA-297 | Nuevo | HU-20-C1, HU-20-C8 | S5-T01 |
| CA-298 | Nuevo | HU-20-C9 | S5-T01 |
| CA-299 | Nuevo | HU-20-C9 | S5-T01 |
| CA-300 | Nuevo | HU-20-C10 | S5-T01 |
| CA-301 | Nuevo | HU-20-C10 | S5-T01 |
| CA-302 | Nuevo | HU-20-C10 | S5-T01 |
| CA-303 | Nuevo | HU-20-C10 | S5-T01 |
| CA-304 | Nuevo | HU-20-C11 | S5-T01 |
| CA-305 | Nuevo | HU-20-C12 | S5-T01 |
| CA-306 | Nuevo | HU-20-C12 | S5-T01 |
| CA-307 | Nuevo | HU-20-C2, HU-20-C12 | S5-T01 |
| CA-308 | Nuevo | HU-20-C13 | S5-T01 |
| CA-309 | Nuevo | HU-20-C12, HU-20-C13 | S5-T01 |
| CA-310 | Nuevo | HU-21-C1 | S5-T02 |
| CA-311 | Nuevo | HU-21-C1 | S5-T02 |
| CA-312 | Nuevo | HU-21-C2 | S5-T02 |
| CA-313 | Nuevo | HU-21-C1 | S5-T02 |
| CA-314 | Nuevo | HU-21-C3 | S5-T02 |
| CA-315 | Nuevo | HU-21-C3 | S5-T02 |
| CA-316 | Nuevo | HU-21-C4 | S5-T02 |
| CA-317 | Nuevo | HU-21-C4, HU-04-C10 | S5-T02 |
| CA-318 | Nuevo | HU-21-C6 | S5-T02 |
| CA-319 | Nuevo | HU-21-C1 | S5-T02 |
| CA-320 | Nuevo | HU-21-C7 | S5-T02 |
| CA-321 | Nuevo | HU-22-C1 | S5-T03 |
| CA-322 | Nuevo | HU-22-C1 | S5-T03 |
| CA-323 | Nuevo | HU-22-C1 | S5-T03 |
| CA-324 | Nuevo | HU-22-C2 | S5-T03 |
| CA-325 | Nuevo | HU-22-C2, HU-22-C9 | S5-T03 |
| CA-326 | Nuevo | HU-22-C2, HU-22-C3 | S5-T03 |
| CA-327 | Nuevo | HU-22-C3 | S5-T03 |
| CA-328 | Nuevo | HU-22-C3 | S5-T03 |
| CA-329 | Nuevo | HU-22-C3 | S5-T03 |
| CA-330 | Nuevo | HU-22-C3 | S5-T03 |
| CA-331 | Nuevo | HU-22-C4 | S5-T03 |
| CA-332 | Nuevo | HU-22-C5 | S5-T03 |
| CA-333 | Nuevo | HU-22-C5 | S5-T03 |
| CA-334 | Nuevo | HU-22-C6 | S5-T03 |
| CA-335 | Nuevo | HU-22-C6 | S5-T03 |
| CA-336 | Nuevo | HU-22-C7 | S5-T03 |
| CA-337 | Nuevo | HU-22-C7 | S5-T03 |
| CA-338 | Nuevo | HU-22-C7 | S5-T03 |
| CA-339 | Nuevo | HU-22-C8 | S5-T03 |
| CA-340 | Nuevo | HU-22-C2, HU-04-C10 | S5-T03 |
| CA-341 | Nuevo | HU-22-C2, HU-04-C10 | S5-T03 |
| CA-342 | Nuevo | HU-22-C9 | S5-T03 |
| CA-343 | Nuevo | HU-22-C10 | S5-T03 |
| CA-344 | Nuevo | HU-22-C10 | S5-T03 |
| CA-345 | Nuevo | HU-22-C10, HU-04-C10 | S5-T03 |
| CA-346 | Nuevo | HU-22-C11 | S5-T03 |
| CA-347 | Nuevo | HU-22-C11 | S5-T03 |
| CA-348 | Nuevo | HU-23-C1, HU-23-C8 | S5-T04 |
| CA-349 | Nuevo | HU-23-C8 | S5-T04 |
| CA-350 | Nuevo | HU-23-C1 | S5-T04 |
| CA-351 | Nuevo | HU-23-C4 | S5-T04 |
| CA-352 | Nuevo | HU-23-C2 | S5-T04 |
| CA-353 | Nuevo | HU-23-C2 | S5-T04 |
| CA-354 | Nuevo | HU-23-C3 | S5-T04 |
| CA-355 | Nuevo | HU-23-C3 | S5-T04 |
| CA-356 | Nuevo | HU-23-C1 | S5-T04 |
| CA-357 | Nuevo | HU-23-C1 | S5-T04 |
| CA-358 | Nuevo | HU-23-C5 | S5-T04 |
| CA-359 | Nuevo | HU-23-C5 | S5-T04 |
| CA-360 | Nuevo | HU-23-C5 | S5-T04 |
| CA-361 | Nuevo | HU-23-C6 | S5-T04 |
| CA-362 | Nuevo | HU-23-C6, HU-04-C10 | S5-T04 |
| CA-363 | Nuevo | HU-23-C7 | S5-T04 |
| CA-364 | Nuevo | HU-23-C2, HU-23-C7 | S5-T04 |
| CA-365 | Nuevo | HU-20-C9, HU-23-C7 | S5-T04 |
| CA-366 | Nuevo | HU-22-C1, HU-22-C8, HU-22-C9 | S5-T03 |
| CA-367 | Nuevo | HU-21-C1, HU-22-C1, HU-23-C1 | S5-T04 |
| CA-368 | Nuevo | HU-22-C1 | S5-T03 |
| CA-369 | Nuevo | HU-23-C1 | S5-T04 |
| CA-370 | Nuevo | HU-21-C2 | S5-T02 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-20, HU-21, HU-22 y HU-23. Con ellas, las 23 historias del backlog están terminadas.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - Tests y mypy: 582 pruebas en verde y `mypy app` sin errores.
  - `qa-tester`: OK con avisos. Los 98 CA del sprint (92 nuevos y 6 modificados) en OK y 0 KO. CA-77, CA-80, CA-81 y CA-83, también en OK. Los dos avisos están resueltos:
    - W1: el `README.md` no estaba completo. Resuelto en `5d1307f`.
    - W2: faltaba la instalación limpia (CA-78 y CA-79). La hizo después la sesión principal, desde `git archive HEAD` y con el `README.md` de ese momento: la instalación fue correcta, `fastapi dev` arrancó en el puerto 8000, `/tasks`, `/docs` y `/openapi.json` respondieron 200, crear una tarea dio 201 y consultarla, 200. Las 582 pruebas pasaron y `mypy` no dio errores.
    - No comprobado: Windows ni `/docs` en un navegador.
  - `criticator` (`final`, sobre `5d1307f`): APTO CON RIESGOS, sin BLOQUEANTE. Los cinco criterios de la rúbrica en OK y sin preguntas abiertas.
    - R1, RIESGO RÚBRICA, aceptado por el humano el 2026-12-30 sin cambios: `POST /tasks` y `PUT /tasks/{id}` pueden responder 409 por el estado completado. Hace falta `parent_id`, así que no ocurre usando solo los campos del enunciado.
    - S1, SUGERENCIA, aceptada: el comando del .zip de la spec no lleva prefijo, y CA-82 pide la carpeta del proyecto. No se reabre la spec: el .zip se generará con `git archive --format=zip --prefix=proyecto/`.
    - S2, SUGERENCIA, resuelta en este cierre: los avisos para el sprint 5 de `docs/backlog.md` hablaban en futuro de cosas ya hechas.
    - S3, SUGERENCIA, aceptada: el `README.md` incluye en la estructura del proyecto una fila sobre `AGENTS.md`, `CLAUDE.md` y `.claude/`.
- **Pendiente de la entrega:** CA-82 y CA-84 no están comprobados con el .zip definitivo. Se comprueban cuando se genere desde la etiqueta `cierre-05`, después de unir la rama con `main`.
- **Deuda técnica:** aceptada por el humano sin cambios, y no genera historias nuevas:
  - La deuda menor de la decisión 8 de este sprint, que incluye los límites aceptados en el sprint 04.
  - Los cuatro límites conocidos de la decisión 7, anotados en la spec.
- **Qué ha funcionado:**
  - Decidir los detalles visibles antes de aprobar el sprint, como pedía la lección del sprint 04. Solo quedó por precisar un caso de `PUT`, que se resolvió al revisar el borrador de la spec (decisión 11).
  - Probar la instalación en una copia limpia antes de la entrega, y no solo en el entorno de trabajo.
- **Qué cambiar en el próximo sprint:** nada; es el `último sprint`.
