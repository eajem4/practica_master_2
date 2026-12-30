# Backlog

Origen: `docs/PA01_entregable1.md` y las ideas del humano. El sprint 0 (esqueleto) no tiene historias. HU-11 a HU-23 vienen de `docs/propuesta-subtareas.md`, aprobada por el humano el 2026-12-29.

## Resumen

El orden de la tabla es el orden recomendado de trabajo.

| ID | Historia | Prioridad | Tamaño | Estado |
|----|----------|-----------|--------|--------|
| HU-01 | Crear una tarea | Alta | M | Terminada (sprint 01) |
| HU-02 | Consultar una tarea | Alta | S | Terminada (sprint 01) |
| HU-03 | Listar todas las tareas | Alta | S | Terminada (sprint 01) |
| HU-04 | Rechazar datos no válidos al crear | Alta | M | Terminada (sprint 02) |
| HU-05 | Conservar las tareas al reiniciar | Alta | M | Terminada (sprint 02) |
| HU-06 | Modificar una tarea | Alta | M | Terminada (sprint 02) |
| HU-07 | Eliminar una tarea | Alta | M | Terminada (sprint 02) |
| HU-08 | Instalar y arrancar siguiendo el README | Alta | S | Terminada (sprint 02) |
| HU-09 | Documentar el uso de asistentes de IA | Media | S | Terminada (sprint 02) |
| HU-10 | Preparar la entrega del proyecto | Media | S | Terminada (sprint 02) |
| HU-11 | Crear una subtarea | Alta | M | Terminada (sprint 03) |
| HU-12 | Mover una tarea | Alta | M | Terminada (sprint 03) |
| HU-13 | Conservar la jerarquía al reiniciar | Alta | M | Terminada (sprint 03) |
| HU-14 | Ver las subtareas y la ruta | Alta | S | Terminada (sprint 03) |
| HU-15 | Eliminar en cascada | Alta | M | Terminada (sprint 03) |
| HU-16 | Filtrar el listado | Media | M | Terminada (sprint 04) |
| HU-17 | Ver el progreso | Media | M | Terminada (sprint 04) |
| HU-18 | Ver el árbol | Media | M | Terminada (sprint 04) |
| HU-19 | Ver el resumen de carga de trabajo | Media | S | Terminada (sprint 04) |
| HU-20 | Controlar el estado completado | Media | M | En sprint 05 |
| HU-21 | Completar todo de una vez | Media | S | En sprint 05 |
| HU-22 | Crear varias subtareas a la vez | Media | M | En sprint 05 |
| HU-23 | Duplicar una tarea | Media | M | En sprint 05 |

Estados: Pendiente, En sprint NN, Terminada (sprint NN), Descartada.

Reparto de la ampliación, por decisión del humano (2026-12-29): sprint 3, bloque 3 (HU-11 a HU-15); sprint 4, bloque 4 (HU-16 a HU-19); sprint 5, `último sprint`, bloque 5 (HU-20 a HU-23). El humano confirmó el mismo día la prioridad `Alta` para el bloque 3 y `Media` para los bloques 4 y 5.

## Cobertura del enunciado

| Requisito o criterio de la rúbrica | Historias |
|------------------------------------|-----------|
| Crear una nueva tarea (POST /tasks) | HU-01, HU-04 |
| Listar todas las tareas (GET /tasks) | HU-03 |
| Obtener una tarea por su identificador (GET /tasks/{id}) | HU-02 |
| Actualizar una tarea existente (PUT /tasks/{id}) | HU-06 |
| Eliminar una tarea (DELETE /tasks/{id}) | HU-07 |
| Campos de la tarea: id, title, description, priority, effort_hours, status y assigned_to | HU-01 |
| Validación de entrada y salida con modelos de datos | HU-01, HU-04, HU-06 |
| Almacenamiento provisional en un fichero JSON | HU-01, HU-05 |
| Uso de asistentes de IA para generar y revisar código | HU-09 |
| Entrega en .zip con el código, `requirements.txt` y `README.md` | HU-08, HU-10 |
| Criterio 1. Estructura del proyecto FastAPI | HU-08, HU-10 |
| Criterio 2. Modelo Task con Pydantic | HU-01, HU-04, HU-06 |
| Criterio 3. Endpoints CRUD funcionando, con sus códigos HTTP | HU-01, HU-02, HU-03, HU-06, HU-07 |
| Criterio 4. Persistencia de datos | HU-01, HU-02, HU-03, HU-05 |
| Criterio 5. Arranque y documentación de uso de IA | HU-08, HU-09 |

## Detalle

### HU-01 — Crear una tarea

Como usuario, quiero crear una tarea para no olvidar un trabajo pendiente.

**Criterios**
- **HU-01-C1:** si envío solo el título "Preparar informe", la tarea queda guardada con ese título, descripción vacía, prioridad `media`, 0 horas de esfuerzo, estado `pendiente` y sin persona asignada, que se muestra como `assigned_to` igual a `null` (P-01).
- **HU-01-C2:** si envío todos los datos (por ejemplo, prioridad `alta`, 2.5 horas, estado `en progreso` y asignada a "Ana"), la tarea se guarda con esos valores.
- **HU-01-C3:** la respuesta confirma la creación y muestra la tarea completa, con el identificador que le ha dado el sistema.
- **HU-01-C4:** los identificadores son números enteros que aumentan de uno en uno: si creo dos tareas seguidas y la primera recibe el 1, la segunda recibe el 2.
- **HU-01-C5:** si no envío el título, la tarea se rechaza y no se guarda nada.
- **HU-01-C6:** si la tarea no se puede guardar, por ejemplo porque el disco está lleno, se me avisa con un error 500 y el mensaje "No se ha podido guardar la tarea" (P-06), y la tarea no se da por creada: con las tareas 1 y 2 ya guardadas, las dos siguen intactas en el fichero de datos, la nueva no aparece al consultar ni al listar, y la siguiente que se cree bien recibe el 3.

**Choca con:** nada
**Datos ya guardados:** el fichero de datos partía vacío. Solo en el sprint 01 hubo una limitación temporal, aceptada por el humano (P-05): al arrancar no se cargaban las tareas guardadas, la primera que se creaba sobrescribía el fichero y los identificadores volvían a empezar en 1. HU-05 la eliminó en el sprint 02 (P-07)
**Dudas:** ninguna

### HU-02 — Consultar una tarea

Como usuario, quiero consultar una tarea por su identificador para ver todos sus datos.

**Criterios**
- **HU-02-C1:** si acabo de crear una tarea y la consulto por su identificador, veo los mismos datos que se guardaron.
- **HU-02-C2:** si hay varias tareas, veo solo la del identificador que he pedido.
- **HU-02-C3:** si pido un identificador que no existe, por ejemplo el 999, se me avisa con el mensaje "Tarea no encontrada" (P-02).
- **HU-02-C4:** si el identificador no es un número entero, por ejemplo "abc", la petición se rechaza por no ser válida.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo se leen
**Dudas:** ninguna

### HU-03 — Listar todas las tareas

