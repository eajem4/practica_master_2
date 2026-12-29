# Sprint 02

**Estado:** Cerrado
**Inicio:** 2026-12-29
**Cierre:** 2026-12-29

## Objetivo

El usuario podrá gestionar sus tareas de principio a fin, con datos validados y que se conservan al reiniciar, y el proyecto quedará documentado y listo para entregar.

## Historias

En orden de trabajo, según sus dependencias:

| ID | Historia | Tamaño | Resultado |
|----|----------|--------|-----------|
| HU-04 | Rechazar datos no válidos al crear | M | Terminada |
| HU-05 | Conservar las tareas al reiniciar | M | Terminada |
| HU-06 | Modificar una tarea | M | Terminada |
| HU-07 | Eliminar una tarea | M | Terminada |
| HU-08 | Instalar y arrancar siguiendo el README | S | Terminada |
| HU-09 | Documentar el uso de asistentes de IA | S | Terminada |
| HU-10 | Preparar la entrega del proyecto | S | Terminada |

El detalle y los criterios están en `docs/backlog.md`.

**Alcance decidido por el humano (2026-12-29):** incluir todas las historias que quedaban, aunque la propuesta habitual es de 1 a 3 por sprint.

## Decisiones del humano para este sprint

Aprobadas expresamente el 2026-12-29. Valen solo para este sprint y el humano ha decidido no llevarlas a `AGENTS.md`. Todos los agentes deben tenerlas en cuenta:

1. **Este es el `último sprint`.** Se exige la rúbrica completa.
2. **Los CA de HU-08, HU-09 y HU-10 no llevan prueba de pytest: se comprueban a mano.** Es una excepción a la definición de terminado de `AGENTS.md`, que pide un test por CA; para las demás historias no cambia nada. Reparto, precisado al aprobar la spec 2.2:
   - CA-78, CA-79 y CA-84 (instalar, arrancar y probar el .zip) los ejecuta la sesión principal, por encargo del humano, en una carpeta temporal. Pasa la evidencia al `qa-tester`, que la contrasta y la recoge en su informe.
   - CA-77 y CA-80 a CA-83 los revisa el `qa-tester`.
3. **El humano prepara el .zip antes del paso 7**, con `git archive` y el `README.md` ya actualizado, para que se pueda auditar. El definitivo se regenera tras el cierre, sin `.venv` ni `.git` y con `db/tareas.json` sin tareas, y con él se repiten CA-82 y CA-84.

## Fuera del sprint

- Conservar los permisos puestos a mano en `db/tareas.json`: es deuda técnica del sprint 01.
- Modificar solo algunos datos de una tarea: al modificar se sustituye la tarea entera y los datos opcionales que no se envían vuelven a su valor por defecto (HU-06-C7).
- Recuperar tareas eliminadas: la eliminación es definitiva.
- Buscar o filtrar tareas y gestionar usuarios o permisos: el enunciado no lo pide.

## Ajustes

### Ajuste (2026-12-29) — Documentar las respuestas de error en `/docs`

- **Estado:** hecho y revisado por el `qa-tester`, sin hallazgos nuevos (commit `b823fc0`).
- **Qué:** `/docs` (esquema OpenAPI) muestra las respuestas de error 400, 404 y 500 que cada ruta ya daba, según las secciones 5.1 a 5.5 de `docs/spec.md`. Antes solo mostraba la respuesta correcta y el 422.
- **Por qué:** lo observó el `qa-tester`. La rúbrica puntúa los códigos HTTP (criterio 3), y quien evaluase desde `/docs` no veía el 404.
- **Límites:** no alteró el comportamiento: mismas rutas, campos, códigos y mensajes. Sin CA ni pruebas nuevas.
- **Quién:** lo hizo el `desarrollador` y lo revisó el `qa-tester`.

## Tareas

### S2-T01 — Validar los datos de una tarea

