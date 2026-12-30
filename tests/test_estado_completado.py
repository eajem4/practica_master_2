"""Pruebas del control del estado completado (HU-20)."""

import pytest

from tests.utilidades import (
    DEMASIADOS_NIVELES,
    FORMA_UN_CICLO,
    PADRE_COMPLETADO,
    TIENE_SIN_COMPLETAR,
    arrancar,
    comprobar_error,
    comprobar_veo,
    crear_cadena,
    crear_cadena_completada,
    crear_con_estado,
    crear_subtarea,
    crear_tarea,
    datos_anteriores,
    escribir_fichero_de_datos,
    hacer_foto,
    modificar_tarea,
    mover_tarea,
    pedir_mover,
    pedir_subtarea,
    tarea_esperada,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")

ESTADOS_SIN_COMPLETAR = [
    "pendiente",
    "en progreso",
    pytest.param("en revisión", id="en revision"),
]


# --- completar


def test_ca279_se_completa_si_lo_estan_sus_descendientes(cliente):
    crear_con_estado(cliente, "pendiente")
    crear_con_estado(cliente, "completada", 1)
    crear_con_estado(cliente, "completada", 1)
    crear_con_estado(cliente, "completada", 2)

    tarea = modificar_tarea(
        cliente, 1, {"title": "T", "status": "completada"}
    )

    assert tarea["status"] == "completada"


@pytest.mark.parametrize("estado", ESTADOS_SIN_COMPLETAR)
def test_ca280_no_se_completa_con_una_subtarea_sin_completar(cliente, estado):
    crear_con_estado(cliente, "pendiente")
    crear_con_estado(cliente, estado, 1)

    respuesta = cliente.put(
        "/tasks/1", json={"title": "T", "status": "completada"}
    )

    comprobar_error(respuesta, 409, TIENE_SIN_COMPLETAR)


def test_ca281_se_miran_las_descendientes_de_cualquier_nivel(ruta_db):
    escribir_fichero_de_datos(
        ruta_db,
        [
            tarea_esperada(1, "T"),
            {**tarea_esperada(2, "T", 1), "status": "completada"},
            tarea_esperada(3, "T", 2),
        ],
    )

    with arrancar() as cliente:
        respuesta = cliente.put(
            "/tasks/1", json={"title": "T", "status": "completada"}
        )

    comprobar_error(respuesta, 409, TIENE_SIN_COMPLETAR)


def test_ca282_no_poder_completar_no_cambia_nada(cliente, ruta_db):
    crear_cadena(cliente, 2)
    previa = hacer_foto(cliente, ruta_db)

    respuesta = cliente.put(
        "/tasks/1", json={"title": "Nuevo", "status": "completada"}
    )

    comprobar_error(respuesta, 409, TIENE_SIN_COMPLETAR)
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca292_completar_la_ultima_subtarea_no_completa_al_padre(cliente):
    primera = crear_cadena(cliente, 2)[0]
    modificar_tarea(
        cliente, 2, {"title": "S", "parent_id": 1, "status": "completada"}
    )

    respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == primera
    assert respuesta.json()["status"] == "pendiente"


# --- crear dentro de un padre completado


@pytest.mark.parametrize(
    "datos",
    [
        {},
        {"status": "pendiente"},
        {"status": "en progreso"},
        {"status": "en revisión"},
    ],
    ids=["sin status", "pendiente", "en progreso", "en revision"],
)
def test_ca283_no_se_crea_sin_completar_en_un_padre_completado(
    cliente, datos
):
    crear_con_estado(cliente, "completada")

    respuesta = cliente.post(
        "/tasks", json={"title": "S", "parent_id": 1, **datos}
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)


def test_ca284_el_alta_rechazada_no_cambia_nada(cliente, ruta_db):
    crear_con_estado(cliente, "completada")
    previa = hacer_foto(cliente, ruta_db)

    respuesta = pedir_subtarea(cliente, 1)

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca285_el_alta_rechazada_no_consume_id(cliente):
    crear_con_estado(cliente, "completada")
    comprobar_error(pedir_subtarea(cliente, 1), 409, PADRE_COMPLETADO)

    assert crear_tarea(cliente, {"title": "B"})["id"] == 2


def test_ca286_se_crea_completada_en_un_padre_completado(cliente):
    crear_con_estado(cliente, "completada")

    tarea = crear_tarea(
        cliente, {"title": "S", "parent_id": 1, "status": "completada"}
    )

    assert tarea["parent_id"] == 1
    assert tarea["status"] == "completada"


# --- mover a un padre completado


@pytest.mark.parametrize("estado", ESTADOS_SIN_COMPLETAR)
def test_ca287_no_se_mueve_sin_completar_a_un_padre_completado(
    cliente, estado
):
    crear_con_estado(cliente, "completada")
    crear_con_estado(cliente, estado)

    respuesta = cliente.put(
        "/tasks/2", json={"title": "T", "parent_id": 1, "status": estado}
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)


def test_ca288_no_poder_mover_no_cambia_nada(cliente, ruta_db):
    crear_con_estado(cliente, "completada")
    crear_con_estado(cliente, "pendiente")
    previa = hacer_foto(cliente, ruta_db)

    respuesta = pedir_mover(cliente, 2, 1)

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)
    assert hacer_foto(cliente, ruta_db) == previa