Como usuario, quiero ver todas las tareas para saber qué trabajo hay y en qué estado está.

**Criterios**
- **HU-03-C1:** si he creado tres tareas, la lista muestra las tres, cada una con todos sus datos y en orden creciente de identificador, que es el de creación (P-03).
- **HU-03-C2:** si no hay ninguna tarea, recibo una lista vacía, no un error.

No tiene caso de rechazo: el usuario no envía ningún dato.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo se leen
**Dudas:** ninguna

### HU-04 — Rechazar datos no válidos al crear

Como usuario, quiero que se rechacen los datos no válidos al crear una tarea para poder fiarme de la información guardada.

**Criterios**
- **HU-04-C1:** se aceptan las prioridades `baja`, `media`, `alta` y `bloqueante`; con cualquier otra, por ejemplo "urgente", la tarea se rechaza.
- **HU-04-C2:** se aceptan los estados `pendiente`, `en progreso`, `en revisión` y `completada`; con cualquier otro, por ejemplo "cancelada", la tarea se rechaza.
- **HU-04-C3:** se aceptan horas de esfuerzo decimales, como 1.5, y también 0; si son negativas, como -1, la tarea se rechaza.
- **HU-04-C4:** si un dato no es del tipo esperado, por ejemplo "muchas" o `true` como horas de esfuerzo, la tarea se rechaza. La única excepción son las horas escritas como texto (HU-04-C11). Un dato con valor `null` también se rechaza, con dos excepciones: la persona asignada, que con `null` queda sin asignar, y la tarea padre, que con `null` deja la tarea como principal (HU-11-C2).
- **HU-04-C5:** cuando una tarea se rechaza, la respuesta indica cada dato incorrecto, sin repetir el valor recibido (P-10), la lista de tareas queda como estaba y no se gasta ningún identificador.
- **HU-04-C6:** si el título está vacío o formado solo por espacios en blanco, incluidos tabuladores y saltos de línea, la tarea se rechaza. Los textos válidos se guardan como se envían, sin recortar espacios: el título `" A "` se guarda como `" A "`. Desde el sprint 04 hay una excepción, la persona asignada (HU-16-C11).
- **HU-04-C7:** si envío un identificador al crear, por ejemplo el 50, se ignora: la tarea se crea con el que le corresponde según el sistema. También se ignora, y no se guarda, cualquier dato que no sea de la tarea.
- **HU-04-C8:** si un texto (título, descripción o persona asignada) contiene caracteres Unicode no válidos, por ejemplo `"\ud800"`, la tarea se rechaza y se indica qué dato es incorrecto.
- **HU-04-C9:** si las horas de esfuerzo no son un número finito, por ejemplo `1e999`, la tarea se rechaza, igual que con horas negativas.
- **HU-04-C10:** una petición con datos no válidos se rechaza siempre como no válida, nunca como un error interno, y con una respuesta legible, aunque tenga varios errores a la vez: por ejemplo, sin título y con la descripción `"\ud800"`. Lo mismo ocurre si la petición entera está mal formada: JSON mal escrito, sin contenido, con una lista en lugar de una tarea o sin indicar que es JSON. Si el contenido no está en UTF-8, se rechaza con un error 400. Un identificador que no es un número entero se rechaza con el mismo formato de respuesta. La explicación de estos errores puede estar en inglés.
- **HU-04-C11:** las horas de esfuerzo también se aceptan como texto si representa un número decimal con punto: si envío `"2.5"`, se guardan y se devuelven como el número 2.5. Al texto se le aplican las mismas reglas que al número: con `"muchas"`, `""`, `"2,5"` (con coma), `"-1"`, `"NaN"` o `"1e999"`, la tarea se rechaza (P-11). El texto solo puede tener cifras y, si acaso, un punto con más cifras detrás: también se rechazan `"1e3"`, `" 2.5 "`, `"5."` o `"+1"`.

**Choca con:** nada
**Datos ya guardados:** no cambia el formato; las tareas válidas ya guardadas no se tocan
**Dudas:** ninguna

### HU-05 — Conservar las tareas al reiniciar

Como usuario, quiero que mis tareas sigan ahí cuando se reinicia la aplicación para no tener que volver a crearlas.

**Criterios**
- **HU-05-C1:** si creo dos tareas y se reinicia la aplicación, las dos siguen en la lista con los mismos datos, incluidos los acentos. La lista sale en orden creciente de identificador aunque el fichero esté desordenado. Al cargar, un dato opcional que falte toma su valor por defecto, unas horas escritas como texto válido pasan a número y un dato que no sea de la tarea se ignora y desaparece del fichero la siguiente vez que se guarda. Desde el sprint 04, también se corrige el nombre de la persona asignada: se quitan los espacios del principio y del final y, si queda vacío, la tarea pasa a estar sin asignar (HU-16-C12). Arrancar y consultar no cambian el fichero.
- **HU-05-C2:** si antes de reiniciar la última tarea creada era la 2, la siguiente que creo recibe el 3.
- **HU-05-C3:** si todavía no existe el fichero de datos, la aplicación arranca con la lista vacía y permite crear tareas. El fichero no se crea hasta que se guarda la primera tarea; si ese guardado falla, sigue sin existir.
- **HU-05-C4:** si el fichero de datos existe pero no se puede leer, porque está dañado o su contenido no tiene la forma esperada (por ejemplo, un identificador repetido), la aplicación no arranca, muestra el mensaje `No se ha podido cargar <ruta>: <motivo>` (P-12) y deja el fichero como estaba.
- **HU-05-C5:** si el fichero de datos se puede leer, pero alguna tarea tiene datos que se rechazarían al crearla (HU-04), por ejemplo unas horas de esfuerzo con valor `Infinity`, la aplicación no arranca, muestra el mismo mensaje que en HU-05-C4, con el dato incorrecto en el motivo, y deja el fichero como estaba. No se carga ninguna tarea, tampoco las válidas.

**Choca con:** P-05, la limitación temporal de no cargar las tareas al arrancar. Esta historia la sustituye; el humano la aceptó el 2026-12-29 solo hasta que se haga HU-05
**Datos ya guardados:** si todas las tareas que haya en el fichero al incorporar esta historia son válidas, se cargan sin perder datos; si alguna no lo es, se aplica HU-05-C5 y hay que corregir el fichero a mano. Un fichero del sprint 01, que no guarda el último identificador asignado, se carga igual y se continúa a partir del mayor que haya (P-08). Las que se sobrescribieron antes por la limitación de P-05 no se pueden recuperar
**Dudas:** ninguna

Depende de HU-04: si no se rechazan antes los datos no válidos al crear, una tarea aceptada podría impedir el siguiente arranque. Pueden ir en el mismo sprint.

### HU-06 — Modificar una tarea

Como usuario, quiero modificar una tarea para mantener al día su estado, su responsable y el resto de sus datos.

