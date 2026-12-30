"""Almacén de tareas: estado en memoria y guardado en un fichero JSON.

El estado se carga del fichero al arrancar la aplicación y cada cambio se
guarda en él antes de aplicarlo en memoria. También comprueba la jerarquía de
las tareas (padres que existen, sin ciclos y con un máximo de niveles) y, al
crear, modificar y duplicar, que ninguna quede sin completar dentro de una
completada. Las operaciones que cambian varias tareas a la vez guardan una sola
vez: se aplican enteras o no cambia nada. Las consultas (filtros, progreso,
árbol y resumen) solo leen el estado en memoria.
"""

import json
from collections.abc import Iterable
from fractions import Fraction
from pathlib import Path
from threading import Lock
from typing import get_args

from pydantic import BaseModel, Field, ValidationError

from app.models import (
    Arbol,
    DatosTarea,
    Estado,
    Grupo,
    GrupoPersona,
    Prioridad,
    Progreso,
    Resumen,
    Task,
    TaskCreate,
    recortar_persona,
)
from app.textos import clave_alfabetica, normalizar

RUTA_DB: Path = Path("db/tareas.json")
NIVEL_MAXIMO: int = 10

tareas: dict[int, Task] = {}
siguiente_id: int = 1
cerrojo: Lock = Lock()


class ErrorGuardado(Exception):
    """No se han podido guardar las tareas en el fichero de datos."""


class ErrorCarga(Exception):
    """No se han podido cargar las tareas del fichero de datos."""


class ErrorPadre(Exception):
    """El padre indicado no existe."""


class ErrorNiveles(Exception):
    """El cambio supera el máximo de niveles permitido."""


class ErrorCiclo(Exception):
    """El nuevo padre es la propia tarea o una descendiente."""


class ErrorSubtareas(Exception):
    """La tarea tiene subtareas y no se ha pedido la cascada."""


class ErrorSinCompletar(Exception):
    """La tarea tiene descendientes sin completar."""


class ErrorPadreCompletado(Exception):
    """La tarea quedaría sin completar dentro de un padre completado."""


class FicheroDatos(BaseModel):
    """Contenido del fichero de datos.

    `ultimo_id` es opcional porque los ficheros del sprint 1 no lo tienen.
    """

    ultimo_id: int = Field(
        default=0,
        ge=0,
        strict=True,
        description="Último identificador asignado.",
    )
    tareas: list[Task] = Field(description="Todas las tareas guardadas.")


def reset() -> None:
    """Vacía las tareas en memoria y reinicia el siguiente id a 1.

    No lee ni modifica el fichero de datos.
    """
    global siguiente_id
    tareas.clear()
    siguiente_id = 1


def comprobar_padres(padres: dict[int, int | None]) -> None:
    """Comprueba que existen los padres de todas las tareas.

    Args:
        padres: Id del padre de cada tarea; `None` si es principal.

    Raises:
        ValueError: Si el padre de alguna tarea no existe.
    """
    for id, padre in padres.items():
        if padre is not None and padre not in padres:
            raise ValueError(
                f"parent_id: la tarea {id} tiene un padre que no existe"
            )


def comprobar_ciclos(padres: dict[int, int | None]) -> None:
    """Comprueba que ninguna tarea es descendiente de sí misma.

    Debe llamarse después de `comprobar_padres`: da por hecho que todos los
    padres existen.

    Args:
        padres: Id del padre de cada tarea; `None` si es principal.

    Raises:
        ValueError: Si hay un ciclo; nombra una tarea que está dentro de él.
    """
    revisadas: set[int] = set()
    for id in padres:
        recorrido: set[int] = set()
        actual: int | None = id
        while actual is not None and actual not in revisadas:
            if actual in recorrido:
                raise ValueError(
                    f"parent_id: la tarea {actual} forma parte de un ciclo"
                )
            recorrido.add(actual)
            actual = padres[actual]
        revisadas |= recorrido


def comprobar_niveles(padres: dict[int, int | None]) -> None:
    """Comprueba que ninguna tarea pasa de `NIVEL_MAXIMO`.

    Debe llamarse después de `comprobar_padres` y `comprobar_ciclos`: da por
    hecho que todos los padres existen y que no hay ciclos.

    Args:
        padres: Id del padre de cada tarea; `None` si es principal.

    Raises:
        ValueError: Si alguna tarea supera el máximo de niveles.
    """
    for id in padres:
        nivel = 0
        actual: int | None = id
        while actual is not None:
            nivel += 1
            if nivel > NIVEL_MAXIMO:
                raise ValueError(
                    f"parent_id: la tarea {id} supera el máximo de "
                    f"{NIVEL_MAXIMO} niveles"
                )
            actual = padres[actual]


