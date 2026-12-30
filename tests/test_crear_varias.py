"""Pruebas de `POST /tasks/{id}/subtasks` (HU-22)."""

from threading import Barrier, Thread
from time import monotonic

import pytest

from tests.utilidades import (
    DEMASIADOS_NIVELES,
    NO_GUARDADA,
    PADRE_COMPLETADO,
    PETICION_SIN_CUERPO,
    TODOS_LOS_DATOS,
    arrancar,
    comprobar_error,
    crear_cadena,
    crear_cadena_completada,
    crear_con_estado,
    crear_tarea,
    eliminar_tarea,
    enviar_lista,
    escribir_fichero_de_datos,
    guardado_que_admite,
    hacer_foto,
    leer_cuerpo,
    leer_fichero_de_datos,
    leer_lugares,
    peticion_json,
    tarea_esperada,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")

LISTA_AB = [{"title": "A"}, {"title": "B"}]
LISTA_SIN_UN_TITULO = [{"title": "A"}, {"description": "Sin título"}]

# Uso simultaneo (CA-346 y CA-347): ocho listas de cinco tareas.
TAREAS_PREVIAS = 2000
LISTAS_SIMULTANEAS = [
    [{"title": f"Lista {lista}, tarea {tarea}"} for tarea in range(1, 6)]
    for lista in range(1, 9)
]
# Menos que el limite de tiempo de la prueba, para que falle con un mensaje.
SEGUNDOS_DE_ESPERA = 12


@pytest.fixture
def cliente_con_una(cliente):
    """Cliente con solo la tarea 1, "P", principal y pendiente."""
    crear_tarea(cliente, {"title": "P"})
    return cliente


def crear_varias(cliente, padre, lista):
    """Envia la lista, comprueba el 201 y devuelve las tareas creadas."""
    return leer_cuerpo(enviar_lista(cliente, padre, lista), 201)


def enviar_a_la_vez(cliente, listas):
    """Envia cada lista a la tarea 1 desde un hilo, todos a la vez.

    Devuelve las respuestas en el orden de las listas. Si un hilo falla, su
    error se lanza aqui; si no termina a tiempo, la prueba falla.
    """
    barrera = Barrier(len(listas), timeout=SEGUNDOS_DE_ESPERA)
    respuestas = [None] * len(listas)
    errores = []

    def enviar(posicion):
        try:
            barrera.wait()
            respuestas[posicion] = enviar_lista(cliente, 1, listas[posicion])
        except Exception as error:
            errores.append(error)

    hilos = [
        Thread(target=enviar, args=(posicion,), daemon=True)
        for posicion in range(len(listas))
    ]
    limite = monotonic() + SEGUNDOS_DE_ESPERA
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join(max(0, limite - monotonic()))
    if errores:
        raise errores[0]
    assert not any(hilo.is_alive() for hilo in hilos), "Hay hilos sin acabar"
    return respuestas


def escribir_tareas_previas(ruta):
    """Escribe el fichero de CA-346 y devuelve sus 2000 tareas."""
    previas = [
        tarea_esperada(id_tarea, "T")
        for id_tarea in range(1, TAREAS_PREVIAS + 1)
    ]
    escribir_fichero_de_datos(ruta, previas)
    return previas


# --- alta correcta


def test_ca321_crea_las_tareas_en_el_orden_de_la_lista(cliente_con_una):
    creadas = crear_varias(
        cliente_con_una, 1, [{"title": "A"}, {"title": "B"}, {"title": "C"}]
    )

    assert creadas == [
        tarea_esperada(2, "A", 1),
        tarea_esperada(3, "B", 1),
        tarea_esperada(4, "C", 1),
    ]


def test_ca322_las_creadas_aparecen_en_el_listado(cliente):
    primera = crear_tarea(cliente, {"title": "P"})
    creadas = crear_varias(cliente, 1, LISTA_AB)

    respuesta = cliente.get("/tasks")

    assert [tarea["id"] for tarea in creadas] == [2, 3]
    assert leer_cuerpo(respuesta, 200) == [primera, *creadas]


def test_ca323_las_creadas_se_guardan_en_el_fichero(cliente_con_una, ruta_db):
    crear_varias(cliente_con_una, 1, LISTA_AB)

    datos = leer_fichero_de_datos(ruta_db)

    assert datos["ultimo_id"] == 3
    padres = [(tarea["id"], tarea["parent_id"]) for tarea in datos["tareas"]]
    assert sorted(padres) == [(1, None), (2, 1), (3, 1)]


def test_ca324_valores_por_defecto_y_valores_enviados(cliente_con_una):
    creadas = crear_varias(
        cliente_con_una, 1, [{"title": "A"}, TODOS_LOS_DATOS]
    )

    assert creadas == [
        tarea_esperada(2, "A", 1),
        {"id": 3, **TODOS_LOS_DATOS, "parent_id": 1},
    ]


def test_ca325_cada_tarea_sigue_las_reglas_del_alta(cliente_con_una):
    creadas = crear_varias(
        cliente_con_una,
        1,
        [
            {
                "id": 50,
                "title": " A ",
                "effort_hours": "2.5",
                "assigned_to": " Ana ",
                "color": "rojo",
            }
        ],
    )

    assert creadas == [
        {
            **tarea_esperada(2, " A ", 1),
            "effort_hours": 2.5,
            "assigned_to": "Ana",
        }
    ]


@pytest.mark.parametrize(
    "padre",
    [2, 999, None, "abc", 1.5, True],
    ids=["2", "999", "null", "abc", "1.5", "true"],
)
def test_ca342_el_parent_id_de_la_lista_se_ignora(cliente, padre):
    crear_tarea(cliente, {"title": "P"})
    crear_tarea(cliente, {"title": "Q"})

    creadas = crear_varias(cliente, 1, [{"title": "A", "parent_id": padre}])

    assert creadas == [tarea_esperada(3, "A", 1)]


def test_ca368_no_se_reutiliza_el_id_de_una_eliminada(cliente_con_una):
    crear_tarea(cliente_con_una, {"title": "Q"})
    eliminar_tarea(cliente_con_una, 2)

    creadas = crear_varias(cliente_con_una, 1, [{"title": "A"}])

    assert [tarea["id"] for tarea in creadas] == [3]


# --- datos no validos


@pytest.mark.parametrize(
    ("tarea", "campo"),
    [
        pytest.param("{}", "title", id="sin titulo"),
        pytest.param('{"title": "   "}', "title", id="titulo en blanco"),
        pytest.param(r'{"title": "\ud800"}', "title", id="no unicode"),
        pytest.param(
            '{"title": "B", "priority": "urgente"}', "priority", id="prioridad"
        ),
        pytest.param(
            '{"title": "B", "status": "cancelada"}', "status", id="estado"
        ),
        pytest.param(
            '{"title": "B", "effort_hours": -1}', "effort_hours", id="horas"
        ),
        pytest.param(
            '{"title": "B", "assigned_to": 123}', "assigned_to", id="persona"
        ),
    ],
)
def test_ca326_el_error_indica_la_posicion_y_el_campo(
    cliente_con_una, tarea, campo
):
    respuesta = cliente_con_una.post(
        "/tasks/1/subtasks", **peticion_json(f'[{{"title": "A"}}, {tarea}]')
    )

    assert leer_lugares(respuesta) == {("body", 1, campo)}


def test_ca327_se_senalan_los_errores_de_todas_las_tareas(cliente_con_una):
    respuesta = enviar_lista(
        cliente_con_una,
        1,
        [
            {"title": "A", "priority": "urgente"},
            {"title": "B"},
            {"effort_hours": -1},
        ],
    )

    assert leer_lugares(respuesta) == {
        ("body", 0, "priority"),
        ("body", 2, "title"),
        ("body", 2, "effort_hours"),
    }


def test_ca328_si_una_no_es_valida_no_se_crea_ninguna(
    cliente_con_una, ruta_db
):
    previa = hacer_foto(cliente_con_una, ruta_db)

    respuesta = enviar_lista(cliente_con_una, 1, LISTA_SIN_UN_TITULO)

    assert leer_lugares(respuesta) == {("body", 1, "title")}
    assert hacer_foto(cliente_con_una, ruta_db) == previa


def test_ca329_la_lista_rechazada_no_consume_ids(cliente_con_una):
    rechazada = enviar_lista(cliente_con_una, 1, LISTA_SIN_UN_TITULO)
    assert rechazada.status_code == 422, rechazada.text

    assert crear_tarea(cliente_con_una, {"title": "B"})["id"] == 2


def test_ca330_un_elemento_que_no_es_un_objeto_da_422(cliente_con_una):
    respuesta = enviar_lista(cliente_con_una, 1, [{"title": "A"}, 1])

    assert leer_lugares(respuesta) == {("body", 1)}


def test_ca339_una_lista_vacia_da_422(cliente_con_una, ruta_db):
    previa = hacer_foto(cliente_con_una, ruta_db)

    respuesta = enviar_lista(cliente_con_una, 1, [])

    assert leer_lugares(respuesta) == {("body",)}
    assert hacer_foto(cliente_con_una, ruta_db) == previa


@pytest.mark.parametrize(
    "peticion",
    [
        PETICION_SIN_CUERPO,
        peticion_json('{"title": "A"}'),
        peticion_json('[{"title": '),
    ],
    ids=["sin cuerpo", "un objeto", "json mal escrito"],
)
def test_ca340_un_cuerpo_no_valido_da_422(cliente_con_una, peticion):
    respuesta = cliente_con_una.post("/tasks/1/subtasks", **peticion)

    assert {lugar[0] for lugar in leer_lugares(respuesta)} == {"body"}


def test_ca341_un_cuerpo_que_no_es_utf8_da_400(cliente_con_una):
    respuesta = cliente_con_una.post(
        "/tasks/1/subtasks", **peticion_json(b'[{"title": "\xff"}]')
    )

    comprobar_error(respuesta, 400, "There was an error parsing the body")


# --- padre inexistente, niveles y padre completado


def test_ca331_un_padre_inexistente_da_404(cliente_con_una, ruta_db):
    previa = hacer_foto(cliente_con_una, ruta_db)

    respuesta = enviar_lista(cliente_con_una, 999, [{"title": "A"}])

    comprobar_error(respuesta, 404, "Tarea no encontrada")
    assert hacer_foto(cliente_con_una, ruta_db) == previa


def test_ca332_se_pueden_crear_en_el_nivel_10(cliente):
    crear_cadena(cliente, 9)

    creadas = crear_varias(cliente, 9, LISTA_AB)

    assert creadas == [tarea_esperada(10, "A", 9), tarea_esperada(11, "B", 9)]


def test_ca333_por_debajo_del_nivel_10_da_409(cliente, ruta_db):
    crear_cadena(cliente, 10)
    previa = hacer_foto(cliente, ruta_db)

    respuesta = enviar_lista(cliente, 10, LISTA_AB)

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca334_una_sin_completar_en_un_padre_completado_da_409(
    cliente, ruta_db
):
    crear_con_estado(cliente, "completada")
    previa = hacer_foto(cliente, ruta_db)

    respuesta = enviar_lista(
        cliente, 1, [{"title": "A", "status": "completada"}, {"title": "B"}]
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca335_todas_completadas_en_un_padre_completado(cliente):
    crear_con_estado(cliente, "completada")

    creadas = crear_varias(
        cliente,
        1,
        [
            {"title": "A", "status": "completada"},
            {"title": "B", "status": "completada"},
        ],
    )

    assert creadas == [
        {**tarea_esperada(2, "A", 1), "status": "completada"},
        {**tarea_esperada(3, "B", 1), "status": "completada"},
    ]


# --- orden de los errores


def test_ca343_los_datos_se_comprueban_antes_que_el_padre(cliente_con_una):
    respuesta = enviar_lista(cliente_con_una, 999, [{"title": "A"}, {}])

    assert leer_lugares(respuesta) == {("body", 1, "title")}


def test_ca344_se_avisa_antes_del_maximo_de_niveles(cliente):
    crear_cadena_completada(cliente, 10)

    respuesta = enviar_lista(cliente, 10, [{"title": "A"}])

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)


@pytest.mark.parametrize(
    ("lista", "lugares"),
    [
        ([{"title": "A"}], {("path", "id")}),
        ([{}], {("path", "id"), ("body", 0, "title")}),
    ],
    ids=["lista valida", "lista no valida"],
)
def test_ca345_un_id_no_entero_da_422(cliente, lista, lugares):
    respuesta = enviar_lista(cliente, "abc", lista)

    assert leer_lugares(respuesta) == lugares


# --- guardado fallido


def test_ca336_guardado_fallido_da_500_con_mensaje(
    cliente_sin_relanzar, ruta_db
):
    crear_tarea(cliente_sin_relanzar, {"title": "P"})

    with guardado_que_admite(ruta_db, 0):
        respuesta = enviar_lista(cliente_sin_relanzar, 1, LISTA_AB)

    comprobar_error(respuesta, 500, NO_GUARDADA)


def test_ca337_si_no_caben_todas_no_se_crea_ninguna(
    cliente_sin_relanzar, ruta_db
):
    crear_tarea(cliente_sin_relanzar, {"title": "P"})
    previa = hacer_foto(cliente_sin_relanzar, ruta_db)

    # Caben las dos primeras, pero no la tercera.
    with guardado_que_admite(ruta_db, 5000):
        respuesta = enviar_lista(
            cliente_sin_relanzar,
            1,
            [*LISTA_AB, {"title": "C", "description": "a" * 10_000}],
        )

    comprobar_error(respuesta, 500, NO_GUARDADA)
    assert hacer_foto(cliente_sin_relanzar, ruta_db) == previa


def test_ca338_guardado_fallido_no_consume_ids(cliente_sin_relanzar, ruta_db):
    crear_tarea(cliente_sin_relanzar, {"title": "P"})
    with guardado_que_admite(ruta_db, 0):
        fallida = enviar_lista(cliente_sin_relanzar, 1, LISTA_AB)
    assert fallida.status_code == 500, fallida.text

    assert crear_tarea(cliente_sin_relanzar, {"title": "C"})["id"] == 2


# --- uso simultaneo


def test_ca346_varias_listas_a_la_vez_no_se_mezclan(ruta_db):
    previas = escribir_tareas_previas(ruta_db)

    with arrancar() as cliente:
        respuestas = enviar_a_la_vez(cliente, LISTAS_SIMULTANEAS)
        listado = leer_cuerpo(cliente.get("/tasks"), 200)

    nuevas = []
    for lista, respuesta in zip(LISTAS_SIMULTANEAS, respuestas, strict=True):
        creadas = leer_cuerpo(respuesta, 201)
        primero = creadas[0]["id"]
        assert creadas == [
            tarea_esperada(id_tarea, tarea["title"], 1)
            for id_tarea, tarea in enumerate(lista, start=primero)
        ]
        nuevas += creadas
    nuevas.sort(key=lambda tarea: tarea["id"])
    assert [tarea["id"] for tarea in nuevas] == list(range(2001, 2041))
    assert listado == [*previas, *nuevas]


def test_ca347_varias_listas_a_la_vez_se_guardan_todas(ruta_db):
    previas = escribir_tareas_previas(ruta_db)

    with arrancar() as cliente:
        respuestas = enviar_a_la_vez(cliente, LISTAS_SIMULTANEAS)
    datos = leer_fichero_de_datos(ruta_db)

    nuevas = [
        tarea
        for respuesta in respuestas
        for tarea in leer_cuerpo(respuesta, 201)
    ]
    nuevas.sort(key=lambda tarea: tarea["id"])
    assert datos["ultimo_id"] == 2040
    guardadas = sorted(datos["tareas"], key=lambda tarea: tarea["id"])
    assert [tarea["id"] for tarea in guardadas] == list(range(1, 2041))
    assert guardadas == [*previas, *nuevas]