- **Qué:** rechazar los datos que no cumplen la sección 4 de la spec (RN-07) y responder a todos los errores 422 con el formato de la sección 5.6, sin repetir el dato recibido.
- **Ficheros:** `app/models.py`, `app/main.py` (se modifican)
- **Criterios:** CA-21, CA-22, CA-23, CA-24, CA-25, CA-26, CA-27, CA-28, CA-29, CA-30, CA-31, CA-32, CA-33, CA-34, CA-35, CA-36, CA-85, CA-86, CA-90, CA-94, CA-95, CA-96, CA-97, CA-98, CA-99, CA-100, CA-101, CA-102, CA-103
- **Hecho cuando:** pasan los tests de CA-21 a CA-36, CA-85, CA-86, CA-90 y de CA-94 a CA-103, y los de CA-06 y CA-12 siguen en verde.

### S2-T02 — Guardar el último identificador

- **Qué:** añadir `ultimo_id` al fichero de datos, con el formato de RN-06.
- **Ficheros:** `app/storage.py` (se modifica)
- **Criterios:** CA-02, CA-07, CA-15, CA-104
- **Hecho cuando:** pasan los tests de CA-02, CA-07, CA-15 y CA-104, y los de CA-16 a CA-20 siguen en verde.

### S2-T03 — Cargar las tareas al arrancar

- **Qué:** dar contenido a `storage.cargar()` según RN-08 y llamarla al arrancar la aplicación, no al importarla.
- **Ficheros:** `app/storage.py`, `app/main.py` (se modifican)
- **Criterios:** CA-37, CA-38, CA-39, CA-40, CA-41, CA-42, CA-43, CA-44, CA-45, CA-46, CA-47, CA-48, CA-49, CA-88, CA-89, CA-105, CA-106, CA-107, CA-108, CA-109, CA-110, CA-111, CA-112, CA-113, CA-114, CA-115, CA-116
- **Hecho cuando:** pasan los tests de CA-37 a CA-49, CA-88, CA-89 y de CA-105 a CA-116.

### S2-T04 — Modificar una tarea

- **Qué:** añadir `PUT /tasks/{id}`, que sustituye todos los datos salvo el `id` (RN-09) y no cambia nada si falla el guardado (RN-11). La comprobación de que la tarea existe, el guardado y el cambio en memoria van dentro del mismo cerrojo.
- **Ficheros:** `app/routers/tareas.py`, `app/storage.py` (se modifican)
- **Criterios:** CA-50, CA-51, CA-52, CA-53, CA-54, CA-55, CA-56, CA-57, CA-58, CA-59, CA-60, CA-61, CA-62, CA-63, CA-87, CA-91, CA-92, CA-117, CA-118, CA-119
- **Hecho cuando:** pasan los tests de CA-50 a CA-63, CA-87, CA-91, CA-92 y de CA-117 a CA-119.

### S2-T05 — Eliminar una tarea

- **Qué:** añadir `DELETE /tasks/{id}`, sin reutilizar nunca el `id` (RN-10) y sin cambiar nada si falla el guardado (RN-11). La comprobación de que la tarea existe, el guardado y el cambio en memoria van dentro del mismo cerrojo.
- **Ficheros:** `app/routers/tareas.py`, `app/storage.py` (se modifican)
- **Criterios:** CA-64, CA-65, CA-66, CA-67, CA-68, CA-69, CA-70, CA-71, CA-72, CA-73, CA-74, CA-75, CA-76, CA-93, CA-120
- **Hecho cuando:** pasan los tests de CA-64 a CA-76, CA-93 y CA-120, y la suite completa está en verde.

### S2-T06 — Documentación y entrega (la hace el humano)

- **Qué:** actualizar el `README.md` con el comportamiento nuevo y preparar el .zip antes del paso 7. No es una tarea del `desarrollador`, y sus CA no llevan prueba de pytest. CA-78, CA-79 y CA-84 los ejecuta la sesión principal, por encargo del humano, en una carpeta temporal, y pasa la evidencia al `qa-tester`, que la contrasta. CA-77 y CA-80 a CA-83 los revisa el `qa-tester`, al que también se le pasa el listado del .zip.
- **Ficheros:** ninguno en `app/`; `README.md` y el .zip, que son del humano
- **Criterios:** CA-77, CA-78, CA-79, CA-80, CA-81, CA-82, CA-83, CA-84
- **Hecho cuando:** el informe del `qa-tester` incluye la evidencia de CA-77 a CA-84, sin ningún KO.