def leer_fichero() -> FicheroDatos:
    """Lee y valida el contenido de `RUTA_DB`.

    Returns:
        Los datos del fichero, o unos datos sin tareas si no existe.

    Raises:
        OSError: Si el fichero existe pero no se puede leer.
        ValueError: Si no es JSON en UTF-8, no cumple el formato, repite
            algún id o su jerarquía no es válida: un padre que no existe, un
            ciclo o demasiados niveles.
    """
    try:
        texto = RUTA_DB.read_text(encoding="utf-8")
    except FileNotFoundError:
        return FicheroDatos(tareas=[])
    datos = FicheroDatos.model_validate(json.loads(texto))
    ids = [tarea.id for tarea in datos.tareas]
    if len(set(ids)) < len(ids):
        raise ValueError("hay varias tareas con el mismo id")
    padres = {tarea.id: tarea.parent_id for tarea in datos.tareas}
    comprobar_padres(padres)
    comprobar_ciclos(padres)
    comprobar_niveles(padres)
    return datos


def explicar(error: Exception) -> str:
    """Resume en una línea por qué no se ha podido cargar el fichero.

    Args:
        error: Error producido al leer o validar el fichero.

    Returns:
        El motivo, que nunca está vacío. Si es un error de validación,
        nombra cada campo incorrecto.
    """
    if isinstance(error, ValidationError):
        return "; ".join(
            f"{'.'.join(map(str, e['loc'])) or 'contenido'}: {e['msg']}"
            for e in error.errors()
        )
    return str(error) or type(error).__name__


def cargar() -> None:
    """Sustituye el estado en memoria por el del fichero `RUTA_DB`.

    Si el fichero no existe, deja el estado vacío y no lo crea. Nunca escribe
    en él: los nombres de persona con espacios alrededor solo se corrigen en
    memoria, y el fichero se actualiza con el siguiente cambio.

    Raises:
        ErrorCarga: Si el fichero no se puede leer o su contenido no es
            válido; el estado en memoria no cambia.
    """
    global siguiente_id
    with cerrojo:
        try:
            datos = leer_fichero()
        except Exception as error:
            raise ErrorCarga(
                f"No se ha podido cargar {RUTA_DB}: {explicar(error)}"
            ) from error
        tareas.clear()
        for tarea in sorted(datos.tareas, key=lambda tarea: tarea.id):
            tareas[tarea.id] = tarea
        siguiente_id = max([datos.ultimo_id, *tareas]) + 1


def guardar(lista: list[Task], ultimo_id: int) -> None:
    """Escribe las tareas y el último id en `RUTA_DB`.

    Sustituye su contenido. Escribe antes en un fichero auxiliar de la misma
    carpeta: si algo falla, `RUTA_DB` queda como estaba y el auxiliar se borra.

    Args:
        lista: Todas las tareas que debe contener el fichero.
        ultimo_id: Último identificador asignado, aunque su tarea ya no exista.

    Raises:
        ErrorGuardado: Si el guardado falla, sea cual sea la causa.
    """
    auxiliar = RUTA_DB.with_name(f"{RUTA_DB.name}.tmp")
    try:
        contenido = {
            "ultimo_id": ultimo_id,
            "tareas": [tarea.model_dump() for tarea in lista],
        }
        texto = json.dumps(contenido, ensure_ascii=False, indent=2)
        try:
            auxiliar.write_text(texto, encoding="utf-8")
            auxiliar.replace(RUTA_DB)
        finally:
            # Tras un guardado correcto ya no existe: se ha renombrado.
            auxiliar.unlink(missing_ok=True)
    except Exception as error:
        raise ErrorGuardado from error


def calcular_linea(id: int) -> list[int]:
    """Calcula los ids que van de una tarea a su tarea principal.

    Debe llamarse con el cerrojo ya tomado. Da por hecho que la tarea existe
    y que no hay ciclos.

    Args:
        id: Identificador de la tarea.

    Returns:
        El id de la tarea, el de su padre y así hasta la principal. Su
        longitud es el nivel de la tarea.
    """
    linea: list[int] = []
    actual: int | None = id
    while actual is not None:
        linea.append(actual)
        actual = tareas[actual].parent_id
    return linea