**Criterios**
- **HU-06-C1:** si envío la tarea completa con el estado cambiado a `completada`, la respuesta muestra la tarea modificada y, al consultarla después, veo los nuevos datos.
- **HU-06-C2:** la modificación sustituye todos los datos de la tarea, pero conserva su identificador.
- **HU-06-C3:** las demás tareas no cambian.
- **HU-06-C4:** si la tarea no existe, por ejemplo la 999, se me avisa con el mensaje "Tarea no encontrada" (P-02) y no se crea ninguna. Si el identificador no es un número entero, por ejemplo "abc", la petición se rechaza por no ser válida.
- **HU-06-C5:** se aplican las mismas reglas que al crear (HU-04): si falta el título o está en blanco, la prioridad es "urgente", el estado es "cancelada", las horas son -1 o la petición entera está mal formada, la modificación se rechaza y la tarea queda como estaba. Si además la tarea no existe, se avisa de los datos no válidos, no de que no se ha encontrado.
- **HU-06-C6:** si se reinicia la aplicación, la tarea conserva los datos modificados.
- **HU-06-C7:** si al modificar no envío un dato opcional, vuelve a su valor por defecto: si la tarea tenía descripción y prioridad `alta` y envío solo el título, queda con descripción vacía y prioridad `media`.
- **HU-06-C8:** si al modificar la tarea 1 envío otro identificador, por ejemplo el 50, se ignora: se modifica la tarea 1, que sigue siendo la 1.
- **HU-06-C9:** si la modificación no se puede guardar, por ejemplo porque el disco está lleno, se me avisa con un error 500 y el mensaje "No se ha podido guardar la tarea" (P-09), y el cambio no se da por hecho: al consultar la tarea veo los datos que tenía antes, y todas las tareas guardadas siguen intactas en el fichero de datos.

**Choca con:** nada
**Datos ya guardados:** esta historia no cambia el formato (el cambio de P-08 viene de HU-07); solo se sustituyen los datos de la tarea modificada
**Dudas:** ninguna

Depende de HU-04 y HU-05.

### HU-07 — Eliminar una tarea

Como usuario, quiero eliminar una tarea para que no aparezca trabajo que ya no hay que hacer.

**Criterios**
- **HU-07-C1:** si elimino una tarea, recibo una confirmación sin contenido y la tarea deja de aparecer en la lista y, si la consulto, se me avisa de que no se ha encontrado.
- **HU-07-C2:** las demás tareas no cambian.
- **HU-07-C3:** si intento eliminar una tarea que no existe o que ya he eliminado, se me avisa con el mensaje "Tarea no encontrada" (P-02) y no cambia nada. Si el identificador no es un número entero, por ejemplo "abc", la petición se rechaza por no ser válida.
- **HU-07-C4:** el identificador de una tarea eliminada no se reutiliza: si elimino la 3, que era la última, la siguiente que creo recibe el 4.
- **HU-07-C5:** lo anterior se cumple también si se reinicia la aplicación entre la eliminación y la nueva creación, y la tarea eliminada no reaparece.
- **HU-07-C6:** si la eliminación no se puede guardar, por ejemplo porque el disco está lleno, se me avisa con un error 500 y el mensaje "No se ha podido eliminar la tarea" (P-09), y la tarea no se da por eliminada: sigue apareciendo al consultar y al listar, y todas las tareas guardadas siguen intactas en el fichero de datos.

**Choca con:** RN-03, que fijaba el formato del fichero de datos. La sustituye RN-06, que añade el último identificador asignado (P-08)
**Datos ya guardados:** el fichero de datos incorpora un dato nuevo y opcional, `ultimo_id`, con el último identificador asignado (P-08). Las tareas guardadas antes de esta historia se siguen cargando; si ese dato falta o es menor que el mayor identificador que haya, se continúa a partir de este
**Dudas:** ninguna

Depende de HU-05.

### HU-08 — Instalar y arrancar siguiendo el README

Como usuario, quiero unas instrucciones breves de instalación y arranque para poner en marcha la aplicación sin ayuda.

**Criterios**
- **HU-08-C1:** el `README.md` explica cómo instalar las dependencias a partir de `requirements.txt` y cómo arrancar la aplicación.
- **HU-08-C2:** si sigo esas instrucciones en una copia limpia del proyecto, la aplicación arranca con `fastapi dev` sin errores.
- **HU-08-C3:** el `README.md` indica en qué dirección se puede probar la aplicación una vez arrancada.

No tiene caso de rechazo: es documentación, el usuario no envía ningún dato. El `README.md` lo escribe el humano.

**Choca con:** nada
**Datos ya guardados:** no afecta
**Dudas:** ninguna

### HU-09 — Documentar el uso de asistentes de IA

Como evaluador, quiero saber qué asistente de IA se ha usado y con qué prompts para valorar cómo se ha construido el proyecto.

**Criterios**
- **HU-09-C1:** el `README.md` dice qué asistente de IA se ha utilizado.
- **HU-09-C2:** el `README.md` incluye dos o tres prompts representativos, usados de verdad en el proyecto.

No tiene caso de rechazo: es documentación. El `README.md` lo escribe el humano, que guarda los prompts según avanza el trabajo.

**Choca con:** nada
**Datos ya guardados:** no afecta
**Dudas:** ninguna; el humano aceptó el rol "evaluador" el 2026-12-29, solo para HU-09 y HU-10

### HU-10 — Preparar la entrega del proyecto

Como evaluador, quiero recibir el proyecto completo en un único archivo comprimido para poder ejecutarlo y puntuarlo.

**Criterios**
- **HU-10-C1:** el .zip contiene la carpeta del proyecto con todos los archivos Python necesarios, `requirements.txt` y `README.md`.
- **HU-10-C2:** el código está dividido en al menos tres archivos, como pide la rúbrica: entrada de la aplicación, modelos y rutas o almacenamiento.
- **HU-10-C3:** si descomprimo el .zip en una carpeta nueva y sigo el `README.md`, la aplicación arranca y puedo crear una tarea y consultarla.

No tiene caso de rechazo: es la entrega del proyecto, no un comportamiento de la aplicación. Va en el último sprint.

**Choca con:** nada
**Datos ya guardados:** no afecta
**Dudas:** ninguna

### Ampliación de subtareas: común a HU-11 a HU-23

- Una subtarea es una tarea normal que indica cuál es su tarea padre (`parent_id`). Una tarea principal no tiene padre: su `parent_id` es `null`. Las descendientes de una tarea son sus subtareas, las subtareas de estas y así sucesivamente.
- `GET /tasks` sin parámetros sigue devolviendo todas las tareas en una lista plana.
- Lo calculado va en rutas propias, nunca dentro de los campos de la tarea.
- Crear, modificar y eliminar solo tocan la tarea indicada. Lo que afecta a varias se pide de forma expresa.
- Toda operación sobre varias tareas se hace entera o no cambia nada, tampoco si falla el guardado (como en RN-05 y RN-11).
- Hay un máximo de 10 niveles, y la tarea principal ocupa el primero (confirmado por el humano el 2026-12-29).
- Las listas de subtareas salen en orden creciente de identificador (confirmado por el humano el 2026-12-29).
- Siguen valiendo las reglas ya aprobadas: por ejemplo, el aviso "Tarea no encontrada" (P-02) y el rechazo de un identificador que no es un número entero (HU-04-C10).

