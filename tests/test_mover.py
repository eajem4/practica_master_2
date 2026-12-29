"""Pruebas de mover una tarea con `PUT /tasks/{id}` (HU-12)."""

import pytest

from tests.utilidades import (
    DEMASIADOS_NIVELES,
    FORMA_UN_CICLO,
    arrancar,
    comprobar_campos_incorrectos,
    comprobar_error,
    comprobar_padre_inexistente,
    crear_cadena,
    crear_subtarea,
    crear_tarea,
    modificar_con_guardado_fallido,
    mover_tarea,
    pedir_mover,
    reiniciar,
    tarea_esperada,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")

# Tarea que se mueve, padre nuevo y codigo, en una cadena de 10 niveles con
# la tarea 11 principal.
MOVIMIENTOS_RECHAZADOS = pytest.mark.parametrize(
    ("id_tarea", "padre", "codigo"),
    [
        pytest.param(11, 999, 422, id="padre inexistente"),
        pytest.param(1, 2, 409, id="ciclo"),
        pytest.param(11, 10, 409, id="demasiados niveles"),
    ],
)


def crear_dos_y_una_subtarea(cliente):
    """Crea las tareas 1 y 2, principales, y la 3, subtarea de la 1."""
    return [
        crear_tarea(cliente, {"title": "A"}),
        crear_tarea(cliente, {"title": "B"}),
        crear_subtarea(cliente, 1),
    ]


# --- movimiento correcto


def test_ca145_mover_a_otro_padre_da_200(cliente):
    crear_dos_y_una_subtarea(cliente)

    respuesta = pedir_mover(cliente, 3, 2)

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea_esperada(3, "T", padre=2)


def test_ca146_mover_no_cambia_las_demas_ni_las_descendientes(cliente):
    primera, segunda, _ = crear_dos_y_una_subtarea(cliente)
    cuarta = crear_subtarea(cliente, 3)
    mover_tarea(cliente, 3, 2)

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [
        primera,
        segunda,
        tarea_esperada(3, "T", padre=2),
        cuarta,
    ]


def test_ca147_el_movimiento_se_conserva_al_reiniciar():
    with arrancar() as cliente:
        crear_dos_y_una_subtarea(cliente)
        mover_tarea(cliente, 3, 2)

    with reiniciar() as cliente:
        respuesta = cliente.get("/tasks/3")

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea_esperada(3, "T", padre=2)


@pytest.mark.parametrize(
    "datos",
    [
        pytest.param({"title": "B"}, id="sin parent_id"),
        pytest.param({"title": "B", "parent_id": None}, id="parent_id nulo"),
    ],
)
def test_ca148_sin_padre_pasa_a_ser_principal(cliente, datos):
    crear_cadena(cliente, 2)

    respuesta = cliente.put("/tasks/2", json=datos)

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea_esperada(2, "B")


def test_ca149_modificar_con_el_mismo_padre_lo_conserva(cliente):
    crear_cadena(cliente, 2)

    respuesta = cliente.put(
        "/tasks/2", json={"title": "Nuevo", "parent_id": 1}
    )

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea_esperada(2, "Nuevo", padre=1)


# --- ciclos


@pytest.mark.parametrize("padre", [1, 2, 3])
def test_ca151_colgar_de_si_misma_o_de_una_descendiente_da_409(cliente, padre):
    crear_cadena(cliente, 3)

    respuesta = pedir_mover(cliente, 1, padre)

    comprobar_error(respuesta, 409, FORMA_UN_CICLO)


def test_ca155_el_ciclo_se_avisa_antes_que_los_niveles(cliente):
    crear_cadena(cliente, 10)

    respuesta = pedir_mover(cliente, 1, 10)

    comprobar_error(respuesta, 409, FORMA_UN_CICLO)


# --- maximo de niveles


def test_ca152_mover_al_nivel_11_da_409(cliente):
    crear_cadena(cliente, 10)
    crear_tarea(cliente, {"title": "K"})

    respuesta = pedir_mover(cliente, 11, 10)

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)


def test_ca153_una_subtarea_en_el_nivel_11_da_409(cliente):
    crear_cadena(cliente, 9)
    crear_tarea(cliente, {"title": "J"})
    crear_subtarea(cliente, 10)

    respuesta = pedir_mover(cliente, 10, 9)

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)


