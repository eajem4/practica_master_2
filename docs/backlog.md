# Backlog

Origen: `docs/PA01_entregable1.md` y las ideas del humano. El sprint 0 (esqueleto) no tiene historias.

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

Estados: Pendiente, En sprint NN, Terminada (sprint NN), Descartada.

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
- **HU-04-C4:** si un dato no es del tipo esperado, por ejemplo "muchas" o `true` como horas de esfuerzo, la tarea se rechaza. La única excepción son las horas escritas como texto (HU-04-C11). Un dato con valor `null` también se rechaza, salvo la persona asignada, que con `null` queda sin asignar.
- **HU-04-C5:** cuando una tarea se rechaza, la respuesta indica cada dato incorrecto, sin repetir el valor recibido (P-10), la lista de tareas queda como estaba y no se gasta ningún identificador.
- **HU-04-C6:** si el título está vacío o formado solo por espacios en blanco, incluidos tabuladores y saltos de línea, la tarea se rechaza. Los textos válidos se guardan como se envían, sin recortar espacios: el título `" A "` se guarda como `" A "`.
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
- **HU-05-C1:** si creo dos tareas y se reinicia la aplicación, las dos siguen en la lista con los mismos datos, incluidos los acentos. La lista sale en orden creciente de identificador aunque el fichero esté desordenado. Al cargar, un dato opcional que falte toma su valor por defecto, unas horas escritas como texto válido pasan a número y un dato que no sea de la tarea se ignora y desaparece del fichero la siguiente vez que se guarda. Arrancar y consultar no cambian el fichero.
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