### HU-11 — Crear una subtarea

Bloque 3, sprint 3 (propuesta 3.1).

Como usuario, quiero crear una tarea dentro de otra para dividir un trabajo grande en partes.

**Criterios**
- **HU-11-C1:** si existe la tarea 1 y creo otra con `parent_id` igual a 1, queda guardada como subtarea de la 1, y la respuesta muestra su `parent_id`. La tarea 1 no cambia.
- **HU-11-C2:** si no indico padre, o envío `null`, la tarea se crea como principal y se muestra con `parent_id` igual a `null`.
- **HU-11-C3:** si el padre no existe, por ejemplo el 999, la tarea se rechaza por no ser válida (422) con el mensaje "La tarea padre no existe" (P-13), no se guarda nada y no se gasta ningún identificador. Si además hay otros datos no válidos, la respuesta señala solo esos otros datos (P-17). `parent_id` solo admite un número entero o `null`: con `"1"`, `1.0` o `true`, la tarea también se rechaza (422).
- **HU-11-C4:** puedo crear una subtarea en el nivel 10. Si su padre ya está en el nivel 10, se rechaza (409) con el mensaje "Se supera el máximo de 10 niveles" (P-15) y no se guarda nada.
- **HU-11-C5:** si intento eliminar una tarea que tiene subtareas, se rechaza (409) con el mensaje "La tarea tiene subtareas" (P-14) y no se borra nada. Una tarea sin subtareas se elimina como hasta ahora (204).
- **HU-11-C6:** el listado sin parámetros muestra las tareas principales y las subtareas en una lista plana, en orden creciente de identificador.

**Choca con:** el humano aprobó estos cambios el 2026-12-29:
- RN-06: dice que cada tarea se guarda "con los siete campos de `Task`"; pasan a ser ocho. La sección 4 y HU-04-C4 solo admiten `null` en la persona asignada; también lo admitirá `parent_id`. RN-06 se sustituirá por una regla nueva que incluya `parent_id`.
- RN-10 y "DELETE" en `AGENTS.md`: eliminar borra siempre la tarea; ahora se rechaza si tiene subtareas. RN-10 se sustituirá por una regla nueva, común con HU-15; los identificadores siguen sin reutilizarse.
- Rúbrica, criterio 3 ("204 al borrar"): se mantiene para las tareas sin subtareas; con subtareas se responde 409.

**Datos ya guardados:** `parent_id` es un dato nuevo y opcional. Los ficheros actuales se siguen cargando, con `parent_id` igual a `null`
**Dudas:** ninguna; el humano decidió el 2026-12-29 los mensajes y lo que precisa C3

### HU-12 — Mover una tarea

Bloque 3, sprint 3 (propuesta 3.2).

Como usuario, quiero cambiar una tarea de padre para reorganizar el trabajo sin volver a crearla.

**Criterios**
- **HU-12-C1:** si la tarea 3 es subtarea de la 1 y la modifico con `parent_id` igual a 2, pasa a ser subtarea de la 2.
- **HU-12-C2:** sus descendientes se mueven con ella: siguen colgando de la misma tarea y sus datos no cambian.
- **HU-12-C3:** si modifico una subtarea sin enviar `parent_id`, pasa a ser principal, como cualquier dato opcional que no se envía (RN-09).
- **HU-12-C4:** si el nuevo padre no existe, por ejemplo el 999, la modificación se rechaza por no ser válida (422) con el mensaje "La tarea padre no existe" (P-13) y nada cambia. Valen también las demás reglas de HU-11-C3: qué valores admite `parent_id` y qué se señala si hay otros datos no válidos (P-17).
- **HU-12-C5:** si se forma un ciclo, la modificación se rechaza (409) con el mensaje "Una tarea no puede colgar de sí misma ni de sus descendientes" (P-16) y nada cambia: por ejemplo, si el nuevo padre es la propia tarea o una de sus descendientes.
- **HU-12-C6:** si la tarea movida o alguna de sus descendientes pasa del nivel 10, la modificación se rechaza (409) con el mensaje "Se supera el máximo de 10 niveles" (P-15) y nada cambia.
- **HU-12-C7:** si la tarea que modifico no existe y el padre que indico tampoco, la modificación se rechaza por no ser válida (422), no se avisa de que la tarea no se ha encontrado (404), igual que en HU-06-C5. Nada cambia. Si hay varios motivos de rechazo, se avisa del primero en este orden: datos no válidos (422), padre inexistente (422), tarea inexistente (404), ciclo (409) y máximo de niveles (409).

**Choca con:** nada; C3 aplica RN-09
**Datos ya guardados:** no cambia el formato, aparte del dato que añade HU-11
**Dudas:** ninguna; el humano decidió el 2026-12-29 los mensajes, C7 y el orden de los rechazos

Depende de HU-11.

### HU-13 — Conservar la jerarquía al reiniciar

Bloque 3, sprint 3 (propuesta 3.4).

Como usuario, quiero que las relaciones entre mis tareas se conserven al reiniciar la aplicación para no tener que reorganizarlas.

**Criterios**
- **HU-13-C1:** si creo una tarea con subtareas y se reinicia la aplicación, cada una conserva su padre.
- **HU-13-C2:** si el fichero de datos es anterior a las subtareas, se carga sin perder nada y todas sus tareas son principales.
- **HU-13-C3:** si alguna tarea del fichero tiene un padre que no existe, la aplicación no arranca.
- **HU-13-C4:** si las relaciones del fichero forman un ciclo, por ejemplo la 1 dentro de la 2 y la 2 dentro de la 1, la aplicación no arranca.
- **HU-13-C5:** si alguna tarea del fichero está por debajo del nivel 10, la aplicación no arranca.
- **HU-13-C6:** en los casos C3 a C5 se muestra el mensaje `No se ha podido cargar <ruta>: <motivo>` (P-12) y el fichero queda como estaba. El motivo es, en cada caso (P-19): `parent_id: la tarea <id> tiene un padre que no existe`, `parent_id: la tarea <id> forma parte de un ciclo` o `parent_id: la tarea <id> supera el máximo de 10 niveles`. Si hay varias tareas afectadas, basta con señalar una. En un ciclo se señala una tarea que está dentro de él, no una que solo cuelga de él: si la 1 cuelga de la 2, y la 2 y la 3 forman un ciclo, se señala la 2 o la 3, nunca la 1. Si el fichero tiene varios de estos problemas, se avisa del primero en este orden: padre inexistente, ciclo y demasiados niveles. Si `parent_id` tiene un valor que no se admite (HU-11-C3), se aplica HU-05-C5 y el motivo nombra `parent_id`.

