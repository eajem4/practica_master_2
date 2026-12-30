"""Pruebas de los filtros `assigned_to` y `q` de `GET /tasks` (HU-16).

Los caracteres descompuestos (letra y marca por separado) se escriben con
escapes, para que ningun editor los convierta en uno solo.
"""

import pytest

from tests.utilidades import (
    comprobar_veo,
    crear_lista_de_ejemplo,
    crear_tarea,
    crear_tareas_de,
    filtrar,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")

TODAS = range(1, 9)
DE_ANA = (1, 2, 5, 7, 8)
CON_INFORME = (1, 2, 5, 6, 7)


def crear_con_titulos(cliente, *titulos):
    """Crea una tarea con cada titulo, en ese orden."""
    return [crear_tarea(cliente, {"title": titulo}) for titulo in titulos]


# --- persona


def test_ca228_filtrar_por_persona_compara_el_nombre_completo(cliente):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("assigned_to", "Ana"))

    comprobar_veo(respuesta, creadas, *DE_ANA)


@pytest.mark.parametrize(
    "persona",
    [
        pytest.param("jose", id="minusculas"),
        pytest.param("JOSÉ", id="mayusculas con acento"),
        pytest.param("Jose\u0301", id="acento combinable"),
    ],
)
def test_ca229_no_se_distinguen_mayusculas_ni_acentos(cliente, persona):
    creadas = crear_tareas_de(cliente, "José", "Jose", "JOSE", "José Luis")

    respuesta = filtrar(cliente, ("assigned_to", persona))

    comprobar_veo(respuesta, creadas, 1, 2, 3)
    assert [tarea["assigned_to"] for tarea in respuesta.json()] == [
        "José",
        "Jose",
        "JOSE",
    ]


@pytest.mark.parametrize(
    ("persona", "ids"),
    [
        pytest.param("Pena", (2,), id="con n"),
        pytest.param("peña", (1, 3, 4), id="con enie"),
        pytest.param("Pen\u0303a", (1, 3, 4), id="con tilde combinable"),
    ],
)
def test_ca230_la_enie_es_distinta_de_la_n(cliente, persona, ids):
    creadas = crear_tareas_de(cliente, "Peña", "Pena", "PEÑA", "Pen\u0303a")

    respuesta = filtrar(cliente, ("assigned_to", persona))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    ("persona", "ids"),
    [
        pytest.param("Conceicao", (1, 2), id="sin marcas"),
        pytest.param("conceição", (1, 2), id="con cedilla y tilde"),
        pytest.param("aguero", (3, 4), id="sin dieresis"),
        pytest.param("AGÜERO", (3, 4), id="con dieresis"),
    ],
)
def test_ca231_no_se_distinguen_las_demas_marcas(cliente, persona, ids):
    creadas = crear_tareas_de(
        cliente, "Conceição", "Conceicao", "Agüero", "Aguero"
    )

    respuesta = filtrar(cliente, ("assigned_to", persona))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    "persona",
    [
        pytest.param("Ana ", id="detras"),
        pytest.param(" Ana", id="delante"),
        pytest.param("\tAna\n", id="tabulador y salto"),
    ],
)
def test_ca232_los_espacios_de_alrededor_no_cuentan(cliente, persona):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("assigned_to", persona))

    comprobar_veo(respuesta, creadas, *DE_ANA)


@pytest.mark.parametrize(
    ("persona", "ids"),
    [
        pytest.param("jose luis", (1,), id="un espacio"),
        pytest.param("JoséLuis", (), id="sin espacio"),
        pytest.param("José  Luis", (), id="dos espacios"),
    ],
)
def test_ca233_los_espacios_interiores_cuentan(cliente, persona, ids):
    creadas = crear_tareas_de(cliente, "José Luis")

    respuesta = filtrar(cliente, ("assigned_to", persona))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    "persona",
    [
        pytest.param("", id="vacio"),
        pytest.param("   ", id="espacios"),
        pytest.param("\t\n", id="tabulador y salto"),
    ],
)
def test_ca234_persona_en_blanco_da_las_tareas_sin_asignar(cliente, persona):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("assigned_to", persona))

    comprobar_veo(respuesta, creadas, 4)