def calcular_rama(id: int) -> list[set[int]]:
    """Calcula los ids de una tarea y sus descendientes, por niveles.

    Debe llamarse con el cerrojo ya tomado. Da por hecho que no hay ciclos.

    Args:
        id: Identificador de la tarea.

    Returns:
        Un conjunto de ids por nivel: primero el de la propia tarea, después
        el de sus subtareas y así sucesivamente.
    """
    niveles: list[set[int]] = []
    nivel = {id}
    while nivel:
        niveles.append(nivel)
        nivel = {t.id for t in tareas.values() if t.parent_id in nivel}
    return niveles


def es_de(tarea: Task, persona: str | None) -> bool:
    """Indica si una tarea es de una persona.

    Args:
        tarea: Tarea que se comprueba.
        persona: Nombre sin espacios alrededor, o `None` para comprobar si la
            tarea está sin asignar.

    Returns:
        `True` si es de esa persona, sin distinguir mayúsculas ni marcas.
    """
    if tarea.assigned_to is None or persona is None:
        return tarea.assigned_to == persona
    return normalizar(tarea.assigned_to) == normalizar(persona)


def listar(
    estado: Estado | None,
    prioridad: Prioridad | None,
    persona: str | None,
    solo_principales: bool,
    texto: str | None,
) -> list[Task]:
    """Busca las tareas que cumplen todos los filtros.

    Args:
        estado: Estado que deben tener; `None` para no filtrar.
        prioridad: Prioridad que deben tener; `None` para no filtrar.
        persona: Nombre completo de la persona asignada; en blanco, las
            tareas sin asignar; `None` para no filtrar.
        solo_principales: Si se descartan las subtareas.
        texto: Texto que debe contener el título; vacío o `None` para no
            filtrar.

    Returns:
        Las tareas en orden creciente de id; una lista vacía si no hay
        ninguna.
    """
    filtra_persona = persona is not None
    persona = recortar_persona(persona or "")
    texto = normalizar(texto or "")
    with cerrojo:
        return [
            tarea
            for tarea in tareas.values()
            if (estado is None or tarea.status == estado)
            and (prioridad is None or tarea.priority == prioridad)
            and (not filtra_persona or es_de(tarea, persona))
            and (not solo_principales or tarea.parent_id is None)
            and texto in normalizar(tarea.title)
        ]


def listar_subtareas(id: int) -> list[Task] | None:
    """Busca las subtareas directas de una tarea.

    Args:
        id: Identificador de la tarea.

    Returns:
        Las subtareas en orden creciente de id, o `None` si ninguna tarea
        tiene ese id.
    """
    with cerrojo:
        if id not in tareas:
            return None
        return [tarea for tarea in tareas.values() if tarea.parent_id == id]


def listar_ruta(id: int) -> list[Task] | None:
    """Busca las tareas de las que cuelga una tarea.

    Args:
        id: Identificador de la tarea.

    Returns:
        Las tareas desde la principal hasta el padre, sin la propia tarea, o
        `None` si ninguna tarea tiene ese id.
    """
    with cerrojo:
        if id not in tareas:
            return None
        ascendentes = calcular_linea(id)[1:]
        return [tareas[ascendente] for ascendente in reversed(ascendentes)]


def sumar_horas(lista: Iterable[Task]) -> float:
    """Suma las horas de unas tareas de forma exacta en decimal.

    Usa fracciones porque con `float` 0.1 y 0.2 no suman 0.3.

    Args:
        lista: Tareas cuyas horas se suman.

    Returns:
        La suma de las horas; 0 si no hay tareas.
    """
    return float(sum(Fraction(str(tarea.effort_hours)) for tarea in lista))


def calcular_porcentaje(completadas: int, total: int) -> float:
    """Calcula un porcentaje con un decimal y los empates hacia arriba.

    Opera con enteros, en décimas, para que el redondeo sea exacto.

    Args:
        completadas: Número de tareas completadas.
        total: Número total de tareas, mayor que 0.

    Returns:
        El porcentaje, de 0 a 100. Si falta alguna por completar, el máximo
        es 99.9.
    """
    decimas = (2000 * completadas + total) // (2 * total)
    if completadas < total:
        decimas = min(decimas, 999)
    return decimas / 10