### Cobertura

| CA | Cambio | Historia | Tarea |
|----|--------|----------|-------|
| CA-02 | Modificado | HU-07-C5 (antes HU-01-C1) | S2-T02 |
| CA-07 | Modificado | HU-07-C5 (antes HU-01-C5) | S2-T02 |
| CA-15 | Modificado | HU-07-C5 (antes HU-01-C2) | S2-T02 |
| CA-21 | Nuevo | HU-04-C1 | S2-T01 |
| CA-22 | Nuevo | HU-04-C1, HU-04-C5 | S2-T01 |
| CA-23 | Nuevo | HU-04-C2 | S2-T01 |
| CA-24 | Nuevo | HU-04-C2, HU-04-C5 | S2-T01 |
| CA-25 | Nuevo | HU-04-C3 | S2-T01 |
| CA-26 | Nuevo | HU-04-C3, HU-04-C5 | S2-T01 |
| CA-27 | Nuevo | HU-04-C4, HU-04-C5 | S2-T01 |
| CA-28 | Nuevo | HU-04-C4 | S2-T01 |
| CA-29 | Nuevo | HU-04-C5 | S2-T01 |
| CA-30 | Nuevo | HU-04-C6 | S2-T01 |
| CA-31 | Nuevo | HU-04-C7 | S2-T01 |
| CA-32 | Nuevo | HU-04-C8 | S2-T01 |
| CA-33 | Nuevo | HU-04-C9 | S2-T01 |
| CA-34 | Nuevo | HU-04-C10 | S2-T01 |
| CA-35 | Nuevo | HU-04-C10 | S2-T01 |
| CA-36 | Nuevo | HU-04-C10 | S2-T01 |
| CA-37 | Nuevo | HU-05-C1 | S2-T03 |
| CA-38 | Nuevo | HU-05-C2 | S2-T03 |
| CA-39 | Nuevo | HU-05-C3 | S2-T03 |
| CA-40 | Nuevo | HU-05-C3 | S2-T03 |
| CA-41 | Nuevo | HU-05-C4 | S2-T03 |
| CA-42 | Nuevo | HU-05-C4 | S2-T03 |
| CA-43 | Nuevo | HU-05-C4 | S2-T03 |
| CA-44 | Nuevo | HU-05-C5 | S2-T03 |
| CA-45 | Nuevo | HU-05-C5 | S2-T03 |
| CA-46 | Nuevo | HU-05-C5 | S2-T03 |
| CA-47 | Nuevo | HU-05-C4 | S2-T03 |
| CA-48 | Nuevo | HU-05-C1 | S2-T03 |
| CA-49 | Nuevo | HU-07-C5 | S2-T03 |
| CA-50 | Nuevo | HU-06-C1 | S2-T04 |
| CA-51 | Nuevo | HU-06-C1 | S2-T04 |
| CA-52 | Nuevo | HU-06-C2 | S2-T04 |
| CA-53 | Nuevo | HU-06-C3 | S2-T04 |
| CA-54 | Nuevo | HU-06-C4 | S2-T04 |
| CA-55 | Nuevo | HU-06-C4 | S2-T04 |
| CA-56 | Nuevo | HU-06-C5 | S2-T04 |
| CA-57 | Nuevo | HU-06-C5 | S2-T04 |
| CA-58 | Nuevo | HU-06-C6 | S2-T04 |
| CA-59 | Nuevo | HU-06-C7 | S2-T04 |
| CA-60 | Nuevo | HU-06-C8 | S2-T04 |
| CA-61 | Nuevo | HU-06-C9 | S2-T04 |
| CA-62 | Nuevo | HU-06-C9 | S2-T04 |
| CA-63 | Nuevo | HU-06-C9 | S2-T04 |
| CA-64 | Nuevo | HU-07-C1 | S2-T05 |
| CA-65 | Nuevo | HU-07-C1 | S2-T05 |
| CA-66 | Nuevo | HU-07-C1 | S2-T05 |
| CA-67 | Nuevo | HU-07-C2 | S2-T05 |
| CA-68 | Nuevo | HU-07-C3 | S2-T05 |
| CA-69 | Nuevo | HU-07-C3 | S2-T05 |
| CA-70 | Nuevo | HU-07-C4 | S2-T05 |
| CA-71 | Nuevo | HU-07-C5 | S2-T05 |
| CA-72 | Nuevo | HU-07-C5 | S2-T05 |
| CA-73 | Nuevo | HU-07-C6 | S2-T05 |
| CA-74 | Nuevo | HU-07-C6 | S2-T05 |
| CA-75 | Nuevo | HU-07-C6 | S2-T05 |
| CA-76 | Nuevo | HU-07-C6 | S2-T05 |
| CA-77 | Nuevo | HU-08-C1 | S2-T06 (manual) |
| CA-78 | Nuevo | HU-08-C2 | S2-T06 (manual) |
| CA-79 | Nuevo | HU-08-C3 | S2-T06 (manual) |
| CA-80 | Nuevo | HU-09-C1 | S2-T06 (manual) |
| CA-81 | Nuevo | HU-09-C2 | S2-T06 (manual) |
| CA-82 | Nuevo | HU-10-C1 | S2-T06 (manual) |
| CA-83 | Nuevo | HU-10-C2 | S2-T06 (manual) |
| CA-84 | Nuevo | HU-10-C3 | S2-T06 (manual) |
| CA-85 | Nuevo | HU-04-C11 | S2-T01 |
| CA-86 | Nuevo | HU-04-C11 | S2-T01 |
| CA-87 | Nuevo | HU-06-C5, HU-04-C11 | S2-T04 |
| CA-88 | Nuevo | HU-05-C1, HU-04-C11 | S2-T03 |
| CA-89 | Nuevo | HU-07-C5 | S2-T03 |
| CA-90 | Nuevo | HU-04-C10 | S2-T01 |
| CA-91 | Nuevo | HU-02-C4 (aplicado a HU-06) | S2-T04 |
| CA-92 | Nuevo | HU-06-C5 | S2-T04 |
| CA-93 | Nuevo | HU-02-C4 (aplicado a HU-07) | S2-T05 |
| CA-94 | Nuevo | HU-04-C10 | S2-T01 |
| CA-95 | Nuevo | HU-04-C10 | S2-T01 |
| CA-96 | Nuevo | HU-04-C7 | S2-T01 |
| CA-97 | Nuevo | HU-01-C2 | S2-T01 |
| CA-98 | Nuevo | HU-04-C6 | S2-T01 |
| CA-99 | Nuevo | HU-04-C4 | S2-T01 |
| CA-100 | Nuevo | HU-04-C11 | S2-T01 |
| CA-101 | Nuevo | HU-04-C11 | S2-T01 |
| CA-102 | Nuevo | HU-04-C5 | S2-T01 |
| CA-103 | Nuevo | HU-02-C4 | S2-T01 |
| CA-104 | Nuevo | HU-01-C6 | S2-T02 |
| CA-105 | Nuevo | HU-05-C1, HU-03-C1 | S2-T03 |
| CA-106 | Nuevo | HU-05-C4 | S2-T03 |
| CA-107 | Nuevo | HU-05-C4 | S2-T03 |
| CA-108 | Nuevo | HU-05-C4 | S2-T03 |
| CA-109 | Nuevo | HU-05-C4 | S2-T03 |
| CA-110 | Nuevo | HU-05-C5 | S2-T03 |
| CA-111 | Nuevo | HU-05-C3 | S2-T03 |
| CA-112 | Nuevo | HU-05-C1 | S2-T03 |
| CA-113 | Nuevo | HU-07-C5 | S2-T03 |
| CA-114 | Nuevo | HU-05-C1, HU-04-C7 | S2-T03 |
| CA-115 | Nuevo | HU-05-C1 | S2-T03 |
| CA-116 | Nuevo | HU-05-C4 | S2-T03 |
| CA-117 | Nuevo | HU-06-C5, HU-04-C10 | S2-T04 |
| CA-118 | Nuevo | HU-06-C5, HU-04-C10 | S2-T04 |
| CA-119 | Nuevo | HU-06-C4, HU-06-C5 | S2-T04 |
| CA-120 | Nuevo | HU-07-C3 | S2-T05 |

