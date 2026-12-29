"""Pruebas de `DELETE /tasks/{id}` (HU-07)."""

from tests.utilidades import (
    arrancar,
    crear_tarea,
    eliminar_con_guardado_fallido,
    eliminar_tarea,
    reiniciar,
)


def crear_varias(cliente, *titulos):
    """Crea una tarea por titulo y devuelve las respuestas."""
    return [crear_tarea(cliente, {"title": titulo}) for titulo in titulos]


# --- eliminacion correcta


def test_ca64_eliminar_da_204_sin_cuerpo(cliente):
    crear_varias(cliente, "A")

    respuesta = cliente.delete("/tasks/1")

    assert respuesta.status_code == 204
    assert respuesta.content == b""


def test_ca65_la_tarea_eliminada_no_se_lista(cliente):
    crear_varias(cliente, "A")
    eliminar_tarea(cliente, 1)

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == []


def test_ca66_consultar_la_tarea_eliminada_da_404(cliente):
    crear_varias(cliente, "A")
    eliminar_tarea(cliente, 1)

    respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Tarea no encontrada"}


def test_ca67_eliminar_no_cambia_las_demas(cliente):
    primera, _, tercera = crear_varias(cliente, "A", "B", "C")
    eliminar_tarea(cliente, 2)

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [primera, tercera]


# --- tarea inexistente


def test_ca68_eliminar_tarea_inexistente_da_404(cliente):
    crear_varias(cliente, "A")

    respuesta = cliente.delete("/tasks/999")

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Tarea no encontrada"}


def test_ca69_eliminar_dos_veces_da_404(cliente):
    crear_varias(cliente, "A")
    eliminar_tarea(cliente, 1)

    respuesta = cliente.delete("/tasks/1")

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Tarea no encontrada"}


def test_ca93_eliminar_con_id_no_entero_da_422(cliente):
    respuesta = cliente.delete("/tasks/abc")

    assert respuesta.status_code == 422


def test_ca120_eliminar_tarea_inexistente_no_cambia_el_fichero(
    cliente, ruta_db
):
    crear_varias(cliente, "A")
    contenido_previo = ruta_db.read_bytes()

    respuesta = cliente.delete("/tasks/999")

    assert respuesta.status_code == 404
    assert ruta_db.read_bytes() == contenido_previo


# --- el id no se reutiliza


def test_ca70_el_id_eliminado_no_se_reutiliza(cliente):
    crear_varias(cliente, "A", "B", "C")
    eliminar_tarea(cliente, 3)

    nueva = crear_tarea(cliente, {"title": "D"})

    assert nueva["id"] == 4


def test_ca71_el_id_eliminado_no_se_reutiliza_al_reiniciar():
    with arrancar() as cliente:
        crear_varias(cliente, "A", "B", "C")
        eliminar_tarea(cliente, 3)

    with reiniciar() as cliente:
        nueva = crear_tarea(cliente, {"title": "D"})

    assert nueva["id"] == 4


def test_ca72_la_eliminacion_se_conserva_al_reiniciar():
    with arrancar() as cliente:
        primera, segunda, _ = crear_varias(cliente, "A", "B", "C")
        eliminar_tarea(cliente, 3)

    with reiniciar() as cliente:
        respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == [primera, segunda]


# --- guardado fallido


def test_ca73_guardado_fallido_da_500_con_mensaje(cliente_sin_relanzar):
    crear_varias(cliente_sin_relanzar, "A", "B")

    respuesta = eliminar_con_guardado_fallido(cliente_sin_relanzar, 1)

    assert respuesta.status_code == 500
    # Un error no controlado tambien da 500, pero en texto plano.
    assert respuesta.headers["content-type"] == "application/json"
    assert respuesta.json() == {"detail": "No se ha podido eliminar la tarea"}


def test_ca74_guardado_fallido_no_elimina_la_tarea(cliente_sin_relanzar):
    primera, _ = crear_varias(cliente_sin_relanzar, "A", "B")
    fallida = eliminar_con_guardado_fallido(cliente_sin_relanzar, 1)
    assert fallida.status_code == 500

    respuesta = cliente_sin_relanzar.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == primera


def test_ca75_guardado_fallido_no_cambia_el_listado(cliente_sin_relanzar):
    creadas = crear_varias(cliente_sin_relanzar, "A", "B")
    fallida = eliminar_con_guardado_fallido(cliente_sin_relanzar, 1)
    assert fallida.status_code == 500

    respuesta = cliente_sin_relanzar.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == creadas


def test_ca76_guardado_fallido_no_cambia_el_fichero(
    cliente_sin_relanzar, ruta_db
):
    crear_varias(cliente_sin_relanzar, "A", "B")
    contenido_previo = ruta_db.read_bytes()

    fallida = eliminar_con_guardado_fallido(cliente_sin_relanzar, 1)

    assert fallida.status_code == 500
    assert ruta_db.read_bytes() == contenido_previo