**Choca con:** RN-08, que enumera los motivos por los que la aplicación no arranca; se añaden tres. El humano aprobó el 2026-12-29 sustituirla por una versión ampliada con los tres motivos nuevos
**Datos ya guardados:** los ficheros actuales se siguen cargando. Un fichero editado a mano con relaciones no válidas hay que corregirlo a mano
**Dudas:** ninguna; el humano decidió el 2026-12-29 los motivos de C6, qué tarea se señala en un ciclo y el orden de los avisos

Depende de HU-11.

### HU-14 — Ver las subtareas y la ruta

Bloque 3, sprint 3 (propuesta 3.3).

Como usuario, quiero ver las subtareas de una tarea y de qué tareas cuelga para situarla dentro del trabajo.

**Criterios**
- **HU-14-C1:** si la tarea 1 tiene las subtareas 2 y 3, y la 4 es subtarea de la 2, las subtareas de la 1 (`GET /tasks/{id}/subtasks`) son la 2 y la 3, en orden creciente de identificador (P-03), sin la 4.
- **HU-14-C2:** si la tarea no tiene subtareas, recibo una lista vacía, no un error.
- **HU-14-C3:** la ruta de la tarea 4 del ejemplo (`GET /tasks/{id}/ancestors`) es la 1 y la 2, en ese orden: desde la principal hasta su padre.
- **HU-14-C4:** la ruta de una tarea principal es una lista vacía.
- **HU-14-C5:** si la tarea no existe, por ejemplo la 999, las dos consultas avisan de que no se ha encontrado (404).

**Choca con:** nada
**Datos ya guardados:** no afecta; solo se leen
**Dudas:** ninguna

Depende de HU-11.

### HU-15 — Eliminar en cascada

Bloque 3, sprint 3 (propuesta 3.5).

Como usuario, quiero eliminar una tarea junto con todas sus descendientes para descartar un trabajo entero de una vez.

**Criterios**
- **HU-15-C1:** si pido expresamente la eliminación en cascada (`DELETE /tasks/{id}?cascade=true`), se borran la tarea y todas sus descendientes, de cualquier nivel, y recibo una confirmación sin contenido (204).
- **HU-15-C2:** las demás tareas no cambian, tampoco el padre de la tarea eliminada.
- **HU-15-C3:** si no pido la cascada y la tarea tiene subtareas, se rechaza (409) con el mensaje "La tarea tiene subtareas" (P-14) y no se borra nada.
- **HU-15-C4:** si la tarea no existe, se avisa de que no se ha encontrado (404) y no se borra nada.
- **HU-15-C5:** si la eliminación no se puede guardar, se avisa como en HU-07-C6 y no se borra ninguna.
- **HU-15-C6:** no se reutiliza el identificador de ninguna de las tareas eliminadas, tampoco después de reiniciar.
- **HU-15-C7:** si el valor de `cascade` no es válido, por ejemplo `cascade=abc` o vacío, la petición se rechaza (422) y no se borra nada. Se admiten, sin distinguir mayúsculas (P-18): `true`, `1`, `yes`, `y`, `on` y `t` para pedir la cascada, y `false`, `0`, `no`, `n`, `off` y `f` para no pedirla.

**Choca con:** RN-10: "eliminar borra la tarea de forma definitiva. Las demás no cambian"; con la cascada también se borran las descendientes. El humano aprobó el 2026-12-29 sustituirla por una regla nueva, común con HU-11; los identificadores siguen sin reutilizarse
**Datos ya guardados:** no cambia el formato
**Dudas:** ninguna; el humano decidió el 2026-12-29 el mensaje de C3 y lo que precisa C7

Depende de HU-11.

### HU-16 — Filtrar el listado

Bloque 4, sprint 4 (propuesta 4.3).

Como usuario, quiero filtrar el listado para encontrar pronto las tareas que me interesan.

**Criterios**
- **HU-16-C1:** puedo filtrar por estado (`status`), por prioridad (`priority`) y por persona asignada (`assigned_to`): si pido el estado `pendiente`, veo solo las tareas pendientes. La persona se compara con el nombre completo, según C8: con "Ana" no aparecen las tareas de "Ana María".
- **HU-16-C2:** puedo pedir solo las tareas principales (`root=true`). Con `root=false` no se filtra, como si no se enviara. Se admiten los mismos valores que en `cascade` (P-18, HU-15-C7): por ejemplo, `1` y `yes` equivalen a `true`, y `0` y `no`, a `false`.
- **HU-16-C3:** puedo buscar un texto en el título (`q`): con "informe" aparece "Preparar informe". No se distinguen mayúsculas, acentos ni diéresis: con "revision" aparece "Revisión" y con "pinguino", "pingüino". La ñ sí se distingue de la n: con "ano" no aparece "año". Es la única excepción: las demás marcas, como la de la ç o la de la ã, se tratan como un acento. Los espacios cuentan: con "informe " (con un espacio al final) no aparece "Preparar informe". Si `q` está vacío, no se filtra.
- **HU-16-C4:** si combino filtros, veo solo las tareas que los cumplen todos.
- **HU-16-C5:** el resultado es una lista plana en orden creciente de identificador. Si ninguna tarea cumple los filtros, la lista está vacía.
- **HU-16-C6:** sin filtros, veo todas las tareas, como hasta ahora.
- **HU-16-C7:** si el estado, la prioridad o `root` no son válidos, por ejemplo "cancelada", "urgente" o "abc", la petición se rechaza (422). También si cualquiera de los tres se envía vacío.
- **HU-16-C8:** al comparar personas no se distinguen mayúsculas, acentos ni diéresis: con "jose" aparecen las tareas de "José", "Jose" y "JOSE", cada una con sus propias mayúsculas y acentos, pero no las de "José Luis". La ñ sí se distingue de la n: con "Pena" no aparecen las de "Peña". Es la única excepción: las demás marcas se tratan como un acento, y con "Conceicao" aparecen las de "Conceição". Los espacios del principio y del final no cuentan: con "Ana " (con un espacio al final) aparecen las de "Ana". Los interiores sí: con "JoséLuis" no aparecen las de "José Luis".
- **HU-16-C9:** si `assigned_to` se envía vacío o formado solo por espacios, veo solo las tareas sin asignar.
- **HU-16-C10:** un filtro que no existe, por ejemplo `estado=pendiente`, se ignora, como si no se enviara.
- **HU-16-C11:** al crear y al modificar una tarea, la persona asignada se guarda sin espacios al principio ni al final: `" Ana "` se guarda y se devuelve como `"Ana"`. Los espacios interiores se mantienen: `" Ana María "` pasa a ser `"Ana María"`. Un nombre vacío (`""`) o formado solo por espacios, como `"   "`, se guarda como sin asignar (`null`). También cuentan como espacios los tabuladores y los saltos de línea, como en el título (HU-04-C6), y vale igual al comparar (C8 y C9). El título y la descripción se siguen guardando como se envían.
- **HU-16-C12:** al arrancar, la regla de C11 se aplica a las tareas ya guardadas: si en el fichero la tarea 1 es de `" Ana "`, la 2 de `""` y la 3 de `"   "`, la aplicación arranca, la 1 se muestra asignada a `"Ana"` y la 2 y la 3, sin asignar. Arrancar y consultar no cambian el fichero: se actualiza con el siguiente cambio que se guarde.
- **HU-16-C13:** si un filtro se repite, cuenta solo el último: con `status=pendiente&status=completada` veo solo las tareas completadas.

