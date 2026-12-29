# Sprint 03

**Estado:** Cerrado
**Inicio:** 2026-12-29
**Cierre:** 2026-12-30

## Objetivo

El usuario podrá dividir una tarea en subtareas, reorganizarlas, ver de qué tareas cuelgan y eliminarlas en conjunto, y la jerarquía se conservará al reiniciar.

## Historias

En orden de trabajo, el de `docs/propuesta-subtareas.md` (bloque 3):

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-11 | Crear una subtarea | M | Terminada |
| HU-12 | Mover una tarea | M | Terminada |
| HU-13 | Conservar la jerarquía al reiniciar | M | Terminada |
| HU-14 | Ver las subtareas y la ruta | S | Terminada |
| HU-15 | Eliminar en cascada | M | Terminada |

El detalle y los criterios están en `docs/backlog.md`, junto con las reglas comunes de la ampliación ("Ampliación de subtareas: común a HU-11 a HU-23").

HU-12 a HU-15 dependen de HU-11.

## Decisiones del humano para este sprint

Tomadas el 2026-12-29:

1. **El bloque 3 entero va en este sprint**, aunque lo habitual es de 1 a 3 historias. No es el `último sprint`.
2. **Cambios aprobados en la spec:** RN-06, RN-08 y RN-10 se sustituyen por reglas nuevas, como explica "Choca con" en HU-11, HU-13 y HU-15. Las antiguas se marcan como sustituidas, no se borran.
3. **Rúbrica, criterio 3:** eliminar una tarea sin subtareas sigue dando 204. Con subtareas y sin pedir la cascada, da 409.

**Medidas para compensar el tamaño**, de `docs/propuesta-subtareas.md`:

- Antes de aprobar la spec, comprobar que cada regla y cada error tienen un CA.
- Incluir en la spec qué debe mostrar `/docs`.
- Llevar al backlog cada comportamiento visible en cuanto se decida.
- Hacer un commit por tarea al programar, con la suite en verde para las tareas ya hechas. Los commits los hace el humano.

## Fuera del sprint

- Filtrar el listado, ver el progreso, ver el árbol y el resumen de carga de trabajo (HU-16 a HU-19): sprint 4.
- Controlar el estado completado, completar todo de una vez, crear varias subtareas a la vez y duplicar una tarea (HU-20 a HU-23): sprint 5. Mientras tanto, se puede completar una tarea que tiene subtareas sin completar.
- Lo que la propuesta descarta: completar el padre automáticamente, sumar horas dentro de `effort_hours`, dependencias entre tareas, usuarios con contraseña, base de datos y Docker.
- La deuda técnica aceptada en el cierre del sprint 02.

## Tareas

Cada tarea se puede guardar en un commit propio: al terminarla, están en verde sus CA, los de las tareas anteriores y los de los sprints 1 y 2. Los CA de las tareas siguientes pueden seguir en rojo.

### S3-T01 — Crear una subtarea

- **Qué:** añadir `parent_id` a los modelos y al fichero de datos (RN-12), y rechazar al crear un padre que no existe (RN-15) o que ya está en el nivel 10 (RN-16). Estas comprobaciones, el guardado y el cambio en memoria van dentro del mismo cerrojo.
- **Ficheros:** `app/models.py`, `app/storage.py`, `app/routers/tareas.py` (se modifican); `app/main.py`, si hace falta para el formato del error 422
- **Criterios:** CA-01, CA-02, CA-03, CA-04, CA-07, CA-09, CA-10, CA-15, CA-48, CA-50, CA-51, CA-52, CA-53, CA-58, CA-59, CA-60, CA-96, CA-112, CA-114, CA-115, CA-121, CA-122, CA-123, CA-124, CA-125, CA-126, CA-127, CA-128, CA-129, CA-130, CA-131, CA-132, CA-133, CA-134, CA-186, CA-196, CA-198
- **Hecho cuando:** pasan los tests de esos CA y los de los sprints 1 y 2.

### S3-T02 — No eliminar una tarea con subtareas

