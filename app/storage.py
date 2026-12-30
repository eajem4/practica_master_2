"""Almacén de tareas: estado en memoria y guardado en un fichero JSON.

El estado se carga del fichero al arrancar la aplicación y cada cambio se
guarda en él antes de aplicarlo en memoria. También comprueba la jerarquía de
las tareas: padres que existen, sin ciclos y con un máximo de niveles.
"""

import json
from fractions import Fraction
from pathlib import Path
from threading import Lock
from typing import get_args

from pydantic import BaseModel, Field, ValidationError

from app.models import (
    Arbol,
    Estado,
    Grupo,
    GrupoPersona,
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
    en él.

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


def es_de(tarea, persona):
    if tarea.assigned_to is None or persona is None:
        return tarea.assigned_to == persona
    return normalizar(tarea.assigned_to) == normalizar(persona)


def listar(estado, prioridad, persona, solo_principales, texto):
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


def sumar_horas(lista):
    return float(sum(Fraction(str(tarea.effort_hours)) for tarea in lista))


def calcular_porcentaje(completadas, total):
    decimas = (2000 * completadas + total) // (2 * total)
    if completadas < total:
        decimas = min(decimas, 999)
    return decimas / 10


def calcular_progreso(id):
    with cerrojo:
        if id not in tareas:
            return None
        tarea = tareas[id]
        niveles = calcular_rama(id)[1:]
        descendientes = [tareas[d] for nivel in niveles for d in nivel]
    por_estado = {estado: 0 for estado in get_args(Estado)}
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


def construir_arbol(id):
    with cerrojo:
        if id not in tareas:
            return None
        niveles = calcular_rama(id)
        rama = [tareas[t] for nivel in niveles for t in sorted(nivel)]
    nodos = {tarea.id: Arbol(**tarea.model_dump()) for tarea in rama}
    for tarea in rama[1:]:
        nodos[tarea.parent_id].subtasks.append(nodos[tarea.id])
    return nodos[id]


def calcular_resumen():
    with cerrojo:
        lista = list(tareas.values())
    lista.sort(key=lambda tarea: tarea.id)
    por_estado = {estado: [] for estado in get_args(Estado)}
    por_persona = {}
    sin_asignar = []
    for tarea in lista:
        por_estado[tarea.status].append(tarea)
        if tarea.assigned_to is None:
            sin_asignar.append(tarea)
        else:
            persona = normalizar(tarea.assigned_to)
            por_persona.setdefault(persona, []).append(tarea)
    personas = [
        (grupo[0].assigned_to, grupo) for grupo in por_persona.values()
    ]
    personas.sort(key=lambda persona: clave_alfabetica(persona[0]))
    personas.append((None, sin_asignar))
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


def crear(datos: TaskCreate) -> Task:
    """Crea una tarea con el siguiente id y la guarda.

    Args:
        datos: Datos de la tarea, sin id.

    Returns:
        La tarea creada, con su id.

    Raises:
        ErrorPadre: Si el padre indicado no existe.
        ErrorNiveles: Si el padre ya está en el último nivel permitido.
        ErrorGuardado: Si no se puede guardar; la tarea no se crea.
    """
    global siguiente_id
    with cerrojo:
        if datos.parent_id is not None:
            if datos.parent_id not in tareas:
                raise ErrorPadre
            if len(calcular_linea(datos.parent_id)) >= NIVEL_MAXIMO:
                raise ErrorNiveles
        tarea = Task(id=siguiente_id, **datos.model_dump())
        # Primero el fichero: si falla el guardado, la memoria no cambia.
        guardar([*tareas.values(), tarea], ultimo_id=tarea.id)
        tareas[tarea.id] = tarea
        siguiente_id += 1
    return tarea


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
        tarea = Task(id=id, **datos.model_dump())
        nuevas = {**tareas, id: tarea}
        guardar(list(nuevas.values()), ultimo_id=siguiente_id - 1)
        tareas[id] = tarea
    return tarea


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