**Choca con:** el humano aprobó estos cambios:
- "Fuera de alcance" (sección 2 de la spec): "Buscar o filtrar tareas" sale de esa lista (2026-12-29). Gestionar usuarios o permisos sigue fuera.
- HU-04-C6 y la sección 4 de la spec: "Los textos se guardan como se envían, sin recortar espacios". C11 añade la excepción de la persona asignada (2026-12-30). El arquitecto cambia la sección 4 y CA-97, que pasa a `Modificado`: hoy espera que `" Ana "` se conserve con sus espacios.

**Datos ya guardados:** los filtros solo leen y el formato del fichero no cambia. Los ficheros actuales se siguen cargando; los nombres con espacios alrededor, vacíos o de solo espacios se corrigen al cargar (C12)
**Dudas:** ninguna; el humano decidió el 2026-12-29 y el 2026-12-30 lo que precisan los criterios. C8 sustituye a la coincidencia exacta que decía antes C1

Depende de HU-11.

### HU-17 — Ver el progreso

Bloque 4, sprint 4 (propuesta 4.1).

Como usuario, quiero ver el progreso de una tarea para saber cuánto trabajo queda.

**Criterios**
- **HU-17-C1:** al consultar el progreso (`GET /tasks/{id}/progress`), veo cuántas descendientes tiene la tarea, de cualquier nivel, en total (`total_descendants`) y por cada estado (`descendants_by_status`, un objeto con los cuatro estados). Los cuatro estados aparecen siempre, con 0 si no hay ninguna. Los nombres de los campos nuevos están en inglés, y los valores de estado, tal cual (`en progreso`).
- **HU-17-C2:** veo las horas totales (`total_hours`) y las horas pendientes (`pending_hours`), contando las de la propia tarea y las de sus descendientes: si la tarea tiene 2 horas y sus dos subtareas 3 y 1.5, las totales son 6.5. Las pendientes son las de todas las tareas sin completar, no solo las del estado `pendiente`: si solo está completada la subtarea de 3 horas, son 3.5. Las sumas son exactas: 0.1 y 0.2 dan 0.3.
- **HU-17-C3:** veo el porcentaje completado (`completed_percentage`), redondeado a un decimal. Si la tarea tiene subtareas, es el número de descendientes completadas entre el total de descendientes, sin contar la propia tarea: 1 de 3 da 33.3 y 2 de 3 da 66.7. Los empates se redondean hacia arriba: 1 de 16, que es 6.25, da 6.3. Un porcentaje muy pequeño puede dar 0.0: por ejemplo, 1 de 3000. Solo vale 100 si están completadas todas las descendientes; mientras falte alguna, el máximo es 99.9: 1999 de 2000 da 99.9. Una tarea sin subtareas da 100 % si está completada y 0 % si no lo está.
- **HU-17-C4:** las horas sumadas no cambian las `effort_hours` de ninguna tarea.
- **HU-17-C5:** si la tarea no existe, se avisa de que no se ha encontrado (404).

**Choca con:** nada
**Datos ya guardados:** no afecta; solo se leen
**Límite conocido:** no se trata el caso de unas horas tan enormes que su suma no es un número finito (aceptado por el humano el 2026-12-30)
**Dudas:** ninguna; el humano decidió el 2026-12-29 y el 2026-12-30 lo que precisan C1, C2 y C3. Aceptó que pueda haber un 100 % con horas pendientes, si solo falta completar la propia tarea

Depende de HU-11.

### HU-18 — Ver el árbol

Bloque 4, sprint 4 (propuesta 4.2).

Como usuario, quiero ver una tarea con todas sus subtareas anidadas para entender cómo se divide el trabajo.

**Criterios**
- **HU-18-C1:** si la 2 es subtarea de la 1 y la 4 de la 2, el árbol de la 1 (`GET /tasks/{id}/tree`) muestra la 1, dentro la 2 y dentro de esta la 4, cada una con todos sus datos. Las subtareas anidadas de cada tarea van en `subtasks`.
- **HU-18-C2:** las subtareas de una misma tarea salen en orden creciente de identificador.
- **HU-18-C3:** el árbol de una tarea sin subtareas muestra solo esa tarea, con una lista vacía de subtareas anidadas (`subtasks`). Lo mismo ocurre con cada tarea del árbol que no tiene subtareas.
- **HU-18-C4:** el árbol empieza en la tarea pedida: no incluye a su padre ni a las otras subtareas de este. Si la tarea pedida es una subtarea, muestra su `parent_id` real: en el ejemplo de C1, el árbol de la 2 la muestra con `parent_id` igual a 1.
- **HU-18-C5:** si la tarea no existe, se avisa de que no se ha encontrado (404).

**Choca con:** nada
**Datos ya guardados:** no afecta; solo se leen
**Dudas:** ninguna; el humano decidió el 2026-12-30 lo que precisan C3 y C4

Depende de HU-11.

### HU-19 — Ver el resumen de carga de trabajo

Bloque 4, sprint 4 (propuesta 4.4).

Como usuario, quiero ver un resumen de tareas y horas para saber cómo está repartido el trabajo.

**Criterios**
- **HU-19-C1:** el resumen (`GET /tasks/summary`) muestra el número de tareas y las horas en dos desgloses separados: uno por estado (`by_status`, un objeto con los cuatro estados) y otro por persona (`by_person`, una lista). Cada grupo lleva el número de tareas (`tasks`) y las horas (`hours`), y los de `by_person`, además, el nombre de la persona (`assigned_to`). Cuenta todas las tareas, principales y subtareas. Los cuatro estados aparecen siempre, aunque estén a 0. Las sumas de horas son exactas: 0.1 y 0.2 dan 0.3. Los nombres de los campos nuevos están en inglés, y los valores de estado, tal cual (`en progreso`).
- **HU-19-C2:** en el desglose por persona, las tareas sin asignar aparecen en un grupo propio, con `assigned_to` igual a `null`. Aparece siempre, aunque esté a 0.
- **HU-19-C3:** sin tareas, los cuatro estados y el grupo sin asignar salen a 0, no aparece ninguna persona y no hay ningún error.
- **HU-19-C4:** las personas se comparan como en HU-16-C8, y cada una aparece una sola vez, con la suma de todas sus tareas y horas y el nombre escrito como en su tarea de identificador más bajo: si la tarea 1 es de "José", con 2 horas, y la 2 de "JOSE", con 3, aparece solo "José", con 2 tareas y 5 horas. "Peña" y "Pena" son personas distintas; "Ana" y "Ana " (con un espacio al final), la misma. Ver el resumen no cambia las tareas guardadas: la 2 sigue siendo de "JOSE".
- **HU-19-C5:** las personas salen en orden alfabético, con el grupo sin asignar al final: "Ana", "Luis" y sin asignar. No cuentan mayúsculas, acentos ni otras marcas: "Ángel", "beto", "Zoe". La ñ va entre la n y la o: "Penka", "Peña", "Peoria". Un espacio va antes que cualquier letra: "Ana", "Ana María", "Anabel". La posición de otros caracteres, como guiones, apóstrofos y cifras, no está garantizada.

