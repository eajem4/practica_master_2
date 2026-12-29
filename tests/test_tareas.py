"""Pruebas de los endpoints de tareas (/tasks)."""

from tests.utilidades import (
    TODOS_LOS_DATOS,
    VALORES_POR_DEFECTO,
    comprobar_formato_de_errores,
    crear_tarea,
    enviar_con_guardado_fallido,
    leer_fichero_de_datos,
    limite_de_escritura,
)

# --- alta


def test_ca01_crear_solo_con_titulo_aplica_valores_por_defecto(cliente):
    tarea = crear_tarea(cliente, {"title": "Preparar informe"})

    tarea.pop("id")
    assert tarea == {"title": "Preparar informe", **VALORES_POR_DEFECTO}


def test_ca02_crear_solo_con_titulo_guarda_la_tarea_en_el_fichero(cliente, ruta_db):
    crear_tarea(cliente, {"title": "Preparar informe"})

    assert leer_fichero_de_datos(ruta_db) == {
        "ultimo_id": 1,
        "tareas": [
            {"id": 1, "title": "Preparar informe", **VALORES_POR_DEFECTO}
        ],
    }


def test_ca03_crear_con_todos_los_datos_devuelve_los_valores_enviados(cliente):
    tarea = crear_tarea(cliente, TODOS_LOS_DATOS)

    tarea.pop("id")
    assert tarea == {**TODOS_LOS_DATOS, "parent_id": None}


def test_ca04_crear_da_201_con_los_ocho_campos_e_id_1(cliente):
    respuesta = cliente.post("/tasks", json={"title": "Preparar informe"})

    assert respuesta.status_code == 201
    tarea = respuesta.json()
    assert set(tarea) == {
        "id",
        "title",
        "description",
        "priority",
        "effort_hours",
        "status",
        "assigned_to",
        "parent_id",
    }
    assert tarea["id"] == 1


def test_ca05_dos_altas_seguidas_reciben_id_1_y_2(cliente):
    primera = crear_tarea(cliente, {"title": "A"})
    segunda = crear_tarea(cliente, {"title": "B"})

    assert [primera["id"], segunda["id"]] == [1, 2]


def test_ca06_crear_sin_titulo_da_422(cliente):
    respuesta = cliente.post("/tasks", json={"description": "Sin título"})

    assert respuesta.status_code == 422
    # Formato estandar de FastAPI: el unico error es el del titulo que falta.
    assert [error["loc"] for error in respuesta.json()["detail"]] == [
        ["body", "title"]
    ]


def test_ca07_alta_rechazada_no_cambia_el_fichero(cliente, ruta_db):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.post("/tasks", json={"description": "Sin título"})

    assert respuesta.status_code == 422
    assert leer_fichero_de_datos(ruta_db) == {
        "ultimo_id": 1,
        "tareas": [{"id": 1, "title": "A", **VALORES_POR_DEFECTO}],
    }


def test_ca08_alta_rechazada_no_consume_id(cliente):
    crear_tarea(cliente, {"title": "A"})
    rechazada = cliente.post("/tasks", json={"description": "Sin título"})
    assert rechazada.status_code == 422

    nueva = crear_tarea(cliente, {"title": "B"})

    assert nueva["id"] == 2


def test_ca15_crear_otra_tarea_conserva_la_anterior_en_el_fichero(cliente, ruta_db):
    crear_tarea(cliente, {"title": "A"})

    crear_tarea(cliente, TODOS_LOS_DATOS)

    contenido = leer_fichero_de_datos(ruta_db)
    assert set(contenido) == {"ultimo_id", "tareas"}
    assert contenido["ultimo_id"] == 2
    # La spec no fija el orden dentro del fichero: se compara por id.
    assert sorted(contenido["tareas"], key=lambda tarea: tarea["id"]) == [
        {"id": 1, "title": "A", **VALORES_POR_DEFECTO},
        {"id": 2, **TODOS_LOS_DATOS, "parent_id": None},
    ]


def test_ca16_guardado_fallido_da_500_con_mensaje(cliente_sin_relanzar, ruta_db):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})

    respuesta = enviar_con_guardado_fallido(
        cliente_sin_relanzar, ruta_db, {"title": "C"}
    )

    assert respuesta.status_code == 500
    # Un error no controlado tambien da 500, pero en texto plano.
    assert respuesta.headers["content-type"] == "application/json"
    assert respuesta.json() == {"detail": "No se ha podido guardar la tarea"}


