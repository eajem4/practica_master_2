# Sprint 04

**Estado:** Aprobado (2026-12-30)
**Inicio:** 2026-12-30
**Cierre:** —

## Objetivo

El usuario podrá filtrar el listado, ver el progreso y el árbol de una tarea, y consultar cómo están repartidas las tareas y las horas por estado y por persona.

## Historias

En orden de trabajo, el de `docs/propuesta-subtareas.md` (bloque 4):

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-16 | Filtrar el listado | M | — |
| HU-17 | Ver el progreso | M | — |
| HU-18 | Ver el árbol | M | — |
| HU-19 | Ver el resumen de carga de trabajo | S | — |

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

<!-- La rellena el arquitecto -->

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
