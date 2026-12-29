# Entregable 1. Proyecto módulo 2

## Contexto del proyecto

A lo largo de este programa vas a construir un proyecto completo que irá creciendo módulo a módulo. El dominio del proyecto es un gestor inteligente de tareas: una aplicación web donde los usuarios pueden crear, consultar, modificar y eliminar tareas de trabajo. En cada entregable añadirás nuevas capacidades al mismo código, de modo que al final del programa tendrás una aplicación con IA (inteligencia artificial) integrada, base de datos, agentes y despliegue en contenedores.

En este primer entregable el objetivo es crear la base del proyecto: una aplicación web con FastAPI que exponga una API REST para gestionar tareas. 

## Objetivos 

Crear un proyecto Python con FastAPI correctamente estructurado en múltiples archivos.

Definir modelos de datos con Pydantic para validación de entrada y salida.

Implementar *endpoints* CRUD (crear, leer, actualizar, eliminar) para tareas.

Almacenar los datos de forma provisional en un fichero JSON.

Familiarizarse con el uso de asistentes de IA (Claude Code) para generar y revisar código.

## Pautas de elaboración

Crea un proyecto FastAPI organizado en varios archivos. Se recomienda la siguiente estructura mínima:

- `main.py`: punto de entrada de la aplicación, donde se registra el *router*.

- `models.py`: modelos Pydantic que representan las tareas.

- `router.py` o `routes.py`: definición de los *endpoints*.

- `storage.py` o `repository.py`: lógica de almacenamiento (JSON).

El modelo de tarea debe incluir al menos los siguientes campos:

- `id`: identificador único (entero autoincremental o UUID).

- `title`: título breve de la tarea (obligatorio).

- `description`: texto largo que describe la tarea (puede estar vacío inicialmente).

- `priority`: prioridad de la tarea (baja, media, alta, bloqueante).

- `effort_hours`: número decimal con las horas estimadas.

- `status`: estado de la tarea (pendiente, en progreso, en revisión, completada).

- `assigned_to`: nombre de la persona asignada (cadena de texto).

Implementa los siguientes *endpoints* REST:

- POST /tasks: crear una nueva tarea.

- GET /tasks: listar todas las tareas.

- GET /tasks/{id}: obtener una tarea por su identificador.

- PUT /tasks/{id}: actualizar una tarea existente.

- DELETE /tasks/{id}: eliminar una tarea.

## Extensión y formato 

Entrega un archivo comprimido (.zip) que contenga la carpeta del proyecto con todos los archivos Python necesarios para ejecutarlo, un fichero `requirements.txt` con las dependencias y un breve `README.md` con instrucciones de instalación y ejecución.

## Criterios de evaluación

Especifica los criterios con los que medir los resultados obtenidos por el estudiante con la herramienta de la rúbrica.


| Proyecto módulo 2 | Descripción | Puntuación máxima(puntos) | Peso% |
| :---: | :---: | :---: | :---: |
| Criterio 1. Estructura del proyecto FastAPI | El proyecto está dividido en al menos tres archivos *(main, models y router/storage),* tiene requirements.txt y un README con instrucciones de ejecución. | 2 | 20% |
| Criterio 2. Modelo Task con Pydantic | Existe un modelo Task con los campos id, title, description, priority, effort_hours, status y assigned_to. Validan tipos y rechazan valores fuera de los enums priority y status. | 2 | 20% |
| Criterio 3. *Endpoints* CRUD funcionando | Los cinco *endpoints* (POST, GET lista, GET por id, PUT, DELETE) funcionan con códigos HTTP correctos (201 al crear, 200 al obtener, 204 al borrar y 404 cuando el id no existe). | 2 | 20% |
| Criterio 4. Persistencia de datos | Los datos se guardan en memoria o en un fichero JSON, y se recuperan al hacer GET tras un POST en la misma sesión. | 2 | 20% |
| Criterio 5. Arranque y documentación de uso de IA | El proyecto arranca con fastapi dev sin errores y el README documenta qué asistente de IA se ha utilizado y dos o tres *prompts* representativos. | 2 | 20% |
| Total |  | **10** | **100 %** |

