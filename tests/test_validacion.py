"""Pruebas de la validacion de los datos al crear una tarea (HU-04).

Usan `cliente_sin_relanzar` para que un error no controlado se vea como un
500 inesperado y no como una excepcion.
"""

import pytest

from tests.utilidades import (
    PETICION_EN_TEXTO_PLANO,
    PETICION_NO_UTF8,
    PETICION_SIN_CUERPO,
    VALORES_POR_DEFECTO,
    comprobar_campos_incorrectos,
    comprobar_formato_de_errores,
    crear_tarea,
    enviar_texto,
    leer_errores_422,
    leer_fichero_de_datos,
)

CAMPOS_DE_UN_ERROR = {"type", "loc", "msg"}
CUATROCIENTOS_NUEVES = "9" * 400


# --- prioridad, estado y horas


@pytest.mark.parametrize("prioridad", ["baja", "media", "alta", "bloqueante"])
def test_ca21_prioridad_valida_da_201(cliente_sin_relanzar, prioridad):
    tarea = crear_tarea(
        cliente_sin_relanzar, {"title": "A", "priority": prioridad}
    )

    assert tarea["priority"] == prioridad


def test_ca22_prioridad_invalida_da_422(cliente_sin_relanzar):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "priority": "urgente"}
    )

    comprobar_campos_incorrectos(respuesta, "priority")


@pytest.mark.parametrize(
    "estado",
    [
        "pendiente",
        "en progreso",
        pytest.param("en revisión", id="en revision"),
        "completada",
    ],
)
def test_ca23_estado_valido_da_201(cliente_sin_relanzar, estado):
    tarea = crear_tarea(cliente_sin_relanzar, {"title": "A", "status": estado})

    assert tarea["status"] == estado


def test_ca24_estado_invalido_da_422(cliente_sin_relanzar):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "status": "cancelada"}
    )

    comprobar_campos_incorrectos(respuesta, "status")


@pytest.mark.parametrize("horas", [1.5, 0])
def test_ca25_horas_validas_da_201(cliente_sin_relanzar, horas):
    tarea = crear_tarea(
        cliente_sin_relanzar, {"title": "A", "effort_hours": horas}
    )

    assert tarea["effort_hours"] == horas


def test_ca26_horas_negativas_da_422(cliente_sin_relanzar):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "effort_hours": -1}
    )

    comprobar_campos_incorrectos(respuesta, "effort_hours")


@pytest.mark.parametrize("horas", [True, False])
def test_ca28_horas_booleanas_da_422(cliente_sin_relanzar, horas):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "effort_hours": horas}
    )

    comprobar_campos_incorrectos(respuesta, "effort_hours")


@pytest.mark.parametrize(
    "horas",
    [
        "1e999",
        "NaN",
        pytest.param(CUATROCIENTOS_NUEVES, id="400 nueves"),
    ],
)
def test_ca33_horas_no_finitas_da_422(cliente_sin_relanzar, horas):
    respuesta = enviar_texto(
        cliente_sin_relanzar, f'{{"title": "A", "effort_hours": {horas}}}'
    )

    comprobar_campos_incorrectos(respuesta, "effort_hours")


@pytest.mark.parametrize(
    ("texto", "numero"), [("2.5", 2.5), ("8", 8), ("0", 0)]
)
def test_ca85_horas_en_texto_se_devuelven_como_numero(
    cliente_sin_relanzar, texto, numero
):
    tarea = crear_tarea(
        cliente_sin_relanzar, {"title": "A", "effort_hours": texto}
    )

    # Un texto nunca es igual a un numero: "2.5" != 2.5.
    assert tarea["effort_hours"] == numero


@pytest.mark.parametrize(
    "horas",
    [
        pytest.param("", id="vacio"),
        "2,5",
        "-1",
        "NaN",
        "1e999",
        "1e3",
        pytest.param(" 2.5 ", id="con espacios"),
        "1_000",
        pytest.param(CUATROCIENTOS_NUEVES, id="400 nueves"),
    ],
)
def test_ca86_horas_en_texto_no_decimal_da_422(cliente_sin_relanzar, horas):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "effort_hours": horas}
    )

    comprobar_campos_incorrectos(respuesta, "effort_hours")


@pytest.mark.parametrize(
    "horas",
    [
        pytest.param("5.", id="punto final"),
        pytest.param(".5", id="punto inicial"),
        pytest.param("+1", id="signo mas"),
        pytest.param("2.5\n", id="salto de linea final"),
        pytest.param("٢", id="cifra no ASCII"),
    ],
)
def test_ca100_horas_en_texto_casi_decimal_da_422(cliente_sin_relanzar, horas):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "effort_hours": horas}
    )

    comprobar_campos_incorrectos(respuesta, "effort_hours")


def test_ca101_horas_en_texto_se_guardan_como_numero(
    cliente_sin_relanzar, ruta_db
):
    crear_tarea(cliente_sin_relanzar, {"title": "A", "effort_hours": "2.5"})

    guardadas = leer_fichero_de_datos(ruta_db)["tareas"]
    # Un texto nunca es igual a un numero: "2.5" != 2.5.
    assert [tarea["effort_hours"] for tarea in guardadas] == [2.5]


# --- tipos, titulo y textos


@pytest.mark.parametrize(
    ("datos", "campo"),
    [
        ({"title": "A", "effort_hours": "muchas"}, "effort_hours"),
        ({"title": 123}, "title"),
        ({"title": "A", "description": None}, "description"),
    ],
    ids=["effort_hours", "title", "description"],
)
def test_ca27_tipo_incorrecto_da_422(cliente_sin_relanzar, datos, campo):
    respuesta = cliente_sin_relanzar.post("/tasks", json=datos)

    comprobar_campos_incorrectos(respuesta, campo)