## Cierre

<!-- La rellena el product-owner en modo cerrar -->
- **Historias terminadas:** HU-04, HU-05, HU-06, HU-07, HU-08, HU-09 y HU-10. No quedan historias pendientes en el backlog.
- **Vuelven al backlog, y por qué:** ninguna.
- **Resultados de los informes (tests, mypy, qa-tester, criticator):**
  - Tests y mypy: 170 casos en verde, de 112 pruebas automáticas, y `mypy app` sin errores.
  - `qa-tester` (commit `b23a55d`): OK. 120 CA OK, 0 KO y 5 WARNING (W1 a W5). W5, cómo crear el entorno en Windows, está corregido en el `README.md`.
  - `qa-tester`, Ajuste de `/docs` (commit `b823fc0`): OK, sin hallazgos nuevos.
  - `criticator` (`final`, commit `f552155`): APTO, sin BLOQUEANTE ni RIESGO RÚBRICA, con dos INCOHERENCIA y tres SUGERENCIA. Las dos INCOHERENCIA, textos desfasados en este fichero y en HU-01, se han corregido en este cierre.
  - CA manuales: CA-77 y CA-80 a CA-83, revisados por el `qa-tester`; el humano confirmó que los tres prompts de CA-81 se usaron. CA-78 y CA-79, ejecutados por la sesión principal en una copia limpia de los ficheros que entraron en `b23a55d`; después solo se añadió al `README.md` una frase sobre Ctrl+C. CA-84, con el .zip de `b23a55d` y un entorno nuevo.
  - **Pendiente tras el cierre (decisión 3):** generar el .zip definitivo desde la etiqueta `cierre-02` y repetir con él CA-82 y CA-84. El .zip provisional, de `f552155`, coincide con git, pero con él no se ha repetido el arranque.
  - Sin comprobar: el funcionamiento en Windows y con Python 3.13.
