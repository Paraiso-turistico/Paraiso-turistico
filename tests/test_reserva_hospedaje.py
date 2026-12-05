"""Pruebas de la HU-005: crear reserva de hospedaje."""

from concurrent.futures import ThreadPoolExecutor

from tests.conftest import (
    CLAVE_ADMIN,
    CORREO_ADMIN,
    cabecera,
    iniciar_sesion,
)

DATOS_RESERVA = {
    "idUnidad": 51,
    "fechaEntrada": "2026-11-10",
    "fechaSalida": "2026-11-12",
    "huespedes": 2,
}


def test_crear_reserva_exitosa(cliente_api):
    token = iniciar_sesion(cliente_api)
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json=DATOS_RESERVA,
        headers=cabecera(token),
    )

    assert respuesta.status_code == 201, respuesta.text
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {"mensaje", "data", "success"}
    assert cuerpo["mensaje"] == "Reserva de hospedaje creada"
    assert cuerpo["success"] is True

    data = cuerpo["data"]
    assert set(data.keys()) == {
        "idReserva",
        "estado",
        "noches",
        "total",
        "moneda",
        "venceEn",
    }
    assert isinstance(data["idReserva"], str)
    assert data["estado"] == "PENDIENTE_DE_PAGO"
    assert data["noches"] == 2
    assert data["total"] == 360000
    assert data["moneda"] == "COP"
    assert data["venceEn"].endswith("-05:00")


def test_unidad_no_disponible_por_cruce(cliente_api):
    token = iniciar_sesion(cliente_api)
    primera = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json=DATOS_RESERVA,
        headers=cabecera(token),
    )
    assert primera.status_code == 201

    segunda = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json=DATOS_RESERVA,
        headers=cabecera(token),
    )
    assert segunda.status_code == 409
    assert segunda.json() == {
        "mensaje": "La unidad no está disponible para el periodo solicitado",
        "data": None,
        "success": False,
    }


def test_entrada_al_salir_de_otra_reserva_es_permitida(cliente_api):
    token = iniciar_sesion(cliente_api)
    cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json=DATOS_RESERVA,
        headers=cabecera(token),
    )
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={
            "idUnidad": 51,
            "fechaEntrada": "2026-11-12",
            "fechaSalida": "2026-11-14",
            "huespedes": 1,
        },
        headers=cabecera(token),
    )
    assert respuesta.status_code == 201


def test_huespedes_superan_capacidad(cliente_api):
    token = iniciar_sesion(cliente_api)
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={**DATOS_RESERVA, "huespedes": 3},
        headers=cabecera(token),
    )
    assert respuesta.status_code == 400
    assert respuesta.json()["success"] is False


def test_salida_no_posterior_a_entrada(cliente_api):
    token = iniciar_sesion(cliente_api)
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={
            **DATOS_RESERVA,
            "fechaEntrada": "2026-11-12",
            "fechaSalida": "2026-11-10",
        },
        headers=cabecera(token),
    )
    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "mensaje": "La salida debe ser posterior a la entrada",
        "data": None,
        "success": False,
    }


def test_unidad_inexistente(cliente_api):
    token = iniciar_sesion(cliente_api)
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={**DATOS_RESERVA, "idUnidad": 999999},
        headers=cabecera(token),
    )
    assert respuesta.status_code == 404
    assert respuesta.json()["success"] is False


def test_sin_token_devuelve_401(cliente_api):
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json=DATOS_RESERVA,
    )
    assert respuesta.status_code == 401
    assert respuesta.json() == {
        "mensaje": "No autenticado",
        "data": None,
        "success": False,
    }


def test_administrador_no_puede_crear_reserva(cliente_api):
    token = iniciar_sesion(cliente_api, CORREO_ADMIN, CLAVE_ADMIN)
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json=DATOS_RESERVA,
        headers=cabecera(token),
    )
    assert respuesta.status_code == 403
    assert respuesta.json()["success"] is False


def test_campo_obligatorio_ausente_devuelve_400(cliente_api):
    token = iniciar_sesion(cliente_api)
    datos = dict(DATOS_RESERVA)
    datos.pop("huespedes")
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json=datos,
        headers=cabecera(token),
    )
    assert respuesta.status_code == 400
    assert set(respuesta.json().keys()) == {"mensaje", "data", "success"}
    assert respuesta.json()["success"] is False


def test_tipo_incorrecto_devuelve_400(cliente_api):
    token = iniciar_sesion(cliente_api)
    respuesta = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={**DATOS_RESERVA, "huespedes": "dos"},
        headers=cabecera(token),
    )
    assert respuesta.status_code == 400
    assert respuesta.json()["success"] is False


def test_concurrencia_solo_una_reserva_gana(cliente_api):
    token = iniciar_sesion(cliente_api)
    datos = {
        "idUnidad": 51,
        "fechaEntrada": "2027-01-10",
        "fechaSalida": "2027-01-12",
        "huespedes": 2,
    }

    def enviar():
        return cliente_api.post(
            "/api/v1/reservas/hospedaje",
            json=datos,
            headers=cabecera(token),
        ).status_code

    with ThreadPoolExecutor(max_workers=2) as ejecutor:
        estados = list(ejecutor.map(lambda _: enviar(), range(2)))

    assert sorted(estados) == [201, 409]
