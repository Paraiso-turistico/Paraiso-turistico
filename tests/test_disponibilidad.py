"""Pruebas de la HU-004: consultar disponibilidad de hospedaje."""

from datetime import datetime

from app.core.database import SesionLocal
from app.repository.models import ReservaHospedaje, UnidadHospedaje
from tests.conftest import cabecera, iniciar_sesion

RUTA = "/api/v1/hospedajes/disponibilidad"
PARAMS_BUCARAMANGA = {
    "ciudad": "Bucaramanga",
    "fechaEntrada": "2026-11-10",
    "fechaSalida": "2026-11-12",
    "huespedes": 2,
}


def test_disponibilidad_exitosa_contrato(cliente_api):
    respuesta = cliente_api.get(RUTA, params=PARAMS_BUCARAMANGA)

    assert respuesta.status_code == 200, respuesta.text
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {"mensaje", "data", "success"}
    assert cuerpo["mensaje"] == "Consulta de disponibilidad exitosa"
    assert cuerpo["success"] is True

    data = cuerpo["data"]
    assert set(data.keys()) == {"resultados", "totalResultados"}
    assert data["totalResultados"] == 1
    assert len(data["resultados"]) == 1

    unidad = data["resultados"][0]
    assert set(unidad.keys()) == {
        "idUnidad",
        "idHospedaje",
        "nombre",
        "capacidad",
        "precioNoche",
        "noches",
        "totalEstimado",
        "moneda",
    }
    assert unidad == {
        "idUnidad": 51,
        "idHospedaje": 11,
        "nombre": "Hotel del Parque",
        "capacidad": 2,
        "precioNoche": 180000,
        "noches": 2,
        "totalEstimado": 360000,
        "moneda": "COP",
    }


def test_sin_coincidencias_devuelve_lista_vacia(cliente_api):
    respuesta = cliente_api.get(
        RUTA,
        params={**PARAMS_BUCARAMANGA, "ciudad": "Medellín"},
    )

    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["success"] is True
    assert cuerpo["data"] == {"resultados": [], "totalResultados": 0}


def test_ciudad_es_case_insensitive(cliente_api):
    respuesta = cliente_api.get(
        RUTA,
        params={**PARAMS_BUCARAMANGA, "ciudad": "bucaramanga"},
    )

    assert respuesta.status_code == 200
    ids = [unidad["idUnidad"] for unidad in respuesta.json()["data"]["resultados"]]
    assert ids == [51]


def test_filtra_por_capacidad(cliente_api):
    # Floridablanca tiene la suite (capacidad 4) y la individual (capacidad 1).
    respuesta = cliente_api.get(
        RUTA,
        params={
            "ciudad": "Floridablanca",
            "fechaEntrada": "2026-11-10",
            "fechaSalida": "2026-11-12",
            "huespedes": 2,
        },
    )

    assert respuesta.status_code == 200
    resultados = respuesta.json()["data"]["resultados"]
    assert [unidad["idUnidad"] for unidad in resultados] == [52]
    assert resultados[0]["capacidad"] == 4


def test_fecha_con_formato_invalido_devuelve_400(cliente_api):
    respuesta = cliente_api.get(
        RUTA,
        params={**PARAMS_BUCARAMANGA, "fechaEntrada": "10-11-2026"},
    )

    assert respuesta.status_code == 400
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {"mensaje", "data", "success"}
    assert cuerpo["success"] is False
    assert cuerpo["data"] is None


def test_salida_no_posterior_a_entrada_devuelve_400(cliente_api):
    respuesta = cliente_api.get(
        RUTA,
        params={
            **PARAMS_BUCARAMANGA,
            "fechaEntrada": "2026-11-12",
            "fechaSalida": "2026-11-10",
        },
    )

    assert respuesta.status_code == 400
    assert respuesta.json() == {
        "mensaje": "La salida debe ser posterior a la entrada",
        "data": None,
        "success": False,
    }


def test_huespedes_no_positivo_devuelve_400(cliente_api):
    respuesta = cliente_api.get(
        RUTA,
        params={**PARAMS_BUCARAMANGA, "huespedes": 0},
    )

    assert respuesta.status_code == 400
    assert respuesta.json()["success"] is False


def test_reserva_vigente_bloquea_la_unidad(cliente_api):
    token = iniciar_sesion(cliente_api)
    reserva = cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={
            "idUnidad": 51,
            "fechaEntrada": "2026-11-10",
            "fechaSalida": "2026-11-12",
            "huespedes": 2,
        },
        headers=cabecera(token),
    )
    assert reserva.status_code == 201

    respuesta = cliente_api.get(RUTA, params=PARAMS_BUCARAMANGA)

    assert respuesta.status_code == 200
    assert respuesta.json()["data"] == {"resultados": [], "totalResultados": 0}


def test_entrada_el_dia_de_salida_es_disponible(cliente_api):
    token = iniciar_sesion(cliente_api)
    cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={
            "idUnidad": 51,
            "fechaEntrada": "2026-11-10",
            "fechaSalida": "2026-11-12",
            "huespedes": 2,
        },
        headers=cabecera(token),
    )

    respuesta = cliente_api.get(
        RUTA,
        params={
            **PARAMS_BUCARAMANGA,
            "fechaEntrada": "2026-11-12",
            "fechaSalida": "2026-11-14",
        },
    )

    assert respuesta.status_code == 200
    ids = [unidad["idUnidad"] for unidad in respuesta.json()["data"]["resultados"]]
    assert ids == [51]


def test_retencion_vencida_no_bloquea(cliente_api):
    token = iniciar_sesion(cliente_api)
    cliente_api.post(
        "/api/v1/reservas/hospedaje",
        json={
            "idUnidad": 51,
            "fechaEntrada": "2026-11-10",
            "fechaSalida": "2026-11-12",
            "huespedes": 2,
        },
        headers=cabecera(token),
    )

    db = SesionLocal()
    try:
        db.query(ReservaHospedaje).filter(
            ReservaHospedaje.id_unidad == 51
        ).update(
            {ReservaHospedaje.vence_en: datetime(2020, 1, 1)},
            synchronize_session=False,
        )
        db.commit()
    finally:
        db.close()

    respuesta = cliente_api.get(RUTA, params=PARAMS_BUCARAMANGA)

    assert respuesta.status_code == 200
    assert respuesta.json()["data"]["totalResultados"] == 1


def test_unidad_no_publicada_no_aparece(cliente_api):
    db = SesionLocal()
    try:
        db.query(UnidadHospedaje).filter(
            UnidadHospedaje.id_unidad == 51
        ).update(
            {UnidadHospedaje.publicada: False},
            synchronize_session=False,
        )
        db.commit()
    finally:
        db.close()

    respuesta = cliente_api.get(RUTA, params=PARAMS_BUCARAMANGA)

    assert respuesta.status_code == 200
    assert respuesta.json()["data"] == {"resultados": [], "totalResultados": 0}
