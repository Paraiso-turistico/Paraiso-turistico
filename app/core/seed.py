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


def _obtener_o_crear_hospedaje(
    db, *, id_hospedaje, id_proveedor, nombre, ciudad, direccion
) -> Hospedaje:
    hospedaje = (
        db.query(Hospedaje).filter(Hospedaje.nombre == nombre).first()
    )
    if hospedaje is None:
        # Los ids 11 y 12 se usan en los ejemplos de la documentación.
        hospedaje = (
            db.query(Hospedaje)
            .filter(Hospedaje.id_hospedaje == id_hospedaje)
            .first()
        )
    if hospedaje is None:
        hospedaje = Hospedaje(
            id_hospedaje=id_hospedaje,
            id_proveedor=id_proveedor,
            nombre=nombre,
            ciudad=ciudad,
            direccion=direccion,
            activo=True,
            publicado=True,
        )
        db.add(hospedaje)
        db.commit()
        db.refresh(hospedaje)
    return hospedaje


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

        hospedaje = _obtener_o_crear_hospedaje(
            db,
            id_hospedaje=11,
            id_proveedor=proveedor.id_proveedor,
            nombre="Hotel del Parque",
            ciudad="Bucaramanga",
            direccion="Calle 1 # 2-3",
        )
        hospedaje_rio = _obtener_o_crear_hospedaje(
            db,
            id_hospedaje=12,
            id_proveedor=proveedor.id_proveedor,
            nombre="Cabañas del Río",
            ciudad="Floridablanca",
            direccion="Km 3 vía al río",
        )

        unidades_demo = [
            {
                "id_unidad": 51,
                "id_hospedaje": hospedaje.id_hospedaje,
                "nombre": "Habitación doble",
                "capacidad": 2,
                "precio_noche": 180000,
            },
            {
                "id_unidad": 52,
                "id_hospedaje": hospedaje_rio.id_hospedaje,
                "nombre": "Suite familiar",
                "capacidad": 4,
                "precio_noche": 250000,
            },
            {
                "id_unidad": 53,
                "id_hospedaje": hospedaje_rio.id_hospedaje,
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
                        id_hospedaje=datos["id_hospedaje"],
                        nombre=datos["nombre"],
                        capacidad=datos["capacidad"],
                        precio_noche=datos["precio_noche"],
                        activa=True,
                        publicada=True,
                    )
                )
            elif datos["id_unidad"] in (52, 53) and existe.id_hospedaje == 11:
                # Migra las unidades demo que antes pertenecían al hotel de
                # Bucaramanga, para que la consulta del ejemplo devuelva solo
                # la unidad 51.
                existe.id_hospedaje = datos["id_hospedaje"]
        db.commit()
    except Exception:
        db.rollback()
        logger.exception("No se pudieron sembrar los datos demo")
    finally:
        db.close()
