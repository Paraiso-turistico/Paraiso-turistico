"""Configuración de pruebas: base de datos temporal y cliente FastAPI."""

import os
from pathlib import Path

RUTA_BD_PRUEBAS = Path(__file__).resolve().parent / "test_paraiso.db"
if RUTA_BD_PRUEBAS.exists():
    RUTA_BD_PRUEBAS.unlink()

os.environ["DATABASE_URL"] = f"sqlite:///{RUTA_BD_PRUEBAS.as_posix()}"
os.environ["VALIDAR_ENTRADA_NO_PASADA"] = "false"

import pytest
from fastapi.testclient import TestClient

from app.core.database import Base, motor
from app.core.seed import sembrar_datos_demo
from app.main import app

CORREO_CLIENTE = "leidycamaron19@gmail.com"
CLAVE_CLIENTE = "leidy!2026"
CORREO_ADMIN = "admin@paraiso.com"
CLAVE_ADMIN = "admin!2026"


@pytest.fixture()
def cliente_api():
    Base.metadata.drop_all(bind=motor)
    Base.metadata.create_all(bind=motor)
    sembrar_datos_demo()
    with TestClient(app) as cliente:
        yield cliente


def iniciar_sesion(cliente, correo=CORREO_CLIENTE, contrasena=CLAVE_CLIENTE):
    respuesta = cliente.post(
        "/api/v1/auth/login",
        json={"correo": correo, "contrasena": contrasena},
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["data"]["token"]


def cabecera(token):
    return {"Authorization": f"Bearer {token}"}
