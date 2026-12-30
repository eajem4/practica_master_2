"""Pruebas de lo que muestra `/docs` (seccion 5.9 de la spec).

Se comprueban en `GET /openapi.json`, el esquema del que sale esa pagina.
"""

import json

import pytest

from tests.utilidades import (
    DEMASIADOS_NIVELES,
    FORMA_UN_CICLO,
    PADRE_COMPLETADO,
    TIENE_SIN_COMPLETAR,
    TIENE_SUBTAREAS,
)

CAMPOS_DE_ENTRADA = {
    "title",
    "description",
    "priority",
    "effort_hours",
    "status",
    "assigned_to",
    "parent_id",
}
CAMPOS_DE_SALIDA = CAMPOS_DE_ENTRADA | {"id"}

CODIGOS_POR_RUTA = {
    "/tasks": {
        "post": {"201", "400", "409", "422", "500"},
        "get": {"200", "422"},
    },
    "/tasks/{id}": {
        "get": {"200", "404", "422"},
        "put": {"200", "400", "404", "409", "422", "500"},
        "delete": {"204", "404", "409", "422", "500"},
    },
    "/tasks/{id}/subtasks": {
        "get": {"200", "404", "422"},
        "post": {"201", "400", "404", "409", "422", "500"},
    },
    "/tasks/{id}/ancestors": {"get": {"200", "404", "422"}},
    "/tasks/{id}/progress": {"get": {"200", "404", "422"}},
    "/tasks/{id}/tree": {"get": {"200", "404", "422"}},
    "/tasks/summary": {"get": {"200"}},
    "/tasks/{id}/complete": {"post": {"200", "404", "422", "500"}},
    "/tasks/{id}/duplicate": {"post": {"201", "404", "409", "422", "500"}},
}


@pytest.fixture
def esquema(cliente):
    """Esquema OpenAPI de la aplicacion."""
    respuesta = cliente.get("/openapi.json")
    assert respuesta.status_code == 200
    return respuesta.json()


def leer_ejemplo(esquema, nombre):
    """Devuelve el ejemplo de un esquema de datos."""
    ejemplos = esquema["components"]["schemas"][nombre].get("examples")
    assert ejemplos, f"{nombre} no tiene ejemplo"
    return ejemplos[0]


def resolver(esquema, nodo):
    """Sigue las referencias de un nodo del esquema hasta su definicion.

    Asi las pruebas no dependen del nombre de los modelos. Lo que acompana a
    la referencia, como `default`, se conserva.
    """
    while "$ref" in nodo:
        definicion = esquema
        for clave in nodo["$ref"].removeprefix("#/").split("/"):
            definicion = definicion[clave]
        resto = {clave: nodo[clave] for clave in nodo if clave != "$ref"}
        nodo = {**definicion, **resto}
    return nodo


def leer_parametros_del_listado(esquema):
    """Devuelve los parametros de `GET /tasks`, en una lista."""
    return esquema["paths"]["/tasks"]["get"].get("parameters", [])


def leer_esquema_del_filtro(esquema, nombre):
    """Devuelve el esquema, ya resuelto, de un filtro de `GET /tasks`."""
    esquemas = [
        parametro["schema"]
        for parametro in leer_parametros_del_listado(esquema)
        if parametro["name"] == nombre
    ]
    assert len(esquemas) == 1, f"GET /tasks no documenta `{nombre}`"
    return resolver(esquema, esquemas[0])


def leer_valores(esquema, nodo):
    """Valores que admite un nodo, sin contar `null` ni el orden."""
    nodo = resolver(esquema, nodo)
    valores = set(nodo.get("enum", []))
    if "const" in nodo:
        valores.add(nodo["const"])
    for clave in ("anyOf", "oneOf", "allOf"):
        for alternativa in nodo.get(clave, []):
            valores |= leer_valores(esquema, alternativa)
    return valores - {None}


def leer_operacion(esquema, metodo, ruta):
    """Devuelve la operacion; exige que este documentada."""
    operaciones = esquema["paths"].get(ruta, {})
    assert metodo in operaciones, f"No se documenta {metodo} {ruta}"
    return operaciones[metodo]


def leer_respuesta(esquema, metodo, ruta, codigo):
    """Devuelve el esquema, ya resuelto, de esa respuesta."""
    respuestas = leer_operacion(esquema, metodo, ruta)["responses"]
    assert codigo in respuestas, f"{metodo} {ruta} no documenta {codigo}"
    contenido = respuestas[codigo]["content"]["application/json"]
    return resolver(esquema, contenido["schema"])


