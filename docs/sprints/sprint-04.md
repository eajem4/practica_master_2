# Sprint 04

**Estado:** Cerrado
**Inicio:** 2026-12-30
**Cierre:** 2026-12-30

## Objetivo

El usuario podrá filtrar el listado, ver el progreso y el árbol de una tarea, y consultar cómo están repartidas las tareas y las horas por estado y por persona.

## Historias

En orden de trabajo, el de `docs/propuesta-subtareas.md` (bloque 4):

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-16 | Filtrar el listado | M | Terminada |
| HU-17 | Ver el progreso | M | Terminada |
| HU-18 | Ver el árbol | M | Terminada |
| HU-19 | Ver el resumen de carga de trabajo | S | Terminada |

El detalle y los criterios están en `docs/backlog.md`, junto con las reglas comunes de la ampliación ("Ampliación de subtareas: común a HU-11 a HU-23").

HU-16, HU-17 y HU-18 dependen de HU-11, terminada en el sprint 03. Las consultas de las cuatro historias solo leen datos, y el formato del fichero no cambia. La excepción es el nombre de la persona: cambia cómo se guarda al crear y al modificar (HU-16-C11) y se corrige al cargar el fichero (HU-16-C12).

## Decisiones del humano para este sprint

Tomadas el 2026-12-29:

1. **El bloque 4 entero va en este sprint**, aunque lo habitual es de 1 a 3 historias. No es el `último sprint`.
2. **Cambio aprobado en la spec:** "Buscar o filtrar tareas" sale de "Fuera de alcance" (HU-16). Gestionar usuarios o permisos sigue fuera.
3. **Detalles de HU-16, HU-17 y HU-19:** ya están en sus criterios, en el backlog.

Tomadas el 2026-12-30, al aprobar el sprint:

4. **Comparar personas:** no se distinguen mayúsculas, acentos ni diéresis; la ñ sí se distingue de la n. Tampoco cuentan los espacios del principio y del final. Vale para el filtro (HU-16-C8) y para el resumen (HU-19-C4). Comparar no cambia las tareas guardadas.
5. **Demás detalles de HU-16 a HU-19:** están en sus criterios, en el backlog.

Tomadas el 2026-12-30, después de aprobar el sprint. No añaden historias, precisan HU-16 y HU-19:

6. **Guardar personas (HU-16-C11):** al crear y al modificar, el nombre se guarda sin espacios al principio ni al final, y uno vacío o formado solo por espacios queda sin asignar (`null`). El título y la descripción no cambian.
7. **Cambio aprobado en la spec:** la persona asignada es una excepción a "los textos se guardan como se envían" (sección 4). CA-97 pasa a `Modificado`.
8. **Filtrar las tareas sin asignar entra en el sprint:** con `assigned_to` vacío o de solo espacios (HU-16-C9). Al aprobar el sprint se había dejado fuera.
9. **Tareas ya guardadas (HU-16-C12):** la regla de los nombres también se aplica al cargar el fichero.
10. **Otros detalles:** en un filtro repetido cuenta solo el último (HU-16-C13); las marcas como la de la ç se tratan como un acento, salvo la ñ (HU-16-C3 y C8); y en el resumen la ñ va entre la n y la o (HU-19-C5).

**Medidas para compensar el tamaño**, de `docs/propuesta-subtareas.md`:

- Antes de aprobar la spec, comprobar que cada regla y cada error tienen un CA.
- Incluir en la spec qué debe mostrar `/docs`.
- Llevar al backlog cada comportamiento visible en cuanto se decida.
- Hacer un commit por tarea al programar, con la suite en verde para las tareas ya hechas. Los commits los hace el humano.

**Lección del sprint 03:** antes de aprobar la spec, comprobar que FastAPI permite lo que pide cada CA sobre `/docs`.

## Fuera del sprint

- Controlar el estado completado, completar todo de una vez, crear varias subtareas a la vez y duplicar una tarea (HU-20 a HU-23): sprint 5. Mientras tanto, se puede completar una tarea que tiene subtareas sin completar.
- Lo que la propuesta descarta: completar el padre automáticamente, sumar horas dentro de `effort_hours`, dependencias entre tareas, usuarios con contraseña, base de datos y Docker.
- La deuda técnica anotada en los cierres de los sprints 02 y 03.

## Tareas

Cada tarea se puede guardar en un commit propio: al terminarla, están en verde sus CA, los de las tareas anteriores y los de los sprints 1 a 3 que este sprint no modifica. Los CA de las tareas siguientes pueden seguir en rojo. CA-97 está en rojo hasta S4-T01, y CA-195, hasta S4-T06.

### S4-T01 — Guardar los nombres de persona sin espacios alrededor

