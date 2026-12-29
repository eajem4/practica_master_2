# Sprint 02

**Estado:** Aprobado
**Inicio:** 2026-12-29
**Cierre:** —

## Objetivo

El usuario podrá gestionar sus tareas de principio a fin, con datos validados y que se conservan al reiniciar, y el proyecto quedará documentado y listo para entregar.

## Historias

En orden de trabajo, según sus dependencias:

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-04 | Rechazar datos no válidos al crear | M | — |
| HU-05 | Conservar las tareas al reiniciar | M | — |
| HU-06 | Modificar una tarea | M | — |
| HU-07 | Eliminar una tarea | M | — |
| HU-08 | Instalar y arrancar siguiendo el README | S | — |
| HU-09 | Documentar el uso de asistentes de IA | S | — |
| HU-10 | Preparar la entrega del proyecto | S | — |

El detalle y los criterios están en `docs/backlog.md`.

**Alcance decidido por el humano (2026-12-29):** incluir todas las historias que quedaban, aunque la propuesta habitual es de 1 a 3 por sprint.

## Decisiones del humano para este sprint

Aprobadas expresamente el 2026-12-29. Valen solo para este sprint y el humano ha decidido no llevarlas a `AGENTS.md`. Todos los agentes deben tenerlas en cuenta:

1. **Este es el `último sprint`.** Se exige la rúbrica completa.
2. **Los CA de HU-08, HU-09 y HU-10 no llevan prueba de pytest.** El `qa-tester` los comprueba a mano y deja la evidencia en su informe. Es una excepción a la definición de terminado de `AGENTS.md`, que pide un test por CA; para las demás historias no cambia nada.
3. **El humano prepara el .zip antes del paso 7**, con el `README.md` ya actualizado, para que se pueda auditar. El definitivo se regenera tras el cierre, sin `.venv` ni `.git` y con `db/tareas.json` sin tareas.

## Fuera del sprint

- Conservar los permisos puestos a mano en `db/tareas.json`: es deuda técnica del sprint 01.
- Modificar solo algunos datos de una tarea: al modificar se sustituye la tarea entera y los datos opcionales que no se envían vuelven a su valor por defecto (HU-06-C7).
- Recuperar tareas eliminadas: la eliminación es definitiva.
- Buscar o filtrar tareas y gestionar usuarios o permisos: el enunciado no lo pide.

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