def test_ca154_una_subtarea_en_el_nivel_10_es_valida(cliente):
    crear_cadena(cliente, 8)
    crear_tarea(cliente, {"title": "I"})
    crear_subtarea(cliente, 9)

    respuesta = pedir_mover(cliente, 9, 8)

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea_esperada(9, "T", padre=8)


def test_ca202_cuenta_la_rama_mas_profunda(cliente):
    crear_cadena(cliente, 8)
    crear_tarea(cliente, {"title": "I"})
    for _ in range(3):
        crear_subtarea(cliente, 9)
    # Solo la rama de la subtarea central, la 11, llega al nivel 11.
    assert crear_subtarea(cliente, 11)["id"] == 13

    respuesta = pedir_mover(cliente, 9, 8)

    comprobar_error(respuesta, 409, DEMASIADOS_NIVELES)


# --- padre o tarea inexistentes y datos no validos


def test_ca150_mover_a_un_padre_inexistente_da_422(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = pedir_mover(cliente, 1, 999)

    comprobar_padre_inexistente(respuesta)


@pytest.mark.parametrize("padre", [998, 999])
def test_ca158_el_padre_se_comprueba_antes_que_la_tarea(cliente, padre):
    crear_tarea(cliente, {"title": "A"})

    respuesta = pedir_mover(cliente, 999, padre)

    comprobar_padre_inexistente(respuesta)


def test_ca159_sin_tarea_ni_padre_no_cambia_el_fichero(cliente, ruta_db):
    crear_tarea(cliente, {"title": "A"})
    contenido_previo = ruta_db.read_bytes()

    respuesta = pedir_mover(cliente, 999, 998)

    assert respuesta.status_code == 422
    assert ruta_db.read_bytes() == contenido_previo


def test_ca160_mover_una_tarea_inexistente_da_404(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = pedir_mover(cliente, 999, 1)

    comprobar_error(respuesta, 404, "Tarea no encontrada")


def test_ca200_la_tarea_se_comprueba_antes_que_los_niveles(cliente):
    crear_cadena(cliente, 10)

    respuesta = pedir_mover(cliente, 999, 10)

    comprobar_error(respuesta, 404, "Tarea no encontrada")


@pytest.mark.parametrize("padre", ["1", 1.0, True], ids=repr)
def test_ca161_padre_no_valido_da_422(cliente_sin_relanzar, padre):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})

    respuesta = cliente_sin_relanzar.put(
        "/tasks/2", json={"title": "B", "parent_id": padre}
    )

    comprobar_campos_incorrectos(respuesta, "parent_id")


def test_ca162_el_padre_no_se_comprueba_si_hay_otro_error(
    cliente_sin_relanzar,
):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})

    respuesta = cliente_sin_relanzar.put(
        "/tasks/1",
        json={"title": "B", "priority": "urgente", "parent_id": 999},
    )

    comprobar_campos_incorrectos(respuesta, "priority")


# --- efectos del rechazo


@MOVIMIENTOS_RECHAZADOS
def test_ca156_movimiento_rechazado_no_cambia_el_fichero(
    cliente, ruta_db, id_tarea, padre, codigo
):
    crear_cadena(cliente, 10)
    crear_tarea(cliente, {"title": "K"})
    contenido_previo = ruta_db.read_bytes()

    respuesta = pedir_mover(cliente, id_tarea, padre)

    assert respuesta.status_code == codigo
    assert ruta_db.read_bytes() == contenido_previo


@MOVIMIENTOS_RECHAZADOS
def test_ca157_movimiento_rechazado_no_cambia_las_tareas(
    cliente, id_tarea, padre, codigo
):
    creadas = crear_cadena(cliente, 10)
    creadas.append(crear_tarea(cliente, {"title": "K"}))
    rechazada = pedir_mover(cliente, id_tarea, padre)
    assert rechazada.status_code == codigo

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == creadas


def test_ca163_guardado_fallido_no_mueve_la_tarea(cliente_sin_relanzar):
    crear_dos_y_una_subtarea(cliente_sin_relanzar)
    fallida = modificar_con_guardado_fallido(
        cliente_sin_relanzar, 3, {"title": "T", "parent_id": 2}
    )
    assert fallida.status_code == 500

    respuesta = cliente_sin_relanzar.get("/tasks/3")

    assert respuesta.status_code == 200
    assert respuesta.json() == tarea_esperada(3, "S", padre=1)