- **Qué:** responder 409 al eliminar una tarea que tiene subtareas, sin borrar nada (RN-14). La comprobación va dentro del mismo cerrojo que la eliminación.
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-164, CA-165, CA-166, CA-167, CA-168
- **Hecho cuando:** pasan los tests de CA-164 a CA-168, y los de S3-T01 y los sprints 1 y 2 siguen en verde.

### S3-T03 — Mover una tarea

- **Qué:** comprobar al modificar que el padre existe (RN-15), que no se forma un ciclo (RN-17) y que ni la tarea ni sus descendientes pasan del nivel 10 (RN-16), en el orden de la sección 5.4 y dentro del mismo cerrojo que el guardado.
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-145, CA-146, CA-147, CA-148, CA-149, CA-150, CA-151, CA-152, CA-153, CA-154, CA-155, CA-156, CA-157, CA-158, CA-159, CA-160, CA-161, CA-162, CA-163, CA-200, CA-202
- **Hecho cuando:** pasan los tests de CA-145 a CA-163, CA-200 y CA-202, y los de las tareas anteriores y los sprints 1 y 2 siguen en verde.

### S3-T04 — Comprobar la jerarquía al arrancar

- **Qué:** no arrancar si el fichero de datos tiene un padre que no existe, un ciclo o más de 10 niveles, con los motivos de P-19 y en su orden (RN-13).
- **Ficheros:** `app/storage.py` (se modifica)
- **Criterios:** CA-135, CA-136, CA-137, CA-138, CA-139, CA-140, CA-141, CA-142, CA-143, CA-144, CA-201, CA-203, CA-204, CA-205
- **Hecho cuando:** pasan los tests de CA-135 a CA-144, CA-201 y CA-203 a CA-205, y los de las tareas anteriores y los sprints 1 y 2 siguen en verde.

### S3-T05 — Ver las subtareas y la ruta

- **Qué:** añadir `GET /tasks/{id}/subtasks` y `GET /tasks/{id}/ancestors` (secciones 5.7 y 5.8). Las subtareas y la ruta se calculan dentro del cerrojo o sobre una copia.
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-187, CA-188, CA-189, CA-190, CA-191, CA-192, CA-193, CA-194
- **Hecho cuando:** pasan los tests de CA-187 a CA-194, y los de las tareas anteriores y los sprints 1 y 2 siguen en verde.

### S3-T06 — Eliminar en cascada