def leer_respuesta_200(esquema, ruta):
    """Devuelve el esquema, ya resuelto, de la respuesta 200 de un GET."""
    assert ruta in esquema["paths"], f"No se documenta {ruta}"
    respuesta = esquema["paths"][ruta]["get"]["responses"]["200"]
    contenido = respuesta["content"]["application/json"]
    return resolver(esquema, contenido["schema"])


# --- operaciones


@pytest.mark.parametrize("ruta", CODIGOS_POR_RUTA)
def test_ca195_cada_operacion_documenta_sus_codigos(esquema, ruta):
    operaciones = esquema["paths"].get(ruta, {})

    assert {
        metodo: set(operacion["responses"])
        for metodo, operacion in operaciones.items()
    } == CODIGOS_POR_RUTA[ruta]


@pytest.mark.parametrize(
    ("metodo", "ruta", "textos"),
    [
        pytest.param(
            "post",
            "/tasks",
            [DEMASIADOS_NIVELES, PADRE_COMPLETADO],
            id="post",
        ),
        pytest.param(
            "put",
            "/tasks/{id}",
            [
                DEMASIADOS_NIVELES,
                FORMA_UN_CICLO,
                TIENE_SIN_COMPLETAR,
                PADRE_COMPLETADO,
            ],
            id="put",
        ),
        pytest.param("delete", "/tasks/{id}", [TIENE_SUBTAREAS], id="delete"),
        pytest.param(
            "post",
            "/tasks/{id}/subtasks",
            [DEMASIADOS_NIVELES, PADRE_COMPLETADO],
            id="post subtasks",
        ),
        pytest.param(
            "post",
            "/tasks/{id}/duplicate",
            [PADRE_COMPLETADO],
            id="post duplicate",
        ),
    ],
)
def test_ca197_el_409_muestra_todos_sus_textos(esquema, metodo, ruta, textos):
    respuestas = leer_operacion(esquema, metodo, ruta)["responses"]

    # La spec no fija en que parte de la respuesta aparecen.
    conflicto = json.dumps(respuestas.get("409"), ensure_ascii=False)
    assert [texto for texto in textos if texto not in conflicto] == []


def test_ca199_delete_documenta_el_parametro_cascade(esquema):
    operacion = esquema["paths"]["/tasks/{id}"]["delete"]

    cascade = [
        parametro
        for parametro in operacion["parameters"]
        if parametro["name"] == "cascade"
    ]
    assert len(cascade) == 1, "DELETE no documenta `cascade`"
    assert cascade[0]["in"] == "query"
    assert cascade[0].get("required", False) is False
    assert cascade[0]["schema"].get("type") == "boolean"
    assert cascade[0]["schema"].get("default") is False


def test_ca243_el_listado_documenta_los_cinco_filtros(esquema):
    parametros = leer_parametros_del_listado(esquema)

    assert sorted(parametro["name"] for parametro in parametros) == [
        "assigned_to",
        "priority",
        "q",
        "root",
        "status",
    ]
    for parametro in parametros:
        assert parametro["in"] == "query"
        assert parametro.get("required", False) is False


@pytest.mark.parametrize(
    ("filtro", "valores"),
    [
        (
            "status",
            {"pendiente", "en progreso", "en revisión", "completada"},
        ),
        ("priority", {"baja", "media", "alta", "bloqueante"}),
    ],
    ids=["status", "priority"],
)
def test_ca244_el_filtro_documenta_sus_valores(esquema, filtro, valores):
    documentado = leer_esquema_del_filtro(esquema, filtro)

    assert leer_valores(esquema, documentado) == valores


def test_ca244_root_es_booleano_y_false_por_defecto(esquema):
    root = leer_esquema_del_filtro(esquema, "root")

    assert root.get("type") == "boolean"
    assert root.get("default") is False


# --- esquemas de datos


@pytest.mark.parametrize(
    ("nombre", "campos"),
    [("TaskCreate", CAMPOS_DE_ENTRADA), ("Task", CAMPOS_DE_SALIDA)],
)
def test_ca196_los_esquemas_tienen_todos_los_campos(esquema, nombre, campos):
    propiedades = esquema["components"]["schemas"][nombre]["properties"]

    assert set(propiedades) == campos


def test_ca198_el_ejemplo_de_entrada_tiene_todos_los_campos(esquema):
    ejemplo = leer_ejemplo(esquema, "TaskCreate")

    assert set(ejemplo) == CAMPOS_DE_ENTRADA
    assert ejemplo["parent_id"] is None


def test_ca198_el_ejemplo_de_salida_tiene_todos_los_campos(esquema):
    assert set(leer_ejemplo(esquema, "Task")) == CAMPOS_DE_SALIDA


# --- respuestas de las consultas


