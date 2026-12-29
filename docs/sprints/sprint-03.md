# Sprint 03

**Estado:** Aprobado (2026-12-29)
**Inicio:** 2026-12-29
**Cierre:** —

## Objetivo

El usuario podrá dividir una tarea en subtareas, reorganizarlas, ver de qué tareas cuelgan y eliminarlas en conjunto, y la jerarquía se conservará al reiniciar.

## Historias

En orden de trabajo, el de `docs/propuesta-subtareas.md` (bloque 3):

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-11 | Crear una subtarea | M | — |
| HU-12 | Mover una tarea | M | — |
| HU-13 | Conservar la jerarquía al reiniciar | M | — |
| HU-14 | Ver las subtareas y la ruta | S | — |
| HU-15 | Eliminar en cascada | M | — |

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

<!-- La rellena el arquitecto -->

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:**
- **Vuelven al backlog, y por qué:**
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
- **Deuda técnica:**
- **Qué ha funcionado:**
- **Qué cambiar en el próximo sprint:**