def calcular_progreso(id: int) -> Progreso | None:
    """Calcula el progreso de una tarea a partir de sus descendientes.

    El recuento no incluye a la propia tarea; las horas, sí.

    Args:
        id: Identificador de la tarea.

    Returns:
        El progreso, o `None` si ninguna tarea tiene ese id.
    """
    with cerrojo:
        if id not in tareas:
            return None
        tarea = tareas[id]
        niveles = calcular_rama(id)[1:]
        descendientes = [tareas[d] for nivel in niveles for d in nivel]
    por_estado: dict[Estado, int] = {
        estado: 0 for estado in get_args(Estado)
    }
    for descendiente in descendientes:
        por_estado[descendiente.status] += 1
    if descendientes:
        porcentaje = calcular_porcentaje(
            por_estado["completada"], len(descendientes)
        )
    else:
        porcentaje = 100 if tarea.status == "completada" else 0
    rama = [tarea, *descendientes]
    return Progreso(
        total_descendants=len(descendientes),
        descendants_by_status=por_estado,
        completed_percentage=porcentaje,
        total_hours=sumar_horas(rama),
        pending_hours=sumar_horas(
            t for t in rama if t.status != "completada"
        ),
    )


def montar_arbol(id: int) -> Arbol:
    """Monta el árbol que empieza en una tarea.

    Debe llamarse con el cerrojo ya tomado. Da por hecho que la tarea existe
    y que no hay ciclos.

    Args:
        id: Identificador de la tarea.

    Returns:
        La tarea con todas sus descendientes, cada una dentro de su padre y
        en orden creciente de id.
    """
    niveles = calcular_rama(id)
    rama = [tareas[t] for nivel in niveles for t in sorted(nivel)]
    # La clave admite None solo por el tipo de parent_id: en rama[1:] todas
    # las tareas tienen padre.
    nodos: dict[int | None, Arbol] = {
        tarea.id: Arbol(**tarea.model_dump()) for tarea in rama
    }
    for tarea in rama[1:]:
        nodos[tarea.parent_id].subtasks.append(nodos[tarea.id])
    return nodos[id]


def construir_arbol(id: int) -> Arbol | None:
    """Construye el árbol que empieza en una tarea.

    Args:
        id: Identificador de la tarea.

    Returns:
        La tarea con todas sus descendientes, cada una dentro de su padre y
        en orden creciente de id, o `None` si ninguna tarea tiene ese id.
    """
    with cerrojo:
        if id not in tareas:
            return None
        return montar_arbol(id)


def calcular_resumen() -> Resumen:
    """Calcula las tareas y las horas de cada estado y de cada persona.

    Returns:
        El resumen, con los cuatro estados, las personas en orden alfabético
        y, al final, el grupo de las tareas sin asignar.
    """
    with cerrojo:
        lista = list(tareas.values())
    # Cada persona se muestra con el nombre de su tarea de id más bajo.
    lista.sort(key=lambda tarea: tarea.id)
    por_estado: dict[Estado, list[Task]] = {
        estado: [] for estado in get_args(Estado)
    }
    por_persona: dict[str, tuple[str, list[Task]]] = {}
    sin_asignar: list[Task] = []
    for tarea in lista:
        por_estado[tarea.status].append(tarea)
        if tarea.assigned_to is None:
            sin_asignar.append(tarea)
        else:
            _, grupo = por_persona.setdefault(
                normalizar(tarea.assigned_to), (tarea.assigned_to, [])
            )
            grupo.append(tarea)
    ordenadas = sorted(
        por_persona.values(), key=lambda persona: clave_alfabetica(persona[0])
    )
    personas: list[tuple[str | None, list[Task]]] = [
        *ordenadas,
        (None, sin_asignar),
    ]
    return Resumen(
        by_status={
            estado: Grupo(tasks=len(grupo), hours=sumar_horas(grupo))
            for estado, grupo in por_estado.items()
        },
        by_person=[
            GrupoPersona(
                assigned_to=nombre,
                tasks=len(grupo),
                hours=sumar_horas(grupo),
            )
            for nombre, grupo in personas
        ],
    )


def comprobar_estado_padre(id_padre: int | None, estado: Estado) -> None:
    """Comprueba que una tarea puede tener un estado dentro de su padre.

    Debe llamarse con el cerrojo ya tomado. Da por hecho que el padre existe.
    Solo mira el padre directo, no las demás tareas de la ruta.

    Args:
        id_padre: Id del padre de la tarea; `None` si es principal.
        estado: Estado con el que queda la tarea.

    Raises:
        ErrorPadreCompletado: Si el padre está completado y la tarea, no.
    """
    if id_padre is None or estado == "completada":
        return
    if tareas[id_padre].status == "completada":
        raise ErrorPadreCompletado