def test_ca256_el_progreso_documenta_sus_campos(esquema):
    progreso = leer_respuesta_200(esquema, "/tasks/{id}/progress")

    assert set(progreso["properties"]) == {
        "total_descendants",
        "descendants_by_status",
        "completed_percentage",
        "total_hours",
        "pending_hours",
    }


def test_ca265_el_arbol_documenta_sus_campos(esquema):
    arbol = leer_respuesta_200(esquema, "/tasks/{id}/tree")

    assert set(arbol["properties"]) == CAMPOS_DE_SALIDA | {"subtasks"}
    subtareas = resolver(esquema, arbol["properties"]["subtasks"])
    assert subtareas["type"] == "array"
    assert resolver(esquema, subtareas["items"]) == arbol


def test_ca265_el_ejemplo_del_arbol_si_lo_hay_incluye_subtasks(esquema):
    arbol = leer_respuesta_200(esquema, "/tasks/{id}/tree")

    ejemplos = list(arbol.get("examples", []))
    if "example" in arbol:
        ejemplos.append(arbol["example"])
    # El ejemplo es opcional: sin ninguno, no hay nada que comprobar.
    assert [ejemplo for ejemplo in ejemplos if "subtasks" not in ejemplo] == []


def test_ca278_el_resumen_documenta_sus_campos(esquema):
    resumen = leer_respuesta_200(esquema, "/tasks/summary")

    assert set(resumen["properties"]) == {"by_status", "by_person"}


def test_ca278_cada_estado_documenta_tareas_y_horas(esquema):
    resumen = leer_respuesta_200(esquema, "/tasks/summary")
    por_estado = resolver(esquema, resumen["properties"]["by_status"])

    # Los cuatro estados pueden ser campos fijos o claves de un diccionario.
    grupos = list(por_estado.get("properties", {}).values())
    if not grupos:
        grupos = [por_estado["additionalProperties"]]
    for grupo in grupos:
        campos = resolver(esquema, grupo)["properties"]
        assert set(campos) == {"tasks", "hours"}


def test_ca278_cada_persona_documenta_nombre_tareas_y_horas(esquema):
    resumen = leer_respuesta_200(esquema, "/tasks/summary")
    por_persona = resolver(esquema, resumen["properties"]["by_person"])

    assert por_persona["type"] == "array"
    persona = resolver(esquema, por_persona["items"])
    assert set(persona["properties"]) == {"assigned_to", "tasks", "hours"}


# --- operaciones con varias tareas


def test_ca366_la_lista_de_subtareas_documenta_su_cuerpo(esquema):
    operacion = leer_operacion(esquema, "post", "/tasks/{id}/subtasks")

    cuerpo = resolver(esquema, operacion["requestBody"])
    assert cuerpo.get("required") is True
    contenido = cuerpo["content"]["application/json"]
    lista = resolver(esquema, contenido["schema"])
    assert lista.get("type") == "array"
    assert lista.get("minItems") == 1
    elemento = resolver(esquema, lista["items"])
    assert set(elemento["properties"]) == CAMPOS_DE_ENTRADA - {"parent_id"}
    assert elemento["required"] == ["title"]


def test_ca366_el_ejemplo_de_la_lista_si_lo_hay_no_lleva_parent_id(esquema):
    operacion = leer_operacion(esquema, "post", "/tasks/{id}/subtasks")

    cuerpo = resolver(esquema, operacion["requestBody"])
    contenido = cuerpo["content"]["application/json"]
    lista = resolver(esquema, contenido["schema"])
    elemento = resolver(esquema, lista["items"])
    # El ejemplo es opcional y puede estar en cualquiera de estos sitios.
    ejemplos = [
        sitio[clave]
        for sitio in (contenido, lista, elemento)
        for clave in ("example", "examples")
        if clave in sitio
    ]
    assert "parent_id" not in json.dumps(ejemplos)


@pytest.mark.parametrize(
    ("ruta", "codigo"),
    [("/tasks/{id}/complete", "200"), ("/tasks/{id}/duplicate", "201")],
    ids=["complete", "duplicate"],
)
def test_ca367_responde_con_un_arbol_y_no_tiene_cuerpo(esquema, ruta, codigo):
    respuesta = leer_respuesta(esquema, "post", ruta, codigo)

    assert respuesta == leer_respuesta_200(esquema, "/tasks/{id}/tree")
    assert "requestBody" not in leer_operacion(esquema, "post", ruta)


def test_ca367_crear_varias_responde_con_un_array_de_tareas(esquema):
    lista = leer_respuesta(esquema, "post", "/tasks/{id}/subtasks", "201")

    assert lista.get("type") == "array"
    tarea = leer_respuesta_200(esquema, "/tasks/{id}")
    assert resolver(esquema, lista["items"]) == tarea