# --- reabrir


@pytest.mark.parametrize("estado", ESTADOS_SIN_COMPLETAR)
def test_ca289_no_se_reabre_dentro_de_un_padre_completado(cliente, estado):
    crear_cadena_completada(cliente, 2)

    respuesta = cliente.put(
        "/tasks/2", json={"title": "T", "parent_id": 1, "status": estado}
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)


def test_ca290_no_poder_reabrir_no_cambia_nada(cliente, ruta_db):
    crear_cadena_completada(cliente, 2)
    previa = hacer_foto(cliente, ruta_db)

    respuesta = cliente.put(
        "/tasks/2",
        json={"title": "Nuevo", "parent_id": 1, "status": "en progreso"},
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)
    assert hacer_foto(cliente, ruta_db) == previa


def test_ca291_se_reabre_dentro_de_un_padre_sin_completar(cliente):
    crear_con_estado(cliente, "pendiente")
    crear_con_estado(cliente, "completada", 1)

    tarea = modificar_tarea(
        cliente, 2, {"title": "T", "parent_id": 1, "status": "pendiente"}
    )

    assert tarea["parent_id"] == 1
    assert tarea["status"] == "pendiente"


# --- datos anteriores


def test_ca293_los_datos_anteriores_se_cargan_sin_cambios(ruta_db):
    escribir_fichero_de_datos(ruta_db, datos_anteriores())
    contenido_previo = ruta_db.read_bytes()

    with arrancar() as cliente:
        respuesta = cliente.get("/tasks")

    comprobar_veo(respuesta, datos_anteriores(), *range(1, 6))
    assert ruta_db.read_bytes() == contenido_previo


def test_ca294_se_cambian_otros_datos_de_un_padre_completado(
    cliente_con_datos_anteriores,
):
    tarea = modificar_tarea(
        cliente_con_datos_anteriores,
        1,
        {"title": "Nuevo", "status": "completada"},
    )

    assert tarea["title"] == "Nuevo"
    assert tarea["status"] == "completada"


@pytest.mark.parametrize(
    ("titulo", "estado"),
    [
        pytest.param("Nuevo", "pendiente", id="ca295 mismo estado"),
        pytest.param("T", "en progreso", id="ca296 en progreso"),
        pytest.param("T", "completada", id="ca297 completar"),
    ],
)
def test_ca295_296_297_cambios_que_no_se_rechazan(
    cliente_con_datos_anteriores, titulo, estado
):
    tarea = modificar_tarea(
        cliente_con_datos_anteriores,
        2,
        {"title": titulo, "parent_id": 1, "status": estado},
    )

    assert tarea["title"] == titulo
    assert tarea["parent_id"] == 1
    assert tarea["status"] == estado


def test_ca298_al_crear_solo_se_mira_el_padre_directo(
    cliente_con_datos_anteriores,
):
    tarea = crear_subtarea(cliente_con_datos_anteriores, 2)

    assert tarea["id"] == 6
    assert tarea["parent_id"] == 2
    assert tarea["status"] == "pendiente"


@pytest.mark.parametrize("id_tarea", [5, 3], ids=["mover", "reabrir"])
def test_ca299_al_mover_o_reabrir_solo_se_mira_el_padre_directo(
    cliente_con_datos_anteriores, id_tarea
):
    tarea = mover_tarea(cliente_con_datos_anteriores, id_tarea, 2)

    assert tarea["parent_id"] == 2
    assert tarea["status"] == "pendiente"