def test_ca17_guardado_fallido_no_cambia_el_fichero(cliente_sin_relanzar, ruta_db):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})
    contenido_previo = ruta_db.read_bytes()

    fallida = enviar_con_guardado_fallido(
        cliente_sin_relanzar, ruta_db, {"title": "C"}
    )

    assert fallida.status_code == 500
    assert ruta_db.read_bytes() == contenido_previo


def test_ca18_guardado_fallido_no_cambia_el_listado(cliente_sin_relanzar, ruta_db):
    creadas = [
        crear_tarea(cliente_sin_relanzar, {"title": titulo}) for titulo in ("A", "B")
    ]
    fallida = enviar_con_guardado_fallido(
        cliente_sin_relanzar, ruta_db, {"title": "C"}
    )
    assert fallida.status_code == 500

    respuesta = cliente_sin_relanzar.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == creadas


def test_ca19_tarea_con_guardado_fallido_no_existe(cliente_sin_relanzar, ruta_db):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})
    fallida = enviar_con_guardado_fallido(
        cliente_sin_relanzar, ruta_db, {"title": "C"}
    )
    assert fallida.status_code == 500

    respuesta = cliente_sin_relanzar.get("/tasks/3")

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Tarea no encontrada"}


def test_ca20_guardado_fallido_no_consume_id(cliente_sin_relanzar, ruta_db):
    crear_tarea(cliente_sin_relanzar, {"title": "A"})
    crear_tarea(cliente_sin_relanzar, {"title": "B"})
    fallida = enviar_con_guardado_fallido(
        cliente_sin_relanzar, ruta_db, {"title": "C"}
    )
    assert fallida.status_code == 500

    nueva = crear_tarea(cliente_sin_relanzar, {"title": "D"})

    assert nueva["id"] == 3


def test_ca104_guardado_fallido_sin_fichero_no_lo_crea(
    cliente_sin_relanzar, ruta_db
):
    assert not ruta_db.exists()

    # Sin fichero no hay un tamano actual: el limite es 1 byte (seccion 8).
    with limite_de_escritura(1):
        respuesta = cliente_sin_relanzar.post("/tasks", json={"title": "A"})

    assert respuesta.status_code == 500
    assert not ruta_db.exists()


# --- consulta


def test_ca09_consultar_tarea_devuelve_todos_sus_datos(cliente):
    crear_tarea(cliente, TODOS_LOS_DATOS)

    respuesta = cliente.get("/tasks/1")

    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "id": 1,
        **TODOS_LOS_DATOS,
        "parent_id": None,
    }


def test_ca10_consultar_devuelve_solo_la_tarea_pedida(cliente):
    for titulo in ("A", "B", "C"):
        crear_tarea(cliente, {"title": titulo})

    respuesta = cliente.get("/tasks/2")

    assert respuesta.status_code == 200
    assert respuesta.json() == {"id": 2, "title": "B", **VALORES_POR_DEFECTO}


def test_ca11_consultar_tarea_inexistente_da_404(cliente):
    crear_tarea(cliente, {"title": "A"})

    respuesta = cliente.get("/tasks/999")

    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "Tarea no encontrada"}


def test_ca12_consultar_con_id_no_entero_da_422(cliente):
    respuesta = cliente.get("/tasks/abc")

    assert respuesta.status_code == 422


def test_ca103_error_del_id_tiene_el_formato_acordado(cliente):
    respuesta = cliente.get("/tasks/abc")

    errores = comprobar_formato_de_errores(respuesta)
    assert [error["loc"] for error in errores] == [["path", "id"]]


# --- listado


def test_ca13_listar_devuelve_todas_las_tareas_en_orden_de_id(cliente):
    creadas = [
        crear_tarea(cliente, datos)
        for datos in ({"title": "A"}, {"title": "B"}, TODOS_LOS_DATOS)
    ]

    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    tareas = respuesta.json()
    assert [tarea["id"] for tarea in tareas] == [1, 2, 3]
    assert tareas == creadas


def test_ca14_listar_sin_tareas_devuelve_lista_vacia(cliente):
    respuesta = cliente.get("/tasks")

    assert respuesta.status_code == 200
    assert respuesta.json() == []