No tiene caso de rechazo: el usuario no envía ningún dato.

Aviso de la propuesta para el arquitecto: esta ruta debe registrarse antes que `/tasks/{id}`; si no, `summary` se interpreta como un identificador y se responde 422.

**Choca con:** nada
**Datos ya guardados:** no afecta; solo se leen
**Límite conocido:** el mismo que en HU-17, con las horas enormes
**Dudas:** ninguna; el humano decidió el 2026-12-29 que los desgloses van separados y, el 2026-12-30, lo que precisan los criterios

### Avisos para planificar el sprint 5

Vienen de la auditoría final del sprint 04 (2026-12-30). No son criterios nuevos.

- **Dudas resueltas:** el humano decidió el 2026-12-30 los detalles visibles que faltaban en HU-20 a HU-23. Están en sus criterios. El mismo día confirmó el orden de los identificadores de HU-23-C8 y que el sprint 5 es el `último sprint`.
- **Datos de ejemplo que dejarán de ser válidos:** el "Trabajo de ejemplo" de la spec (sección 7), que también usa `tests/utilidades.py`, crea una tarea sin completar dentro de una completada, y HU-20-C3 lo rechazará. CA-245, CA-246, CA-253 y CA-267 tendrán que declararse `Modificado`. Opción más sencilla según el `criticator`: cargar ese ejemplo desde un fichero, que HU-20-C7 permite.
- **Uso simultáneo:** el humano decidió el 2026-12-30 que haya una prueba con varias listas creadas a la vez (HU-22-C11). Además, HU-21 a HU-23 cambian varias tareas a la vez: la spec debe exigir un solo guardado dentro del cerrojo.
- **Contenido de `/docs`:** CA-195 tendrá que declararse `Modificado`, porque exige exactamente diez operaciones y HU-21 a HU-23 añaden tres. CA-197 también: enumera los textos de los 409 de `POST /tasks` y `PUT /tasks/{id}`, y la sección 5.9 de la spec exige que aparezcan todos. HU-20 añade "La tarea padre está completada" a los dos y "La tarea tiene descendientes sin completar" al `PUT`. Como CA-197 solo pide que la respuesta "contenga" los textos actuales, su prueba seguiría en verde sin comprobar los nuevos.
- **Es el `último sprint`:** hay que comprobar los cinco criterios de la rúbrica, el arranque con `fastapi dev` desde una copia limpia y el .zip (CA-77 a CA-84).

### HU-20 — Controlar el estado completado

Bloque 5, sprint 5 (propuesta 5.1).

Como usuario, quiero que una tarea solo pueda estar completada si lo están todas sus descendientes para poder fiarme de ese estado.

**Criterios**
- **HU-20-C1:** si todas las descendientes de una tarea están completadas, o no tiene ninguna, puedo completarla.
- **HU-20-C2:** si alguna descendiente, de cualquier nivel, no está completada, completar la tarea se rechaza (409) con el mensaje "La tarea tiene descendientes sin completar" y nada cambia.
- **HU-20-C3:** crear una subtarea sin completar dentro de una tarea completada se rechaza (409) con el mensaje "La tarea padre está completada", y no se guarda nada ni se gasta ningún identificador.
- **HU-20-C4:** mover una tarea sin completar dentro de una tarea completada se rechaza (409) con el mensaje "La tarea padre está completada" y nada cambia.
- **HU-20-C5:** reabrir una subtarea, es decir, pasarla de `completada` a otro estado, se rechaza (409) con el mensaje "La tarea padre está completada" si su padre está completado, y nada cambia.
- **HU-20-C6:** completar la última subtarea no completa a su padre.
- **HU-20-C7:** un fichero con tareas completadas que tienen descendientes sin completar, guardado antes de esta historia, se sigue cargando.
- **HU-20-C8:** la regla solo se comprueba al crear, mover, completar o reabrir. Si en esos datos anteriores la tarea 1 está completada y su subtarea 2 está pendiente, puedo cambiar el título de cualquiera de las dos sin tocar su estado ni su padre. También puedo pasar la 2 a `en progreso`, porque no es completarla ni reabrirla.
- **HU-20-C9:** al crear, mover o reabrir se mira solo el padre directo: en el caso de C8, puedo crear una subtarea pendiente dentro de la 2, aunque la 1 esté completada.
- **HU-20-C10:** si coinciden varios rechazos 409, se avisa del primero en este orden: ciclo, máximo de niveles y, al final, los de esta historia. Los dos mensajes nuevos nunca coinciden entre sí. Por ejemplo, si el padre está completado y en el nivel 10, crear dentro una subtarea pendiente avisa del máximo de niveles.
- **HU-20-C11:** puedo mover una tarea completada que tiene descendientes sin completar, algo que solo ocurre con datos anteriores a esta historia, también dentro de una tarea completada: al mover se miran solo la tarea movida y su nuevo padre.
- **HU-20-C12:** si una modificación cambia a la vez el padre y el estado, cuenta el resultado final, es decir, el nuevo padre y el nuevo estado. Por ejemplo, con la tarea 1 completada y la 3 pendiente y sin subtareas, puedo mover la 3 dentro de la 1 si en la misma modificación la completo. Si la 3 estaba completada y la muevo dentro de la 1 pasándola a `pendiente`, se rechaza como en C4.
- **HU-20-C13:** si modifico una tarea sin enviar el estado, vuelve a `pendiente`, su valor por defecto (HU-06-C7). Por eso, en una subtarea completada cuyo padre está completado cuenta como reabrirla: si envío el mismo `parent_id`, o el de otro padre completado, se rechaza (409) con el mensaje "La tarea padre está completada", aunque solo quisiera cambiar el título. Si tampoco envío `parent_id`, se acepta (200): pasa a ser principal (HU-12-C3) y queda `pendiente`, porque cuenta el resultado final (C12) y ya no tiene padre (P-30). El `README.md`, que escribe el humano, explicará los dos casos.

**Choca con:** nada; añade rechazos a crear y modificar solo cuando hay subtareas. C10 amplía por el final el orden de HU-12-C7 y de la sección 5.4 de la spec, sin cambiar lo anterior. Rúbrica, criterio 3: las tareas sin padre ni subtareas funcionan igual
**Datos ya guardados:** se cargan sin cambios aunque no cumplan la regla, que se aplica solo a los cambios nuevos
**Dudas:** ninguna; el humano decidió C8 y C9 el 2026-12-29 y, el 2026-12-30, los mensajes, C10 a C13, el paso a `en progreso` de C8 y el caso de C13 en el que tampoco se envía `parent_id` (P-30)

Depende de HU-11 y HU-12.

### HU-21 — Completar todo de una vez

