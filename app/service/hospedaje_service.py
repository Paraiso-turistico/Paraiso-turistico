"""Lógica de negocio para crear reservas de hospedaje."""

import os
from datetime import date, datetime, timedelta, timezone

from app.core.database import SesionLocal
from app.domain.excepciones import (
    CapacidadExcedidaError,
    PeriodoInvalidoError,
    UnidadNoDisponibleError,
    UnidadNoEncontradaError,
)
from app.domain.hospedaje import ReservaHospedajeCreate, calcular_noches, validar_periodo
from app.repository.hospedaje_repository import hospedaje_repository
from app.repository.models import Usuario

MONEDA = "COP"
RETENCION_MINUTOS = 15
ZONA_COLOMBIA = timezone(timedelta(hours=-5))
VALIDAR_ENTRADA_NO_PASADA = os.getenv("VALIDAR_ENTRADA_NO_PASADA", "false").lower() == "true"


class HospedajeService:
    def crear_reserva(
        self, datos: ReservaHospedajeCreate, usuario: Usuario
    ) -> dict:
        try:
            validar_periodo(datos.fechaEntrada, datos.fechaSalida)
        except ValueError as error:
            raise PeriodoInvalidoError(str(error)) from error

        # La regla existe, pero se puede desactivar para conservar los
        # ejemplos con fechas históricas de la documentación.
        if VALIDAR_ENTRADA_NO_PASADA and datos.fechaEntrada < date.today():
            raise PeriodoInvalidoError("La fecha de entrada no puede ser pasada")

        db = SesionLocal()
        try:
            unidad = hospedaje_repository.obtener_unidad(db, datos.idUnidad)
        finally:
            db.close()

        if unidad is None or not unidad.activa or not unidad.publicada:
            raise UnidadNoEncontradaError("La unidad solicitada no existe")

        if datos.huespedes > unidad.capacidad:
            raise CapacidadExcedidaError(
                "El número de huéspedes supera la capacidad de la unidad"
            )

        noches = calcular_noches(datos.fechaEntrada, datos.fechaSalida)
        total = int(unidad.precio_noche) * noches

        ahora_local = datetime.now(ZONA_COLOMBIA)
        vence_local = ahora_local + timedelta(minutes=RETENCION_MINUTOS)
        ahora_utc = ahora_local.astimezone(timezone.utc).replace(tzinfo=None)
        vence_utc = vence_local.astimezone(timezone.utc).replace(tzinfo=None)

        try:
            reserva = hospedaje_repository.crear_reserva_si_disponible(
                id_cliente=usuario.id_usuario,
                id_unidad=datos.idUnidad,
                fecha_entrada=datos.fechaEntrada,
                fecha_salida=datos.fechaSalida,
                huespedes=datos.huespedes,
                noches=noches,
                total=total,
                moneda=MONEDA,
                ahora_utc=ahora_utc,
                vence_utc=vence_utc,
            )
        except UnidadNoDisponibleError:
            raise
        except CapacidadExcedidaError:
            raise
        except UnidadNoEncontradaError:
            raise

        return {
            "idReserva": reserva.codigo,
            "estado": reserva.estado,
            "noches": reserva.noches,
            "total": reserva.total,
            "moneda": reserva.moneda,
            "venceEn": vence_local.isoformat(timespec="seconds"),
        }


hospedaje_service = HospedajeService()
