"""Pruebas de la HU-003: iniciar sesión."""

from tests.conftest import (
    CLAVE_ADMIN,
    CLAVE_CLIENTE,
    CORREO_ADMIN,
    CORREO_CLIENTE,
    cabecera,
    iniciar_sesion,
)


def test_login_exitoso_contrato(cliente_api):
    respuesta = cliente_api.post(
        "/api/v1/auth/login",
        json={"correo": CORREO_CLIENTE, "contrasena": CLAVE_CLIENTE},
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()

    assert set(cuerpo.keys()) == {"mensaje", "data", "success"}
    assert cuerpo["mensaje"] == "Inicio de sesión exitoso"
    assert cuerpo["success"] is True
    assert set(cuerpo["data"].keys()) == {
        "token",
        "tipo",
        "expiraEnSegundos",
        "usuario",
    }
    assert cuerpo["data"]["tipo"] == "Bearer"
    assert cuerpo["data"]["expiraEnSegundos"] == 3600
    assert set(cuerpo["data"]["usuario"].keys()) == {"idUsuario", "rol"}
    assert cuerpo["data"]["usuario"]["rol"] == "CLIENTE"
    assert "contrasena" not in respuesta.text
    assert "hash" not in respuesta.text.lower()


def test_login_contrasena_invalida(cliente_api):
    respuesta = cliente_api.post(
        "/api/v1/auth/login",
        json={"correo": CORREO_CLIENTE, "contrasena": "no-es-la-clave"},
    )
    assert respuesta.status_code == 401
    assert respuesta.json() == {
        "mensaje": "Credenciales inválidas",
        "data": None,
        "success": False,
    }


def test_login_correo_inexistente_no_revela_informacion(cliente_api):
    respuesta = cliente_api.post(
        "/api/v1/auth/login",
        json={"correo": "nadie@ejemplo.com", "contrasena": "x"},
    )
    assert respuesta.status_code == 401
    assert respuesta.json()["mensaje"] == "Credenciales inválidas"


def test_login_campos_vacios(cliente_api):
    respuesta = cliente_api.post(
        "/api/v1/auth/login",
        json={"correo": "  ", "contrasena": "  "},
    )
    assert respuesta.status_code == 400
    assert respuesta.json()["success"] is False


def test_token_sirve_para_endpoint_protegido(cliente_api):
    token = iniciar_sesion(cliente_api, CORREO_ADMIN, CLAVE_ADMIN)
    respuesta = cliente_api.get(
        "/api/v1/admin/proveedores",
        headers=cabecera(token),
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["success"] is True


def test_token_invalido_es_rechazado(cliente_api):
    respuesta = cliente_api.get(
        "/api/v1/admin/proveedores",
        headers=cabecera("token-que-no-existe"),
    )
    assert respuesta.status_code == 401
    assert respuesta.json()["mensaje"] == "No autenticado"