Bloque 5, sprint 5 (propuesta 5.2).

Como usuario, quiero completar una tarea y todas sus descendientes de una vez para no tener que hacerlo una a una.

**Criterios**
- **HU-21-C1:** al completar todo (`POST /tasks/{id}/complete`), la tarea y todas sus descendientes, de cualquier nivel, quedan en estado `completada`. La respuesta (200) es el árbol de la tarea, igual que al consultarlo (`GET /tasks/{id}/tree`, HU-18).
- **HU-21-C2:** sus demás datos no cambian, y tampoco las otras tareas, incluido el padre.
- **HU-21-C3:** si no se puede guardar, se avisa con un error 500 y el mensaje "No se ha podido guardar la tarea", y no se completa ninguna.
- **HU-21-C4:** si la tarea no existe, se avisa de que no se ha encontrado (404).
- **HU-21-C5:** *retirado por el humano el 2026-12-29; el número no se reutiliza.* Rechazaba (409) completar la tarea si su padre estaba completado y ella no.
- **HU-21-C6:** si su padre está completado y ella no, algo que solo ocurre con datos anteriores a HU-20, se completa igual, con todas sus descendientes.
- **HU-21-C7:** si la tarea y todas sus descendientes ya estaban completadas, recibo igualmente el árbol (200) y nada cambia.

**Motivo de retirar C5:** es una decisión del humano (2026-12-29), ya recogida en la historia 5.2 de `docs/propuesta-subtareas.md`, no un olvido: completar la tarea corrige esos datos, y HU-20 ya permite hacerlo con una modificación normal.

**Choca con:** "Fuera de alcance" (sección 2 de la spec): "Modificar solo algunos datos de una tarea: la modificación sustituye la tarea entera (RN-09)". Esta operación cambia solo el estado. El humano la aprobó como excepción el 2026-12-29; RN-09 sigue igual para `PUT`
**Datos ya guardados:** no cambia el formato
**Dudas:** ninguna; el humano decidió el 2026-12-30 la respuesta de C1, el error de C3 y C7

Depende de HU-20.

### HU-22 — Crear varias subtareas a la vez

Bloque 5, sprint 5 (propuesta 5.3).

Como usuario, quiero crear varias subtareas de una vez para dividir un trabajo sin repetir la operación.

**Criterios**
- **HU-22-C1:** si envío una lista de tres tareas para la tarea 1 (`POST /tasks/{id}/subtasks`), se crean las tres como subtareas de la 1 (201), con identificadores consecutivos en el orden de la lista. Lo que envío es directamente la lista, por ejemplo `[{"title": "A"}, {"title": "B"}]`, y la respuesta es la lista de las tareas creadas, en el mismo orden.
- **HU-22-C2:** a cada una se le aplican los mismos valores por defecto y las mismas reglas que al crear una tarea (HU-01 y HU-04).
- **HU-22-C3:** si alguna no es válida, por ejemplo la segunda sin título, se rechaza toda la lista (422), no se crea ninguna y no se gasta ningún identificador. El error señala cada tarea incorrecta por su posición en la lista, contando desde 0: en el ejemplo, `loc` es `["body", 1, "title"]`.
- **HU-22-C4:** si el padre no existe, se avisa de que no se ha encontrado (404) y no se crea ninguna.
- **HU-22-C5:** si las subtareas quedan por debajo del nivel 10, se rechaza (409) con el mensaje "Se supera el máximo de 10 niveles" (P-15) y no se crea ninguna.
- **HU-22-C6:** si el padre está completado y alguna subtarea de la lista está sin completar, se rechaza (409) con el mensaje "La tarea padre está completada" y no se crea ninguna. Si todas están completadas, se crean.
- **HU-22-C7:** si no se puede guardar, se avisa con un error 500 y el mensaje "No se ha podido guardar la tarea", y no se crea ninguna.
- **HU-22-C8:** si la lista está vacía, se rechaza por no ser válida (422), con `loc` igual a `["body"]`.
- **HU-22-C9:** si una tarea de la lista lleva su propio `parent_id`, se ignora, como el `id` (HU-04-C7): el padre es siempre el de la ruta. También se ignora si no es válido, como `"abc"`: no se rechaza la lista por eso.
- **HU-22-C10:** si hay varios motivos de rechazo, se avisa del primero en este orden: datos no válidos (422), padre inexistente (404), máximo de niveles (409) y padre completado (409). Por ejemplo, si el padre no existe y la segunda tarea no tiene título, se rechaza por no ser válida (422).
- **HU-22-C11:** si se crean varias listas a la vez, se crean todas las tareas de todas ellas: no se pierde ninguna ni se repite ningún identificador.

**Choca con:** nada
**Datos ya guardados:** no cambia el formato
**Dudas:** ninguna; el humano decidió C6, C8 y C9 el 2026-12-29 (C6 precisa el rechazo "409 por padre completado" de la propuesta 5.3) y, el 2026-12-30, el formato de la lista y de la respuesta, los mensajes, cómo se señalan los errores, el `parent_id` no válido de C9, C10 y C11

Depende de HU-11 y HU-20.

### HU-23 — Duplicar una tarea

Bloque 5, sprint 5 (propuesta 5.4).

Como usuario, quiero duplicar una tarea con todas sus descendientes para repetir un trabajo parecido sin escribirlo de nuevo.

**Criterios**
- **HU-23-C1:** al duplicar una tarea (`POST /tasks/{id}/duplicate`), se crea una copia de ella y de todas sus descendientes (201), con identificadores nuevos y la misma estructura. La respuesta es el árbol de la copia, con la misma forma que en HU-18.
- **HU-23-C2:** todas las copias quedan en estado `pendiente`, sea cual sea el de las originales. Los demás datos se copian igual.
- **HU-23-C3:** la copia cuelga del mismo padre que la original; si la original es principal, la copia también (confirmado por el humano el 2026-12-29).
- **HU-23-C4:** las tareas originales no cambian.
- **HU-23-C5:** si no se puede guardar, se avisa con un error 500 y el mensaje "No se ha podido guardar la tarea", y no se crea ninguna copia.
- **HU-23-C6:** si la tarea no existe, se avisa de que no se ha encontrado (404) y no se crea nada.
- **HU-23-C7:** si el padre de la tarea está completado, se rechaza (409) con el mensaje "La tarea padre está completada" y no se crea nada.
- **HU-23-C8:** los identificadores nuevos se dan primero a la copia de la tarea y después nivel a nivel; dentro de cada nivel, en el orden de los identificadores de las originales. Por ejemplo, si la 2 y la 4 son subtareas de la 1, la 3 es subtarea de la 2 y el último identificador es el 4, las copias de la 1, la 2, la 4 y la 3 reciben el 5, el 6, el 7 y el 8.

**Choca con:** nada
**Datos ya guardados:** no cambia el formato
**Dudas:** ninguna; el humano decidió C3 el 2026-12-29 y, el 2026-12-30, la respuesta de C1, los mensajes de C5 y C7, y C8

Depende de HU-11 y HU-20.