@pytest.mark.parametrize("padre", [4, 5], ids=["completada", "pendiente"])
def test_ca304_mover_una_completada_no_mira_sus_descendientes(
    cliente_con_datos_anteriores, padre
):
    tarea = modificar_tarea(
        cliente_con_datos_anteriores,
        1,
        {"title": "T", "parent_id": padre, "status": "completada"},
    )

    assert tarea["parent_id"] == padre
    assert tarea["status"] == "completada"


# --- orden de los errores


def test_ca300_al_crear_se_avisa_antes_del_maximo_de_niveles(cliente):
    crear_cadena_completada(cliente, 10)

    respuesta = pedir_subtarea(cliente, 10)

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)


@pytest.mark.parametrize(
    "datos",
    [{}, {"status": "completada"}],
    ids=["sin status", "completada"],
)
def test_ca301_al_mover_se_avisa_antes_del_maximo_de_niveles(cliente, datos):
    crear_cadena_completada(cliente, 10)
    crear_con_estado(cliente, "pendiente")
    crear_con_estado(cliente, "pendiente", 11)

    respuesta = cliente.put(
        "/tasks/11", json={"title": "T", "parent_id": 10, **datos}
    )

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)


def test_ca302_el_ciclo_se_avisa_antes_que_el_padre_completado(cliente):
    crear_cadena_completada(cliente, 2)

    respuesta = pedir_mover(cliente, 1, 2)

    comprobar_error(respuesta, 409, FORMA_UN_CICLO)


def test_ca302_el_ciclo_se_avisa_antes_que_las_descendientes(cliente):
    crear_cadena(cliente, 2)

    respuesta = cliente.put(
        "/tasks/1",
        json={"title": "T", "parent_id": 2, "status": "completada"},
    )

    comprobar_error(respuesta, 409, FORMA_UN_CICLO)


def test_ca303_la_tarea_inexistente_se_avisa_antes(cliente):
    crear_con_estado(cliente, "completada")

    respuesta = pedir_mover(cliente, 999, 1)

    comprobar_error(respuesta, 404, "Tarea no encontrada")


# --- cambiar a la vez el padre y el estado


def test_ca305_mover_y_completar_a_un_padre_completado(cliente):
    crear_con_estado(cliente, "completada")
    crear_con_estado(cliente, "pendiente")

    tarea = modificar_tarea(
        cliente, 2, {"title": "T", "parent_id": 1, "status": "completada"}
    )

    assert tarea["parent_id"] == 1
    assert tarea["status"] == "completada"


def test_ca306_mover_y_reabrir_a_un_padre_completado_da_409(cliente):
    crear_con_estado(cliente, "completada")
    crear_con_estado(cliente, "completada")

    respuesta = cliente.put(
        "/tasks/2",
        json={"title": "T", "parent_id": 1, "status": "pendiente"},
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)


def test_ca307_mover_y_completar_mira_las_descendientes(cliente):
    crear_con_estado(cliente, "completada")
    crear_con_estado(cliente, "pendiente")
    crear_con_estado(cliente, "pendiente", 2)

    respuesta = cliente.put(
        "/tasks/2",
        json={"title": "T", "parent_id": 1, "status": "completada"},
    )

    comprobar_error(respuesta, 409, TIENE_SIN_COMPLETAR)


# --- modificar sin enviar el estado


def test_ca308_sin_status_y_con_el_mismo_padre_da_409(cliente):
    crear_cadena_completada(cliente, 2)

    respuesta = cliente.put(
        "/tasks/2", json={"title": "Nuevo", "parent_id": 1}
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)


def test_ca308_sin_status_y_con_otro_padre_completado_da_409(cliente):
    crear_con_estado(cliente, "completada")
    crear_con_estado(cliente, "completada")
    crear_con_estado(cliente, "completada", 1)

    respuesta = cliente.put(
        "/tasks/3", json={"title": "Nuevo", "parent_id": 2}
    )

    comprobar_error(respuesta, 409, PADRE_COMPLETADO)


def test_ca309_sin_status_ni_padre_se_reabre_como_principal(cliente):
    crear_cadena_completada(cliente, 2)

    tarea = modificar_tarea(cliente, 2, {"title": "Nuevo"})

    assert tarea == tarea_esperada(2, "Nuevo")
