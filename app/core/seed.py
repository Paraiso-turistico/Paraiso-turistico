"""Datos iniciales para poder probar las historias sin carga manual."""

import logging

from app.core.database import SesionLocal
from app.repository.models import Hospedaje, Proveedor, UnidadHospedaje
from app.repository.usuario_repository import usuario_repository

logger = logging.getLogger(__name__)

CORREO_CLIENTE_DEMO = "leidycamaron19@gmail.com"
CLAVE_CLIENTE_DEMO = "leidy!2026"
CORREO_ADMIN_DEMO = "admin@paraiso.com"
CLAVE_ADMIN_DEMO = "admin!2026"


def sembrar_datos_demo() -> None:
    db = SesionLocal()
    try:
        cliente = usuario_repository.crear_si_no_existe(
            db, CORREO_CLIENTE_DEMO, CLAVE_CLIENTE_DEMO, "CLIENTE"
        )
        admin = usuario_repository.crear_si_no_existe(
            db, CORREO_ADMIN_DEMO, CLAVE_ADMIN_DEMO, "ADMINISTRADOR"
        )

        # Si la base venía de la versión anterior, aseguramos cuentas activas.
        for usuario in (cliente, admin):
            if not usuario.activo:
                usuario.activo = True
        db.commit()

        proveedor = (
            db.query(Proveedor)
            .filter(Proveedor.documento_tributario == "900123456")
            .first()
        )
        if proveedor is None:
            proveedor = Proveedor(
                nombre_comercial="Hotel del Parque",
                documento_tributario="900123456",
                correo="reservas@hoteldelparque.com",
                telefono="6071234567",
                tipo_proveedor="HOSPEDAJE",
                estado="ACTIVO",
            )
            db.add(proveedor)
            db.commit()
            db.refresh(proveedor)

        hospedaje = (
            db.query(Hospedaje)
            .filter(Hospedaje.nombre == "Hotel del Parque")
            .first()
        )
        if hospedaje is None:
            # El id 11 se usa en los ejemplos de la documentación.
            hospedaje = (
                db.query(Hospedaje)
                .filter(Hospedaje.id_hospedaje == 11)
                .first()
            )
        if hospedaje is None:
            hospedaje = Hospedaje(
                id_hospedaje=11,
                id_proveedor=proveedor.id_proveedor,
                nombre="Hotel del Parque",
                ciudad="Bucaramanga",
                direccion="Calle 1 # 2-3",
                activo=True,
                publicado=True,
            )
            db.add(hospedaje)
            db.commit()
            db.refresh(hospedaje)

        unidades_demo = [
            {
                "id_unidad": 51,
                "nombre": "Habitación doble",
                "capacidad": 2,
                "precio_noche": 180000,
            },
            {
                "id_unidad": 52,
                "nombre": "Suite familiar",
                "capacidad": 4,
                "precio_noche": 250000,
            },
            {
                "id_unidad": 53,
                "nombre": "Habitación individual",
                "capacidad": 1,
                "precio_noche": 120000,
            },
        ]
        for datos in unidades_demo:
            existe = (
                db.query(UnidadHospedaje)
                .filter(UnidadHospedaje.id_unidad == datos["id_unidad"])
                .first()
            )
            if existe is None:
                db.add(
                    UnidadHospedaje(
                        id_unidad=datos["id_unidad"],
                        id_hospedaje=hospedaje.id_hospedaje,
                        nombre=datos["nombre"],
                        capacidad=datos["capacidad"],
                        precio_noche=datos["precio_noche"],
                        activa=True,
                        publicada=True,
                    )
                )
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("No se pudieron sembrar los datos demo")
    finally:
        db.close()