- **Qué:** añadir `cascade` a `DELETE /tasks/{id}` y borrar la tarea y todas sus descendientes con un solo guardado, o ninguna si falla (RN-14, RN-11). La comprobación, el guardado y el cambio en memoria van dentro del cerrojo, y el listado nunca ve la cascada a medias.
- **Ficheros:** `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-169, CA-170, CA-171, CA-172, CA-173, CA-174, CA-175, CA-176, CA-177, CA-178, CA-179, CA-180, CA-181, CA-182, CA-183, CA-184, CA-185, CA-199
- **Hecho cuando:** pasan los tests de CA-169 a CA-185 y CA-199, y los de las tareas anteriores y los sprints 1 y 2 siguen en verde.

### S3-T07 — Completar la documentación de `/docs`

- **Qué:** documentar los códigos de respuesta de las siete operaciones y los textos de cada 409, según la sección 5.9. Va al final porque necesita todas las rutas.
- **Ficheros:** `app/routers/tareas.py` (se modifica)
- **Criterios:** CA-195, CA-197
- **Hecho cuando:** pasan los tests de CA-195 y CA-197, y la suite completa está en verde.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-01 | Modificado | HU-11-C2 (antes HU-01-C1) | S3-T01 |
| CA-02 | Modificado | HU-11-C2 (antes HU-01-C1) | S3-T01 |
| CA-03 | Modificado | HU-11-C2 (antes HU-01-C2) | S3-T01 |
| CA-04 | Modificado | HU-11-C2 (antes HU-01-C3) | S3-T01 |
| CA-07 | Modificado | HU-11-C2 (antes HU-01-C5) | S3-T01 |
| CA-09 | Modificado | HU-11-C2 (antes HU-02-C1) | S3-T01 |
| CA-10 | Modificado | HU-11-C2 (antes HU-02-C2) | S3-T01 |
| CA-15 | Modificado | HU-11-C2 (antes HU-01-C2) | S3-T01 |
| CA-48 | Modificado | HU-13-C2 (antes HU-05-C1) | S3-T01 |
| CA-50 | Modificado | HU-11-C2 (antes HU-06-C1) | S3-T01 |
| CA-51 | Modificado | HU-11-C2 (antes HU-06-C1) | S3-T01 |
| CA-52 | Modificado | HU-11-C2 (antes HU-06-C2) | S3-T01 |
| CA-53 | Modificado | HU-11-C2 (antes HU-06-C3) | S3-T01 |
| CA-58 | Modificado | HU-11-C2 (antes HU-06-C6) | S3-T01 |
| CA-59 | Modificado | HU-11-C2 (antes HU-06-C7) | S3-T01 |
| CA-60 | Modificado | HU-11-C2 (antes HU-06-C8) | S3-T01 |
| CA-96 | Modificado | HU-11-C2 (antes HU-04-C7) | S3-T01 |
| CA-112 | Modificado | HU-13-C2 (antes HU-05-C1) | S3-T01 |
| CA-114 | Modificado | HU-13-C2 (antes HU-05-C1) | S3-T01 |
| CA-115 | Modificado | HU-13-C2 (antes HU-05-C1) | S3-T01 |
| CA-121 | Nuevo | HU-11-C1 | S3-T01 |
| CA-122 | Nuevo | HU-11-C1 | S3-T01 |
| CA-123 | Nuevo | HU-11-C1 | S3-T01 |
| CA-124 | Nuevo | HU-11-C2 | S3-T01 |
| CA-125 | Nuevo | HU-11-C3 | S3-T01 |
| CA-126 | Nuevo | HU-11-C3 | S3-T01 |
| CA-127 | Nuevo | HU-11-C3 | S3-T01 |
| CA-128 | Nuevo | HU-11-C3 | S3-T01 |
| CA-129 | Nuevo | HU-11-C4 | S3-T01 |
| CA-130 | Nuevo | HU-11-C4 | S3-T01 |
| CA-131 | Nuevo | HU-11-C4 | S3-T01 |
| CA-132 | Nuevo | HU-11-C4 | S3-T01 |
| CA-133 | Nuevo | HU-11-C3 | S3-T01 |
| CA-134 | Nuevo | HU-11-C3 | S3-T01 |
| CA-135 | Nuevo | HU-13-C1 | S3-T04 |
| CA-136 | Nuevo | HU-13-C2 | S3-T04 |
| CA-137 | Nuevo | HU-13-C3, HU-13-C6 | S3-T04 |
| CA-138 | Nuevo | HU-13-C4, HU-13-C6 | S3-T04 |
| CA-139 | Nuevo | HU-13-C4, HU-13-C6 | S3-T04 |
| CA-140 | Nuevo | HU-13-C5, HU-13-C6 | S3-T04 |
| CA-141 | Nuevo | HU-13-C6 | S3-T04 |
| CA-142 | Nuevo | HU-13-C5 | S3-T04 |
| CA-143 | Nuevo | HU-13-C1 | S3-T04 |
| CA-144 | Nuevo | HU-13-C6, HU-05-C5 | S3-T04 |
| CA-145 | Nuevo | HU-12-C1 | S3-T03 |
| CA-146 | Nuevo | HU-12-C1, HU-12-C2 | S3-T03 |
| CA-147 | Nuevo | HU-12-C1, HU-13-C1 | S3-T03 |
| CA-148 | Nuevo | HU-12-C3 | S3-T03 |
| CA-149 | Nuevo | HU-12-C1 | S3-T03 |
| CA-150 | Nuevo | HU-12-C4 | S3-T03 |
| CA-151 | Nuevo | HU-12-C5 | S3-T03 |
| CA-152 | Nuevo | HU-12-C6 | S3-T03 |
| CA-153 | Nuevo | HU-12-C6 | S3-T03 |
| CA-154 | Nuevo | HU-12-C6 | S3-T03 |
| CA-155 | Nuevo | HU-12-C5 | S3-T03 |
| CA-156 | Nuevo | HU-12-C4, HU-12-C5, HU-12-C6 | S3-T03 |
| CA-157 | Nuevo | HU-12-C4, HU-12-C5, HU-12-C6 | S3-T03 |
| CA-158 | Nuevo | HU-12-C7 | S3-T03 |
| CA-159 | Nuevo | HU-12-C7 | S3-T03 |
| CA-160 | Nuevo | HU-12-C7, HU-06-C4 | S3-T03 |
| CA-161 | Nuevo | HU-12-C4, HU-06-C5 | S3-T03 |
| CA-162 | Nuevo | HU-12-C4 | S3-T03 |
| CA-163 | Nuevo | HU-12-C1, HU-06-C9 | S3-T03 |
| CA-164 | Nuevo | HU-11-C5, HU-15-C3 | S3-T02 |
| CA-165 | Nuevo | HU-11-C5, HU-15-C3 | S3-T02 |
| CA-166 | Nuevo | HU-11-C5, HU-15-C3 | S3-T02 |
| CA-167 | Nuevo | HU-11-C5 | S3-T02 |
| CA-168 | Nuevo | HU-11-C5 | S3-T02 |
| CA-169 | Nuevo | HU-15-C1 | S3-T06 |
| CA-170 | Nuevo | HU-15-C1, HU-15-C2 | S3-T06 |
| CA-171 | Nuevo | HU-15-C2 | S3-T06 |
| CA-172 | Nuevo | HU-15-C1 | S3-T06 |
| CA-173 | Nuevo | HU-15-C1 | S3-T06 |
| CA-174 | Nuevo | HU-15-C3, HU-15-C7 | S3-T06 |
| CA-175 | Nuevo | HU-15-C4 | S3-T06 |
| CA-176 | Nuevo | HU-15-C4 | S3-T06 |
| CA-177 | Nuevo | HU-15-C5 | S3-T06 |
| CA-178 | Nuevo | HU-15-C5 | S3-T06 |
| CA-179 | Nuevo | HU-15-C5 | S3-T06 |
| CA-180 | Nuevo | HU-15-C6 | S3-T06 |
| CA-181 | Nuevo | HU-15-C6 | S3-T06 |
| CA-182 | Nuevo | HU-15-C7 | S3-T06 |
| CA-183 | Nuevo | HU-15-C7 | S3-T06 |
| CA-184 | Nuevo | HU-15-C4, HU-15-C7 | S3-T06 |
| CA-185 | Nuevo | HU-15-C1, HU-15-C7 | S3-T06 |
| CA-186 | Nuevo | HU-11-C6 | S3-T01 |
| CA-187 | Nuevo | HU-14-C1 | S3-T05 |
| CA-188 | Nuevo | HU-14-C1 | S3-T05 |
| CA-189 | Nuevo | HU-14-C2 | S3-T05 |
| CA-190 | Nuevo | HU-14-C3 | S3-T05 |
| CA-191 | Nuevo | HU-14-C3 | S3-T05 |
| CA-192 | Nuevo | HU-14-C4 | S3-T05 |
| CA-193 | Nuevo | HU-14-C5 | S3-T05 |
| CA-194 | Nuevo | HU-14-C5, HU-04-C10 | S3-T05 |
| CA-195 | Nuevo | HU-11-C4, HU-11-C5, HU-12-C5, HU-14-C5 | S3-T07 |
| CA-196 | Nuevo | HU-11-C1 | S3-T01 |
| CA-197 | Nuevo | HU-11-C4, HU-11-C5, HU-12-C5, HU-12-C6 | S3-T07 |
| CA-198 | Nuevo | HU-11-C2 | S3-T01 |
| CA-199 | Nuevo | HU-15-C1 | S3-T06 |
| CA-200 | Nuevo | HU-12-C7 | S3-T03 |
| CA-201 | Nuevo | HU-13-C4, HU-13-C6 | S3-T04 |
| CA-202 | Nuevo | HU-12-C6 | S3-T03 |
| CA-203 | Nuevo | HU-13-C6 | S3-T04 |
| CA-204 | Nuevo | HU-13-C6 | S3-T04 |
| CA-205 | Nuevo | HU-13-C6 | S3-T04 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-11, HU-12, HU-13, HU-14 y HU-15.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - Tests y mypy: 295 pruebas en verde (170 de los sprints 1 y 2 y 125 nuevas) y `mypy app` sin errores, también con `--strict`.
  - `qa-tester`: OK con warnings. Los 105 CA del sprint (85 nuevos y 20 modificados) en OK, 0 KO y 2 WARNING, los dos en el `README.md` y ya corregidos. Sin fallos de estilo en `app/`.
  - `criticator` (`final`): APTO CON RIESGOS, sin BLOQUEANTE. Los 31 criterios de las cinco historias tienen CA, tarea y prueba.
    - R1, RIESGO RÚBRICA (criterio 3), aceptado por el humano el 2026-12-29: `DELETE` responde 409 si la tarea tiene subtareas y no se envía `cascade=true`. Sin subtareas sigue respondiendo 204.
    - I1, INCOHERENCIA, corregida en este cierre: HU-04-C4 no decía que la tarea padre también admite `null`. La spec, las pruebas y el código ya eran correctos.
    - S1, SUGERENCIA: ninguna prueba comprueba el uso simultáneo. Queda como deuda técnica; se puede valorar un CA en el sprint 5.
    - S2, SUGERENCIA, corregida en este cierre: la orden `awk` de `.claude/agents/criticator.md` y `.claude/agents/qa-tester.md` contaba bytes y marcaba como largas líneas válidas con acentos.
    - S3, SUGERENCIA, se deja así: en "Cobertura", a CA-09 le falta HU-01-C2 y a CA-114, HU-04-C7. No falta cobertura.
- **Deuda técnica:**
  - El límite de 10 niveles está en dos sitios: la constante `NIVEL_MAXIMO` y el texto del mensaje de P-15.
  - Varias consultas sueltas de `GET /tasks/{id}` durante una eliminación en cascada pueden ver unas tareas borradas y otras no.
  - `app/main.py` sustituye `app.openapi` para cumplir CA-198, con un `type: ignore`. Hay que revisarlo al actualizar FastAPI.
  - No hay pruebas de uso simultáneo (S1).
  - Sigue la deuda del cierre del sprint 02. El `criticator` deduce, sin haberlo probado, que dos puntos alcanzan a lo nuevo: W1 (un número de más de 4300 cifras da 400), a `parent_id`; y W2 (`/tasks/1.0` se trata como la tarea 1), a las rutas de subtareas y de ruta.
- **Qué ha funcionado:**
  - Lanzar al `desarrollador` con una sola tarea cada vez, con un commit por tarea y revisión antes de la siguiente.
  - La revisión del plan encontró dos BLOQUEANTE antes de programar, y no hubo que reabrir ninguna spec aprobada, al contrario que en el sprint 02. La segunda revisión se limitó a los cambios y fue rápida.
  - El `tester` comprobó con una implementación desechable que las pruebas se podían cumplir, y así detectó a tiempo el problema de CA-198.
- **Qué cambiar en el próximo sprint:**
  - Comprobar, antes de aprobar la spec, que FastAPI permite lo que pide cada CA sobre `/docs`. CA-198 se aprobó sin saber que FastAPI elimina los `null` de los ejemplos.
  - Abrir una sesión nueva después de cambiar `AGENTS.md`. Varios agentes avisaron por error de que faltaba la excepción de `DELETE`, probablemente porque recibían la copia cargada al abrir la sesión.
