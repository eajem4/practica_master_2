# Propuesta de ampliación: subtareas

Aprobada por Carlos el 2026-12-29. Al aprobarla no había nada programado; el estado de cada historia está en `docs/backlog.md`. La spec de cada sprint precisa los detalles, como los textos de los errores.

## Principios

- Una subtarea es una tarea normal con `parent_id`. Los cinco endpoints del enunciado siguen funcionando igual para las tareas sin subtareas.
- `GET /tasks` sin parámetros sigue devolviendo todas las tareas en una lista plana.
- Lo calculado (progreso, horas sumadas) va en rutas propias, nunca dentro de los campos de la tarea.
- Crear, modificar y eliminar solo tocan la tarea indicada. Lo que afecta a varias se pide de forma expresa, con un parámetro o una ruta propia.
- Toda operación sobre varias tareas se guarda de una vez: o se hace entera o no cambia nada (como en RN-05 y RN-11).
- Los ficheros de datos actuales se siguen cargando, con `parent_id` igual a `null`.

## Bloque 3. Estructura

| # | Historia | Comportamiento | Rechazos | Tamaño |
|---|---|---|---|---|
| 3.1 | Crear una subtarea | `POST /tasks` admite `parent_id`, opcional y `null` por defecto | 422 si el padre no existe; 409 al borrar una tarea que tiene subtareas | M |
| 3.2 | Mover una tarea | `PUT` con otro `parent_id` la cambia de padre, junto con sus descendientes. Sin `parent_id`, pasa a ser principal (RN-09) | 422 si el padre no existe; 409 si se forma un ciclo | M |
| 3.3 | Ver las subtareas y la ruta | `GET /tasks/{id}/subtasks` da las hijas directas. `GET /tasks/{id}/ancestors` da la cadena desde la tarea principal hasta el padre | 404 si la tarea no existe | S |
| 3.4 | Conservar la jerarquía al reiniciar | Carga los ficheros anteriores y comprueba las relaciones | La API no arranca si hay un padre inexistente, un ciclo o demasiados niveles | M |
| 3.5 | Eliminar en cascada | `DELETE /tasks/{id}?cascade=true` borra la tarea y todas sus descendientes (204) | Sin `cascade` sigue dando 409 si tiene subtareas; no se borra nada | M |

**Límite de niveles:** un máximo de 10. Se comprueba al crear (3.1), al mover (3.2) y al arrancar (3.4), y se rechaza con 409. Conviene fijarlo desde el principio: si se añade después, podría haber datos guardados que no lo cumplan.

## Bloque 4. Consulta y seguimiento

Las consultas solo leen datos. Además, por decisión posterior de Carlos (2026-12-30), el nombre de la persona asignada se guarda sin espacios al principio ni al final, y un nombre vacío queda sin asignar.

| # | Historia | Comportamiento | Rechazos | Tamaño |
|---|---|---|---|---|
| 4.1 | Ver el progreso | `GET /tasks/{id}/progress`: descendientes en total y por estado, porcentaje completado, horas totales y horas pendientes, contando las de la propia tarea | 404 si no existe | M |
| 4.2 | Ver el árbol | `GET /tasks/{id}/tree`: la tarea con sus subtareas anidadas, en orden de `id` | 404 si no existe | M |
| 4.3 | Filtrar el listado | `GET /tasks` con `status`, `priority`, `assigned_to`, `root=true` (solo principales) y `q` (texto en el título). Se pueden combinar | 422 si el estado o la prioridad no son válidos | M |
| 4.4 | Resumen de carga de trabajo | `GET /tasks/summary`: número de tareas y horas por estado y por persona, con un grupo para las que están sin asignar | Ninguno: sin tareas, todo a 0 | S |

**Detalle de 4.1:** una tarea sin subtareas da 100 % si está completada y 0 % si no lo está.

**Aviso técnico para 4.4:** la ruta debe registrarse antes que `/tasks/{id}`. Si no, FastAPI interpreta `summary` como un id y responde 422.

## Bloque 5. Reglas y operaciones con varias tareas

| # | Historia | Comportamiento | Rechazos | Tamaño |
|---|---|---|---|---|
| 5.1 | Controlar el estado completado | Una tarea solo se completa si todas sus descendientes lo están. Tampoco se puede crear, mover o reabrir una subtarea sin completar dentro de una tarea completada | 409, sin cambiar nada | M |
| 5.2 | Completar todo de una vez | `POST /tasks/{id}/complete` completa la tarea y todas sus descendientes | 404 si no existe | S |
| 5.3 | Crear varias subtareas a la vez | `POST /tasks/{id}/subtasks` recibe una lista y las crea todas o ninguna (201) | 404 si el padre no existe; 422 si alguna no es válida; 409 por nivel o padre completado | M |
| 5.4 | Duplicar una tarea | `POST /tasks/{id}/duplicate` copia la tarea y sus descendientes con ids nuevos y en estado `pendiente` (201) | 404 si no existe; 409 si el padre está completado | M |

**Datos ya guardados:** con los bloques 3 y 4 se pueden haber guardado tareas completadas con subtareas pendientes. Deben seguir cargándose; la regla 5.1 se aplica solo a los cambios nuevos.

## Reparto en sprints

Cada bloque se hace en un sprint, por decisión de Carlos (2026-12-29). Es una excepción al tamaño habitual de 1 a 3 historias.

| Sprint | Bloque | Historias, en orden de trabajo |
|---|---|---|
| 3 | Estructura | 3.1, 3.2, 3.4, 3.3 y 3.5 |
| 4 | Consulta y seguimiento | 4.3, 4.1, 4.2 y 4.4 |
| 5 | Reglas y operaciones con varias tareas (`último sprint`) | 5.1, 5.2, 5.3 y 5.4 |

Al cerrar cada sprint queda una versión que se puede entregar, con su etiqueta `cierre-NN` y su .zip.

**Para compensar el tamaño**, según las lecciones del sprint 2:

- Antes de aprobar la spec, comprobar que cada regla y cada error tienen un CA.
- Incluir en la spec qué debe mostrar `/docs`.
- Llevar al backlog cada comportamiento visible en cuanto se decida.
- Hacer un commit por tarea al programar, con la suite en verde para las tareas ya hechas.

## Fuera de la propuesta

- Completar el padre automáticamente al completar la última subtarea: un cambio en una tarea modificaría otra (RN-09).
- Sumar horas dentro de `effort_hours`: mezcla lo escrito con lo calculado. Va en `progress`.
- Dependencias entre tareas, usuarios con contraseña, base de datos y Docker.

## Texto para el `product-owner`

```text
Lanza el product-owner en modo backlog. Quiero ampliar el gestor con subtareas.
La propuesta aprobada está en docs/propuesta-subtareas.md: convierte cada
historia de los bloques 3, 4 y 5 en una HU, con sus casos de rechazo, y respeta
los principios y el reparto en sprints: un bloque por sprint. Comprueba si alguna choca con las RN,
las P o la rúbrica y dímelo antes de darla por lista. No añadas nada que no
esté en la propuesta.
```