- **Qué:** quitar los espacios en blanco del principio y del final de `assigned_to`, y dejarlo en `null` si queda vacío, al crear, al modificar y al cargar el fichero de datos, sin escribir en él al cargar (RN-18). El título y la descripción no cambian.
- **Ficheros:** `app/models.py` (se modifica); `app/storage.py`, si hace falta para la carga
- **Criterios:** CA-97, CA-206, CA-207, CA-208, CA-209, CA-210, CA-211, CA-212, CA-213
- **Hecho cuando:** pasan los tests de CA-97 y CA-206 a CA-213, y los de los sprints 1 a 3 siguen en verde, salvo CA-195.

### S4-T02 — Filtrar por estado, prioridad y tareas principales

- **Qué:** añadir los filtros `status`, `priority` y `root` a `GET /tasks`, combinables, con 422 si no son válidos (RN-20). El listado se lee dentro del cerrojo o sobre una copia. El parámetro `status` no debe tapar el `status` de FastAPI que ya usa ese fichero.
- **Ficheros:** `app/routers/tareas.py`, `app/storage.py` (se modifican)
- **Criterios:** CA-214, CA-215, CA-216, CA-217, CA-218, CA-219, CA-220, CA-221, CA-222, CA-223, CA-224, CA-225, CA-226, CA-227
- **Hecho cuando:** pasan los tests de CA-214 a CA-227, y los de S4-T01 y los sprints 1 a 3 siguen en verde, salvo CA-195.

### S4-T03 — Filtrar por persona y por texto del título

- **Qué:** escribir en un solo sitio la regla para comparar textos (RN-19), que también usará el resumen, y añadir con ella los filtros `assigned_to` y `q` (RN-20). La ñ se trata como una sola letra en sus dos formas: con `q=an` no aparece "año".
- **Ficheros:** `app/textos.py` (se crea); `app/routers/tareas.py`, `app/storage.py` (se modifican)
- **Criterios:** CA-228, CA-229, CA-230, CA-231, CA-232, CA-233, CA-234, CA-235, CA-236, CA-237, CA-238, CA-239, CA-240, CA-241, CA-242, CA-243, CA-244
- **Hecho cuando:** pasan los tests de CA-228 a CA-244, y los de las tareas anteriores y los sprints 1 a 3 siguen en verde, salvo CA-195.

### S4-T04 — Ver el progreso