def comprobar_estado_descendientes(id: int) -> None:
    """Comprueba que todas las descendientes de una tarea están completadas.

    Debe llamarse con el cerrojo ya tomado. Da por hecho que no hay ciclos.

    Args:
        id: Identificador de la tarea.

    Raises:
        ErrorSinCompletar: Si alguna descendiente está sin completar.
    """
    for nivel in calcular_rama(id)[1:]:
        if any(tareas[d].status != "completada" for d in nivel):
            raise ErrorSinCompletar


def crear(datos: TaskCreate) -> Task:
    """Crea una tarea con el siguiente id y la guarda.

    Args:
        datos: Datos de la tarea, sin id.

    Returns:
        La tarea creada, con su id.

    Raises:
        ErrorPadre: Si el padre indicado no existe.
        ErrorNiveles: Si el padre ya está en el último nivel permitido.
        ErrorPadreCompletado: Si el padre está completado y la tarea, no.
        ErrorGuardado: Si no se puede guardar; la tarea no se crea.
    """
    global siguiente_id
    with cerrojo:
        if datos.parent_id is not None:
            if datos.parent_id not in tareas:
                raise ErrorPadre
            if len(calcular_linea(datos.parent_id)) >= NIVEL_MAXIMO:
                raise ErrorNiveles
        comprobar_estado_padre(datos.parent_id, datos.status)
        tarea = Task(id=siguiente_id, **datos.model_dump())
        # Primero el fichero: si falla el guardado, la memoria no cambia.
        guardar([*tareas.values(), tarea], ultimo_id=tarea.id)
        tareas[tarea.id] = tarea
        siguiente_id += 1
    return tarea


def crear_subtareas(id: int, lista: list[DatosTarea]) -> list[Task] | None:
    """Crea varias subtareas de una tarea y las guarda a la vez.

    Se crean todas o ninguna, con ids consecutivos en el orden de la lista.

    Args:
        id: Identificador del padre de todas ellas.
        lista: Datos de cada subtarea; debe tener una como mínimo.

    Returns:
        Las tareas creadas, en el orden de la lista, o `None` si ninguna
        tarea tiene el id del padre.

    Raises:
        ErrorNiveles: Si el padre ya está en el último nivel permitido.
        ErrorPadreCompletado: Si el padre está completado y alguna tarea de
            la lista, no.
        ErrorGuardado: Si no se puede guardar; no se crea ninguna.
    """
    global siguiente_id
    with cerrojo:
        if id not in tareas:
            return None
        if len(calcular_linea(id)) >= NIVEL_MAXIMO:
            raise ErrorNiveles
        for datos in lista:
            comprobar_estado_padre(id, datos.status)
        nuevas = {
            nuevo_id: Task(id=nuevo_id, parent_id=id, **datos.model_dump())
            for nuevo_id, datos in enumerate(lista, start=siguiente_id)
        }
        # Un solo guardado, y antes que la memoria: o todas o ninguna.
        guardar([*tareas.values(), *nuevas.values()], ultimo_id=max(nuevas))
        tareas.update(nuevas)
        siguiente_id += len(nuevas)
    return list(nuevas.values())


def modificar(id: int, datos: TaskCreate) -> Task | None:
    """Sustituye todos los datos de una tarea, salvo su id.

    Args:
        id: Identificador de la tarea.
        datos: Datos nuevos; los opcionales no enviados llevan su valor por
            defecto.

    Returns:
        La tarea modificada, o `None` si ninguna tiene ese id.

    Raises:
        ErrorPadre: Si el padre indicado no existe, aunque tampoco exista la
            tarea.
        ErrorCiclo: Si el padre es la propia tarea o una descendiente.
        ErrorNiveles: Si la tarea o alguna descendiente pasa del último nivel
            permitido.
        ErrorSinCompletar: Si la tarea se completa y alguna descendiente está
            sin completar.
        ErrorPadreCompletado: Si la tarea se mueve o se reabre y queda sin
            completar dentro de un padre completado.
        ErrorGuardado: Si no se puede guardar; la tarea no cambia.
    """
    with cerrojo:
        if datos.parent_id is not None and datos.parent_id not in tareas:
            raise ErrorPadre
        if id not in tareas:
            return None
        if datos.parent_id is not None:
            linea = calcular_linea(datos.parent_id)
            if id in linea:
                raise ErrorCiclo
            if len(linea) + len(calcular_rama(id)) > NIVEL_MAXIMO:
                raise ErrorNiveles
        previa = tareas[id]
        if datos.status == "completada" and previa.status != "completada":
            comprobar_estado_descendientes(id)
        if (
            datos.parent_id != previa.parent_id
            or previa.status == "completada"
        ):
            comprobar_estado_padre(datos.parent_id, datos.status)
        tarea = Task(id=id, **datos.model_dump())
        nuevas = {**tareas, id: tarea}
        guardar(list(nuevas.values()), ultimo_id=siguiente_id - 1)
        tareas[id] = tarea
    return tarea


