"""Pruebas de `DELETE /tasks/{id}` con `cascade` (HU-15)."""

import pytest

from tests.utilidades import (
    TIENE_SUBTAREAS,
    arrancar,
    comprobar_error,
    comprobar_formato_de_errores,
    crear_arbol,
    crear_cadena,
    crear_tarea,
    limite_de_escritura,
    reiniciar,
)

pytestmark = pytest.mark.usefixtures("limite_de_tiempo")


def pedir_cascada(cliente, id_tarea, valor="true"):
    """Pide eliminar con ese valor de `cascade` y devuelve la respuesta."""
    return cliente.delete(f"/tasks/{id_tarea}?cascade={valor}")


def eliminar_en_cascada(cliente, id_tarea):
    """Elimina en cascada y comprueba el 204."""
    respuesta = pedir_cascada(cliente, id_tarea)
    assert respuesta.status_code == 204, respuesta.text


def pedir_cascada_con_guardado_fallido(cliente, id_tarea):
    """Pide una cascada cuyo guardado falla y devuelve la respuesta."""
    with limite_de_escritura(1):
        return pedir_cascada(cliente, id_tarea)


# --- eliminacion correcta


def test_ca169_eliminar_en_cascada_da_204_sin_cuerpo(cliente):
    crear_arbol(cliente)

    respuesta = pedir_cascada(cliente, 1)

    assert respuesta.status_code == 204
    assert respuesta.content == b""
    # Sin esto, la prueba pasaria aunque se ignorara `cascade`.
    assert cliente.get("/tasks/4").status_code == 404


def test_ca170_se_eliminan_todas_las_descendientes(cliente):
    quinta = crear_arbol(cliente)[4]
    eliminar_en_cascada(cliente, 1)

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [quinta]


def test_ca171_no_cambian_el_padre_ni_las_hermanas(cliente):
    primera, _, tercera, _, quinta = crear_arbol(cliente)
    eliminar_en_cascada(cliente, 2)

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [primera, tercera, quinta]


def test_ca172_la_cascada_se_conserva_al_reiniciar():
    with arrancar() as cliente:
        quinta = crear_arbol(cliente)[4]
        eliminar_en_cascada(cliente, 1)

    with reiniciar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [quinta]


def test_ca173_cascada_en_una_tarea_sin_subtareas_da_204(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = pedir_cascada(cliente, 1)

    assert respuesta.status_code == 204
    assert respuesta.content == b""


# --- valores de cascade


@pytest.mark.parametrize("valor", ["1", "yes", "y", "on", "t", "TRUE"])
def test_ca185_valores_que_equivalen_a_true(cliente, valor):
    crear_cadena(cliente, 2)

    respuesta = pedir_cascada(cliente, 1, valor)

    assert respuesta.status_code == 204
    assert respuesta.content == b""
    # Sin esto, la prueba pasaria aunque se ignorara `cascade`.
    assert cliente.get("/tasks").json() == []


@pytest.mark.parametrize(
    "valor", ["false", "0", "no", "n", "off", "f", "FALSE"]
)
def test_ca174_valores_que_equivalen_a_false_dan_409(cliente, valor):
    crear_cadena(cliente, 2)

    respuesta = pedir_cascada(cliente, 1, valor)

    comprobar_error(respuesta, 409, TIENE_SUBTAREAS)


@pytest.mark.parametrize(
    "valor", ["abc", pytest.param("", id="vacio")]
)
def test_ca182_valor_no_valido_da_422(cliente, valor):
    crear_cadena(cliente, 2)

    respuesta = pedir_cascada(cliente, 1, valor)

    errores = comprobar_formato_de_errores(respuesta)
    assert [error["loc"] for error in errores] == [["query", "cascade"]]


def test_ca183_valor_no_valido_no_cambia_el_fichero(cliente, ruta_db):
    crear_cadena(cliente, 2)
    contenido_previo = ruta_db.read_bytes()

    respuesta = pedir_cascada(cliente, 1, "abc")

    assert respuesta.status_code == 422
    assert ruta_db.read_bytes() == contenido_previo


def test_ca184_valor_no_valido_en_tarea_inexistente_da_422(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = pedir_cascada(cliente, 999, "abc")

    assert respuesta.status_code == 422


# --- tarea inexistente


def test_ca175_cascada_en_tarea_inexistente_da_404(cliente):
    crear_arbol(cliente)

    respuesta = pedir_cascada(cliente, 999)

    comprobar_error(respuesta, 404, "Tarea no encontrada")


def test_ca176_cascada_en_tarea_inexistente_no_cambia_el_fichero(
    cliente, ruta_db
):
    crear_arbol(cliente)
    contenido_previo = ruta_db.read_bytes()

    respuesta = pedir_cascada(cliente, 999)

    assert respuesta.status_code == 404
    assert ruta_db.read_bytes() == contenido_previo


# --- guardado fallido


def test_ca177_guardado_fallido_da_500_con_mensaje(cliente_sin_relanzar):
    crear_arbol(cliente_sin_relanzar)

    respuesta = pedir_cascada_con_guardado_fallido(cliente_sin_relanzar, 1)

    assert respuesta.status_code == 500
    # Un error no controlado tambien da 500, pero en texto plano.
    assert respuesta.headers["content-type"] == "application/json"
    assert respuesta.json() == {"detail": "No se ha podido eliminar la tarea"}


def test_ca178_guardado_fallido_no_elimina_ninguna(cliente_sin_relanzar):
    creadas = crear_arbol(cliente_sin_relanzar)
    fallida = pedir_cascada_con_guardado_fallido(cliente_sin_relanzar, 1)
    assert fallida.status_code == 500

    respuesta = cliente_sin_relanzar.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == creadas


def test_ca179_guardado_fallido_no_cambia_el_fichero(
    cliente_sin_relanzar, ruta_db
):
    crear_arbol(cliente_sin_relanzar)
    contenido_previo = ruta_db.read_bytes()

    fallida = pedir_cascada_con_guardado_fallido(cliente_sin_relanzar, 1)

    assert fallida.status_code == 500
    assert ruta_db.read_bytes() == contenido_previo


# --- los id no se reutilizan


def test_ca180_los_id_eliminados_no_se_reutilizan(cliente):
    crear_cadena(cliente, 3)
    eliminar_en_cascada(cliente, 1)
    # Sin esto, la prueba pasaria aunque se ignorara `cascade`.
    assert cliente.get("/tasks").json() == []

    nueva = crear_tarea(cliente, {"title": "D"})

    assert nueva["id"] == 4


def test_ca181_los_id_eliminados_no_se_reutilizan_al_reiniciar():
    with arrancar() as cliente:
        crear_cadena(cliente, 3)
        eliminar_en_cascada(cliente, 1)

    with reiniciar() as cliente:
        # Sin esto, la prueba pasaria aunque se ignorara `cascade`.
        assert cliente.get("/tasks").json() == []
        nueva = crear_tarea(cliente, {"title": "D"})

    assert nueva["id"] == 4