- **Qué:** añadir `GET /tasks/{id}/progress` (sección 5.10), con sumas de horas exactas en decimal y el redondeo de RN-21. Las tareas se leen dentro del cerrojo o sobre una copia.
- **Ficheros:** `app/models.py`, `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-245, CA-246, CA-247, CA-248, CA-249, CA-250, CA-251, CA-252, CA-253, CA-254, CA-255, CA-256
- **Hecho cuando:** pasan los tests de CA-245 a CA-256, y los de las tareas anteriores y los sprints 1 a 3 siguen en verde, salvo CA-195.

### S4-T05 — Ver el árbol

- **Qué:** añadir `GET /tasks/{id}/tree` (sección 5.11), con las tareas leídas dentro del cerrojo o sobre una copia. Si el modelo del árbol hereda de `Task`, no debe heredar su ejemplo, que no tiene `subtasks`; si lleva uno propio, con `subtasks` y sin valores `null`, porque FastAPI los elimina.
- **Ficheros:** `app/models.py`, `app/storage.py`, `app/routers/tareas.py` (se modifican)
- **Criterios:** CA-257, CA-258, CA-259, CA-260, CA-261, CA-262, CA-263, CA-264, CA-265
- **Hecho cuando:** pasan los tests de CA-257 a CA-265, y los de las tareas anteriores y los sprints 1 a 3 siguen en verde, salvo CA-195.

### S4-T06 — Ver el resumen de carga de trabajo

- **Qué:** añadir `GET /tasks/summary` (sección 5.12), registrada antes que `/tasks/{id}` para que no responda 422. Usa la regla de comparación de S4-T03 y las sumas exactas de S4-T04, y lee las tareas dentro del cerrojo o sobre una copia. Es la última ruta, así que completa los códigos de `/docs`.
- **Ficheros:** `app/models.py`, `app/storage.py`, `app/routers/tareas.py` (se modifican); `app/textos.py`, si hace falta para el orden alfabético
- **Criterios:** CA-195, CA-266, CA-267, CA-268, CA-269, CA-270, CA-271, CA-272, CA-273, CA-274, CA-275, CA-276, CA-277, CA-278
- **Hecho cuando:** pasan los tests de CA-195 y CA-266 a CA-278, y la suite completa está en verde.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-97 | Modificado | HU-16-C11 (antes HU-01-C2) | S4-T01 |
| CA-195 | Modificado | HU-16-C7, HU-17-C5, HU-18-C5, HU-19-C1 (antes HU-11-C4, HU-11-C5, HU-12-C5, HU-14-C5) | S4-T06 |
| CA-206 | Nuevo | HU-16-C11 | S4-T01 |
| CA-207 | Nuevo | HU-16-C11 | S4-T01 |
| CA-208 | Nuevo | HU-16-C11 | S4-T01 |
| CA-209 | Nuevo | HU-16-C11 | S4-T01 |
| CA-210 | Nuevo | HU-16-C11 | S4-T01 |
| CA-211 | Nuevo | HU-16-C12 | S4-T01 |
| CA-212 | Nuevo | HU-16-C12 | S4-T01 |
| CA-213 | Nuevo | HU-16-C12 | S4-T01 |
| CA-214 | Nuevo | HU-16-C1, HU-16-C5 | S4-T02 |
| CA-215 | Nuevo | HU-16-C1, HU-16-C5 | S4-T02 |
| CA-216 | Nuevo | HU-16-C2 | S4-T02 |
| CA-217 | Nuevo | HU-16-C2 | S4-T02 |
| CA-218 | Nuevo | HU-16-C4 | S4-T02 |
| CA-219 | Nuevo | HU-16-C5 | S4-T02 |
| CA-220 | Nuevo | HU-16-C7 | S4-T02 |
| CA-221 | Nuevo | HU-16-C7 | S4-T02 |
| CA-222 | Nuevo | HU-16-C10 | S4-T02 |
| CA-223 | Nuevo | HU-16-C13 | S4-T02 |
| CA-224 | Nuevo | HU-16-C13 | S4-T02 |
| CA-225 | Nuevo | HU-16-C7, HU-16-C13 | S4-T02 |
| CA-226 | Nuevo | HU-16-C6 | S4-T02 |
| CA-227 | Nuevo | HU-16-C1 | S4-T02 |
| CA-228 | Nuevo | HU-16-C1 | S4-T03 |
| CA-229 | Nuevo | HU-16-C8 | S4-T03 |
| CA-230 | Nuevo | HU-16-C8 | S4-T03 |
| CA-231 | Nuevo | HU-16-C8 | S4-T03 |
| CA-232 | Nuevo | HU-16-C8, HU-16-C11 | S4-T03 |
| CA-233 | Nuevo | HU-16-C8 | S4-T03 |
| CA-234 | Nuevo | HU-16-C9, HU-16-C11 | S4-T03 |
| CA-235 | Nuevo | HU-16-C3 | S4-T03 |
| CA-236 | Nuevo | HU-16-C3 | S4-T03 |
| CA-237 | Nuevo | HU-16-C3 | S4-T03 |
| CA-238 | Nuevo | HU-16-C3 | S4-T03 |
| CA-239 | Nuevo | HU-16-C3 | S4-T03 |
| CA-240 | Nuevo | HU-16-C3 | S4-T03 |
| CA-241 | Nuevo | HU-16-C4 | S4-T03 |
| CA-242 | Nuevo | HU-16-C13 | S4-T03 |
| CA-243 | Nuevo | HU-16-C1, HU-16-C2, HU-16-C3 | S4-T03 |
| CA-244 | Nuevo | HU-16-C1, HU-16-C2 | S4-T03 |
| CA-245 | Nuevo | HU-17-C1, HU-17-C2, HU-17-C3 | S4-T04 |
| CA-246 | Nuevo | HU-17-C1, HU-17-C2, HU-17-C3 | S4-T04 |
| CA-247 | Nuevo | HU-17-C2 | S4-T04 |
| CA-248 | Nuevo | HU-17-C2 | S4-T04 |
| CA-249 | Nuevo | HU-17-C3 | S4-T04 |
| CA-250 | Nuevo | HU-17-C1, HU-17-C3 | S4-T04 |
| CA-251 | Nuevo | HU-17-C2 | S4-T04 |
| CA-252 | Nuevo | HU-17-C2, HU-17-C3 | S4-T04 |
| CA-253 | Nuevo | HU-17-C4 | S4-T04 |
| CA-254 | Nuevo | HU-17-C5 | S4-T04 |
| CA-255 | Nuevo | HU-17-C5, HU-04-C10 | S4-T04 |
| CA-256 | Nuevo | HU-17-C1 | S4-T04 |
| CA-257 | Nuevo | HU-18-C1, HU-18-C2, HU-18-C3 | S4-T05 |
| CA-258 | Nuevo | HU-18-C2 | S4-T05 |
| CA-259 | Nuevo | HU-18-C3 | S4-T05 |
| CA-260 | Nuevo | HU-18-C4 | S4-T05 |
| CA-261 | Nuevo | HU-18-C1 | S4-T05 |
| CA-262 | Nuevo | HU-18-C1 | S4-T05 |
| CA-263 | Nuevo | HU-18-C5 | S4-T05 |
| CA-264 | Nuevo | HU-18-C5, HU-04-C10 | S4-T05 |
| CA-265 | Nuevo | HU-18-C1 | S4-T05 |
| CA-266 | Nuevo | HU-19-C2, HU-19-C3 | S4-T06 |
| CA-267 | Nuevo | HU-19-C1 | S4-T06 |
| CA-268 | Nuevo | HU-19-C2, HU-19-C4 | S4-T06 |
| CA-269 | Nuevo | HU-19-C1, HU-19-C2 | S4-T06 |
| CA-270 | Nuevo | HU-19-C1 | S4-T06 |
| CA-271 | Nuevo | HU-19-C4 | S4-T06 |
| CA-272 | Nuevo | HU-19-C4 | S4-T06 |
| CA-273 | Nuevo | HU-19-C4 | S4-T06 |
| CA-274 | Nuevo | HU-19-C5 | S4-T06 |
| CA-275 | Nuevo | HU-19-C5 | S4-T06 |
| CA-276 | Nuevo | HU-19-C5 | S4-T06 |
| CA-277 | Nuevo | HU-19-C5 | S4-T06 |
| CA-278 | Nuevo | HU-19-C1 | S4-T06 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-16, HU-17, HU-18 y HU-19.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - Tests y mypy: 455 pruebas en verde y `mypy app` sin errores. De las pruebas anteriores solo cambiaron las de CA-97 y CA-195, los dos CA modificados.
  - `qa-tester`: OK con warnings, en dos pasadas. Los 75 CA del sprint (73 nuevos y 2 modificados) en OK, 0 KO y 3 WARNING, ya corregidos:
    - W-01: en `listar_tareas`, el parámetro `status` tapaba el `status` de FastAPI, algo que S4-T02 pedía evitar. Corregido en `51709a6`, sin cambiar la API.
    - W-02: el `README.md` no decía que `root=false` y `q` vacío no filtran, ni que de un parámetro repetido cuenta el último.
    - En la segunda pasada: la sección "Metodología" del `README.md` decía que todos los criterios tienen prueba, pero CA-77 a CA-84 se comprueban a mano.
    - No comprobado: Python 3.13, Windows, `/docs` en el navegador y el uso simultáneo de forma exhaustiva.
  - `criticator` (`final`): APTO CON RIESGOS, sin BLOQUEANTE. Los 28 criterios de las cuatro historias tienen CA, tarea, prueba y código, y se cumple la definición de terminado.
    - R1, RIESGO RÚBRICA, aceptado por el humano el 2026-12-30: `DELETE` de una tarea con subtareas responde 409 si no se envía `cascade=true` (viene del sprint 03, ya aceptado), y `assigned_to` se devuelve sin espacios alrededor, o `null` si llega vacío (RN-18). El `README.md` explica los dos.
    - I1, INCOHERENCIA, corregida: `docs/propuesta-subtareas.md` decía que no había nada programado.
    - S1 y S2, SUGERENCIA, para el sprint 5: el "Trabajo de ejemplo" no cumplirá HU-20, y hay detalles visibles sin decidir en HU-20 a HU-23. Están en `docs/backlog.md`.
    - S3, SUGERENCIA: queda como deuda técnica.
    - S4, SUGERENCIA, rechazada por el humano: no se cambia `AGENTS.md`.
- **Deuda técnica:**
  - Sigue sin haber pruebas de uso simultáneo (S3), y el sprint 5 añade operaciones que cambian varias tareas a la vez.
  - Límites aceptados: no se trata una suma de horas que no sea un número finito; al comparar textos, "ø" y "ł" no equivalen a "o" y "l"; y un `q` formado solo por marcas no filtra.
  - De la deuda de los cierres de los sprints 02 y 03, los informes no indican que se haya resuelto nada.
- **Qué ha funcionado:**
  - Repetir la auditoría después de corregir: la segunda pasada del `qa-tester` confirmó W-01 y W-02 y encontró un error en el `README.md` recién ampliado.
- **Qué cambiar en el próximo sprint:**
  - Resolver con el humano los detalles visibles de las historias antes de aprobar el sprint (S2).
  - Comprobar qué datos de ejemplo de la spec y de las pruebas dejan de ser válidos con las reglas nuevas, y declarar sus CA como `Modificado` (S1).
  - Repasar las advertencias de cada tarea antes de darla por hecha: S4-T02 avisaba de lo que después fue W-01, y las pruebas no lo detectan.