@pytest.mark.parametrize("titulo", ["", "   "], ids=["vacio", "espacios"])
def test_ca30_titulo_en_blanco_da_422(cliente_sin_relanzar, titulo):
    respuesta = cliente_sin_relanzar.post("/tasks", json={"title": titulo})

    comprobar_campos_incorrectos(respuesta, "title")


@pytest.mark.parametrize(
    ("campo", "cuerpo"),
    [
        ("title", r'{"title": "\ud800"}'),
        ("description", r'{"title": "A", "description": "\ud800"}'),
        ("assigned_to", r'{"title": "A", "assigned_to": "\ud800"}'),
    ],
    ids=["title", "description", "assigned_to"],
)
def test_ca32_unicode_no_valido_da_422(cliente_sin_relanzar, campo, cuerpo):
    respuesta = enviar_texto(cliente_sin_relanzar, cuerpo)

    comprobar_campos_incorrectos(respuesta, campo)


def test_ca97_solo_se_recorta_la_persona_asignada(cliente_sin_relanzar):
    datos = {"title": " A ", "description": " B ", "assigned_to": " Ana "}

    tarea = crear_tarea(cliente_sin_relanzar, datos)

    assert {campo: tarea[campo] for campo in datos} == {
        "title": " A ",
        "description": " B ",
        "assigned_to": "Ana",
    }


def test_ca98_titulo_de_tabulador_y_salto_da_422(cliente_sin_relanzar):
    respuesta = cliente_sin_relanzar.post("/tasks", json={"title": "\t\n"})

    comprobar_campos_incorrectos(respuesta, "title")


@pytest.mark.parametrize(
    ("campo", "valor"),
    [
        ("priority", None),
        ("status", None),
        ("effort_hours", None),
        ("assigned_to", 123),
    ],
)
def test_ca99_nulo_o_tipo_incorrecto_da_422(
    cliente_sin_relanzar, campo, valor
):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", campo: valor}
    )

    comprobar_campos_incorrectos(respuesta, campo)


# --- efectos de la peticion


def test_ca29_alta_no_valida_no_crea_la_tarea(cliente_sin_relanzar):
    tarea = crear_tarea(cliente_sin_relanzar, {"title": "A"})
    rechazada = cliente_sin_relanzar.post(
        "/tasks", json={"title": "B", "priority": "urgente"}
    )
    assert rechazada.status_code == 422

    respuesta = cliente_sin_relanzar.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [tarea]


def test_ca31_id_enviado_al_crear_se_ignora(cliente_sin_relanzar):
    tarea = crear_tarea(cliente_sin_relanzar, {"id": 50, "title": "A"})

    assert tarea["id"] == 1


def test_ca96_campo_desconocido_no_se_guarda(cliente_sin_relanzar, ruta_db):
    crear_tarea(cliente_sin_relanzar, {"title": "A", "color": "rojo"})

    assert leer_fichero_de_datos(ruta_db)["tareas"] == [
        {"id": 1, "title": "A", **VALORES_POR_DEFECTO}
    ]


# --- formato de los errores


def test_ca34_senala_titulo_ausente_y_unicode_no_valido(cliente_sin_relanzar):
    respuesta = enviar_texto(
        cliente_sin_relanzar, r'{"description": "\ud800"}'
    )

    comprobar_campos_incorrectos(respuesta, "title", "description")


def test_ca35_senala_todos_los_datos_incorrectos(cliente_sin_relanzar):
    respuesta = enviar_texto(
        cliente_sin_relanzar,
        '{"title": "   ", "priority": "urgente", "effort_hours": 1e999}',
    )

    comprobar_campos_incorrectos(
        respuesta, "title", "priority", "effort_hours"
    )


def test_ca36_cada_error_tiene_solo_type_loc_y_msg(cliente_sin_relanzar):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "priority": "urgente"}
    )

    for error in leer_errores_422(respuesta):
        assert set(error) == CAMPOS_DE_UN_ERROR


@pytest.mark.parametrize(
    "cuerpo", ['{"title": ', "[]"], ids=["json mal escrito", "lista"]
)
def test_ca90_cuerpo_entero_no_valido_da_422(cliente_sin_relanzar, cuerpo):
    respuesta = enviar_texto(cliente_sin_relanzar, cuerpo)

    for error in leer_errores_422(respuesta):
        assert set(error) == CAMPOS_DE_UN_ERROR
        assert error["loc"][0] == "body"


def test_ca94_cuerpo_que_no_es_utf8_da_400(cliente_sin_relanzar):
    respuesta = cliente_sin_relanzar.post("/tasks", **PETICION_NO_UTF8)

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "detail": "There was an error parsing the body"
    }


@pytest.mark.parametrize(
    "peticion",
    [
        pytest.param(PETICION_SIN_CUERPO, id="sin cuerpo"),
        pytest.param(PETICION_EN_TEXTO_PLANO, id="texto plano"),
    ],
)
def test_ca95_cuerpo_ausente_o_no_json_da_422(cliente_sin_relanzar, peticion):
    respuesta = cliente_sin_relanzar.post("/tasks", **peticion)

    for error in comprobar_formato_de_errores(respuesta):
        assert error["loc"][0] == "body"


def test_ca102_el_error_no_repite_el_dato_recibido(cliente_sin_relanzar):
    respuesta = cliente_sin_relanzar.post(
        "/tasks", json={"title": "A", "priority": "valor-recibido-123"}
    )

    assert respuesta.status_code == 422
    assert "valor-recibido-123" not in respuesta.text