# --- texto del titulo


@pytest.mark.parametrize("texto", ["informe", "INFORME"])
def test_ca235_filtrar_por_texto_del_titulo(cliente, texto):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("q", texto))

    comprobar_veo(respuesta, creadas, *CON_INFORME)


@pytest.mark.parametrize(
    ("texto", "ids"),
    [
        pytest.param("revision", (1, 4), id="sin acento"),
        pytest.param("REVISIÓN", (1, 4), id="mayusculas con acento"),
        pytest.param("revisio\u0301n", (1, 4), id="acento combinable"),
        pytest.param("pinguino", (2,), id="sin dieresis"),
        pytest.param("fracao", (3,), id="sin cedilla ni tilde"),
    ],
)
def test_ca236_el_texto_no_distingue_mayusculas_ni_marcas(
    cliente, texto, ids
):
    creadas = crear_con_titulos(
        cliente, "Revisión", "El pingüino", "Fração", "revision final"
    )

    respuesta = filtrar(cliente, ("q", texto))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    ("texto", "ids"),
    [
        pytest.param("ano", (2,), id="con n"),
        pytest.param("an", (2,), id="media palabra"),
        pytest.param("año", (1, 3), id="con enie"),
        pytest.param("an\u0303o", (1, 3), id="con tilde combinable"),
    ],
)
def test_ca237_el_texto_distingue_la_enie_de_la_n(cliente, texto, ids):
    creadas = crear_con_titulos(
        cliente, "Fin de año", "Ano nuevo", "AN\u0303O"
    )

    respuesta = filtrar(cliente, ("q", texto))

    comprobar_veo(respuesta, creadas, *ids)


@pytest.mark.parametrize(
    ("texto", "ids"),
    [
        pytest.param("informe ", (2, 5, 7), id="detras"),
        pytest.param(" ", (1, 2, 4, 5, 6, 7), id="solo un espacio"),
    ],
)
def test_ca238_los_espacios_del_texto_cuentan(cliente, texto, ids):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("q", texto))

    comprobar_veo(respuesta, creadas, *ids)


def test_ca239_el_texto_vacio_no_filtra(cliente):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, ("q", ""))

    comprobar_veo(respuesta, creadas, *TODAS)


def test_ca240_el_texto_se_busca_solo_en_el_titulo(cliente):
    crear_tarea(
        cliente,
        {"title": "A", "description": "informe", "assigned_to": "informe"},
    )

    respuesta = filtrar(cliente, ("q", "informe"))

    assert respuesta.status_code == 200
    assert respuesta.json() == []


# --- varios filtros y filtros repetidos


def test_ca241_los_cinco_filtros_se_combinan(cliente):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(
        cliente,
        ("status", "pendiente"),
        ("priority", "alta"),
        ("assigned_to", "ana"),
        ("root", "true"),
        ("q", "informe"),
    )

    comprobar_veo(respuesta, creadas, 1)


@pytest.mark.parametrize(
    ("filtro", "primero", "ultimo", "ids"),
    [
        pytest.param("assigned_to", "Ana", "Luis", (6,), id="persona"),
        pytest.param("assigned_to", "Ana", "", (4,), id="persona y vacio"),
        pytest.param("q", "informe", "material", (4,), id="texto"),
        pytest.param("q", "informe", "", TODAS, id="texto y vacio"),
    ],
)
def test_ca242_de_un_filtro_repetido_cuenta_el_ultimo(
    cliente, filtro, primero, ultimo, ids
):
    creadas = crear_lista_de_ejemplo(cliente)

    respuesta = filtrar(cliente, (filtro, primero), (filtro, ultimo))

    comprobar_veo(respuesta, creadas, *ids)