- **Deuda técnica:** aceptada por el humano el 2026-12-29, salvo donde se indica:
  - W1: un número JSON de más de 4300 cifras da 400, aunque RN-07 pide 422. También ocurre en campos que se ignoran.
  - W2: `/tasks/1.0`, `/tasks/+1`, `/tasks/0_1` y `/tasks/%201` se tratan como la tarea 1, también al modificar y eliminar, aunque la sección 5 de la spec pide 422 si el `id` no es entero.
  - W4: nueve líneas de `tests/` superan los 79 caracteres.
  - S2 del `criticator`: `/docs` describe el 422 con los campos opcionales `input` y `ctx`, que la API no envía (sección 5.6 de la spec).
  - W3, ya decidido antes como WARNING: se aceptan cuerpos en UTF-16 y UTF-32, aunque las secciones 5.1 y 5.4 piden 400.
  - Sigue del sprint 01: al guardar se pierden los permisos puestos a mano en `db/tareas.json`.
  - Riesgo deducido por el `qa-tester`, sin probar: un corte de luz podría perder el último guardado.
- **Qué ha funcionado:**
  - Los fallos de guardado al modificar y eliminar estaban en las historias desde el principio, como pedía la lección del sprint 01, y la auditoría del paso 7 terminó sin KO.
  - El `tester` avisó de las reglas de la spec que no tenían CA, y se añadieron CA-94 a CA-120 antes de programar.
- **Qué cambiar en el próximo sprint:** estas lecciones quedan solo aquí, por decisión del humano de no llevarlas a `AGENTS.md`:
  - Al escribir la spec, comprobar que cada regla y cada error del contrato tienen un CA. En este sprint faltaban 27 y hubo que reabrir una spec ya aprobada.
  - Llevar al backlog cada comportamiento visible cuando se decide en la spec. Aquí se acumularon y hubo que recogerlos de una vez.
  - Volver al tamaño habitual, de 1 a 3 historias. Con siete, la spec pasó de 20 a 120 CA y necesitó cuatro versiones.
  - Incluir en la spec qué debe mostrar `/docs`, para no descubrirlo en el paso 7.
