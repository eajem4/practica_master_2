"""Pruebas de los filtros `status`, `priority` y `root` de `GET /tasks`.

Los filtros por persona y por texto (HU-16) estan en
`test_filtros_texto.py`.
"""

import pytest

from tests.utilidades import (
    comprobar_filtros_incorrectos,
    comprobar_veo,
    crear_lista_de_ejemplo,
    filtrar,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")

TODAS = range(1, 9)
PRINCIPALES = (1, 3, 5, 6, 7, 8)


# --- un filtro


@pytest.mark.parametrize(
    ("estado", "ids"),
    [
        pytest.param("pendiente", (1, 2, 6, 7, 8), id="pendiente"),
        pytest.param("en progreso", (3,), id="en progreso"),
        pytest.param("en revisión", (4,), id="en revision"),
        pytest.param("completada", (5,), id="completada"),
    ],
)
def test_ca214_filtrar_por_estado(cliente, estado, ids):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("status", estado))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    ("prioridad", "ids"),
    [
        pytest.param("baja", (3,), id="baja"),
        pytest.param("media", (7,), id="media"),
        pytest.param("alta", (1, 2, 5, 6, 8), id="alta"),
        pytest.param("bloqueante", (4,), id="bloqueante"),
    ],
)
def test_ca215_filtrar_por_prioridad(cliente, prioridad, ids):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("priority", prioridad))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize("valor", ["true", "1", "yes", "y", "on", "t", "TRUE"])
def test_ca216_root_true_da_solo_las_principales(cliente, valor):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("root", valor))

    comprobar_veo(respuesta, creadas, *PRINCIPALES)


@pytest.mark.parametrize(
    "valor", ["false", "0", "no", "n", "off", "f", "FALSE"]
)
def test_ca217_root_false_no_filtra(cliente, valor):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("root", valor))

    comprobar_veo(respuesta, creadas, *TODAS)


# --- varios filtros, ninguno o desconocidos


def test_ca218_los_filtros_se_combinan(cliente):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(
        cliente,
        ("status", "pendiente"),
        ("priority", "alta"),
        ("root", "true"),
    )

    comprobar_veo(respuesta, creadas, 1, 6, 8)


def test_ca219_si_ninguna_cumple_da_lista_vacia(cliente):
    crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(
        cliente, ("status", "completada"), ("priority", "baja")
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == []


@pytest.mark.parametrize(
    ("filtros", "ids"),
    [
        pytest.param([("estado", "pendiente")], TODAS, id="solo"),
        pytest.param(
            [("estado", "pendiente"), ("status", "completada")],
            (5,),
            id="con status",
        ),
    ],
)
def test_ca222_un_parametro_que_no_existe_se_ignora(cliente, filtros, ids):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, *filtros)

    comprobar_veo(respuesta, creadas, *ids)


def test_ca226_sin_filtros_estan_todas(cliente):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = cliente.get("/tasks")

    comprobar_veo(respuesta, creadas, *TODAS)


def test_ca227_filtrar_no_cambia_el_fichero(cliente, ruta_db):
    crear_lista_de_ejemplo(cliente)
    contenido_previo = ruta_db.read_bytes()

    respuesta = filtrar(cliente, ("status", "pendiente"), ("root", "true"))

    assert respuesta.status_code == 200
    assert ruta_db.read_bytes() == contenido_previo


# --- valores no validos


@pytest.mark.parametrize(
    ("filtro", "valor"),
    [
        pytest.param("status", "cancelada", id="status inexistente"),
        pytest.param("status", "Pendiente", id="status en mayuscula"),
        pytest.param("status", "", id="status vacio"),
        pytest.param("priority", "urgente", id="priority inexistente"),
        pytest.param("priority", "Alta", id="priority en mayuscula"),
        pytest.param("priority", "", id="priority vacio"),
        pytest.param("root", "abc", id="root no booleano"),
        pytest.param("root", "", id="root vacio"),
    ],
)
def test_ca220_un_valor_no_valido_da_422(cliente, filtro, valor):
    crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, (filtro, valor))

    comprobar_filtros_incorrectos(respuesta, filtro)


def test_ca221_el_422_senala_todos_los_filtros_incorrectos(cliente):
    crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(
        cliente,
        ("status", "cancelada"),
        ("priority", "urgente"),
        ("root", "abc"),
    )

    comprobar_filtros_incorrectos(respuesta, "status", "priority", "root")


# --- filtros repetidos


@pytest.mark.parametrize(
    ("filtro", "primero", "ultimo", "ids"),
    [
        pytest.param("status", "pendiente", "completada", (5,), id="status"),
        pytest.param("priority", "alta", "baja", (3,), id="priority"),
        pytest.param("root", "true", "false", TODAS, id="root false"),
        pytest.param("root", "false", "true", PRINCIPALES, id="root true"),
    ],
)
def test_ca223_de_un_filtro_repetido_cuenta_el_ultimo(
    cliente, filtro, primero, ultimo, ids
):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, (filtro, primero), (filtro, ultimo))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    ("filtro", "primero", "ultimo", "ids"),
    [
        pytest.param("status", "cancelada", "completada", (5,), id="status"),
        pytest.param("priority", "urgente", "baja", (3,), id="priority"),
        pytest.param("root", "abc", "true", PRINCIPALES, id="root"),
    ],
)
def test_ca224_un_valor_no_valido_que_no_es_el_ultimo_no_cuenta(
    cliente, filtro, primero, ultimo, ids
):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, (filtro, primero), (filtro, ultimo))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    ("filtro", "primero", "ultimo"),
    [
        ("status", "completada", "cancelada"),
        ("priority", "baja", "urgente"),
        ("root", "true", "abc"),
    ],
    ids=["status", "priority", "root"],
)
def test_ca225_si_el_ultimo_no_es_valido_da_422(
    cliente, filtro, primero, ultimo
):
    crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, (filtro, primero), (filtro, ultimo))

    comprobar_filtros_incorrectos(respuesta, filtro)