def completar(id: int) -> Arbol | None:
    """Completa una tarea y todas sus descendientes, y las guarda a la vez.

    Solo cambia el estado. Si ya estaban todas completadas, no escribe en el
    fichero.

    Args:
        id: Identificador de la tarea.

    Returns:
        El árbol de la tarea, ya completado, o `None` si ninguna tarea tiene
        ese id.

    Raises:
        ErrorGuardado: Si no se puede guardar; no cambia ninguna tarea.
    """
    with cerrojo:
        if id not in tareas:
            return None
        # Son copias: si falla el guardado, las de la memoria no cambian.
        completadas = {
            t: tareas[t].model_copy(update={"status": "completada"})
            for nivel in calcular_rama(id)
            for t in nivel
            if tareas[t].status != "completada"
        }
        if completadas:
            nuevas = {**tareas, **completadas}
            guardar(list(nuevas.values()), ultimo_id=siguiente_id - 1)
            tareas.update(completadas)
        # Aún con el cerrojo: si no, otra petición podría eliminar la tarea.
        return montar_arbol(id)


def duplicar(id: int) -> Arbol | None:
    """Duplica una tarea con todas sus descendientes y guarda las copias.

    Las copias quedan pendientes y conservan los demás datos y la estructura.
    La de la tarea cuelga del mismo padre que la original. Los ids se asignan
    nivel a nivel y, en cada nivel, en el orden de los ids de las originales.

    Args:
        id: Identificador de la tarea original.

    Returns:
        El árbol de la copia, o `None` si ninguna tarea tiene ese id.

    Raises:
        ErrorPadreCompletado: Si el padre de la tarea está completado.
        ErrorGuardado: Si no se puede guardar; no se crea ninguna copia.
    """
    global siguiente_id
    with cerrojo:
        if id not in tareas:
            return None
        comprobar_estado_padre(tareas[id].parent_id, "pendiente")
        rama = [t for nivel in calcular_rama(id) for t in sorted(nivel)]
        # La clave admite None porque se busca por parent_id.
        ids: dict[int | None, int] = {
            t: nuevo_id for nuevo_id, t in enumerate(rama, start=siguiente_id)
        }
        copias: dict[int, Task] = {}
        for t in rama:
            id_padre = tareas[t].parent_id
            cambios: dict[str, object] = {
                "id": ids[t],
                "status": "pendiente",
                # El padre de la primera no se copia: conserva el suyo.
                "parent_id": ids.get(id_padre, id_padre),
            }
            copias[ids[t]] = tareas[t].model_copy(update=cambios)
        guardar([*tareas.values(), *copias.values()], ultimo_id=max(copias))
        tareas.update(copias)
        siguiente_id += len(copias)
        # Aún con el cerrojo, como en `completar`.
        return montar_arbol(ids[id])


def eliminar(id: int, cascada: bool = False) -> bool:
    """Elimina una tarea de forma definitiva; su id no se reutiliza.

    Args:
        id: Identificador de la tarea.
        cascada: Si es `True`, elimina también todas sus descendientes.

    Returns:
        `True` si se ha eliminado, o `False` si ninguna tiene ese id.

    Raises:
        ErrorSubtareas: Si la tarea tiene subtareas y no se pide la cascada;
            no se elimina nada.
        ErrorGuardado: Si no se puede guardar; no se elimina nada.
    """
    with cerrojo:
        if id not in tareas:
            return False
        niveles = calcular_rama(id)
        if len(niveles) > 1 and not cascada:
            raise ErrorSubtareas
        rama: set[int] = set().union(*niveles)
        restantes = [t for t in tareas.values() if t.id not in rama]
        guardar(restantes, ultimo_id=siguiente_id - 1)
        for eliminada in rama:
            del tareas[eliminada]
    return True
