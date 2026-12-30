# Sprint 05

**Estado:** Aprobado (2026-12-30)
**Inicio:** 2026-12-30
**Cierre:** —

Es el `último sprint`.

## Objetivo

El usuario podrá fiarse de que una tarea completada no deja trabajo pendiente en sus subtareas, y completar, crear y duplicar varias tareas de una vez, con el proyecto listo para entregar.

## Historias

En orden de trabajo, el de `docs/propuesta-subtareas.md` (bloque 5):

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-20 | Controlar el estado completado | M | — |
| HU-21 | Completar todo de una vez | S | — |
| HU-22 | Crear varias subtareas a la vez | M | — |
| HU-23 | Duplicar una tarea | M | — |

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
  - que un `PUT` sin `status` devuelve la tarea a `pendiente`, es decir, reabre una tarea completada, y que se rechaza si su padre está completado (HU-20-C13).

## Fuera del sprint

- Completar el padre automáticamente al completar la última subtarea (HU-20-C6).
- Corregir los datos anteriores que no cumplan la regla del estado completado: se cargan sin cambios (HU-20-C7).
- Lo demás que la propuesta descarta: sumar horas dentro de `effort_hours`, dependencias entre tareas, usuarios con contraseña, base de datos y Docker.
- Corregir la deuda técnica de los sprints 02, 03 y 04, aceptada en las decisiones 7 y 8. Solo se añade la prueba de uso simultáneo de HU-22-C11.

## Tareas

<!-- La rellena el arquitecto -->

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
