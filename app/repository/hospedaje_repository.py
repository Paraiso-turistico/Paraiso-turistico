"""Acceso a datos de hospedajes, unidades y reservas.

La creación de reservas se protege con un candado local y se revalida
la disponibilidad dentro de la transacción. En SQLite (una sola
instancia) esto evita sobreasignaciones ante solicitudes simultáneas.
"""

import threading

from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.core.database import SesionLocal
from app.domain.excepciones import (
    CapacidadExcedidaError,
    UnidadNoDisponibleError,
    UnidadNoEncontradaError,
)
from app.repository.models import Hospedaje, ReservaHospedaje, UnidadHospedaje

CANDADO_RESERVAS = threading.Lock()


class HospedajeRepository:
    def obtener_unidad(self, db: Session, id_unidad: int) -> UnidadHospedaje | None:
        return (
            db.query(UnidadHospedaje)
            .filter(UnidadHospedaje.id_unidad == id_unidad)
            .first()
        )

    def listar_unidades_activas(
        self, db: Session, ciudad: str | None = None
    ) -> list[UnidadHospedaje]:
        consulta = (
            db.query(UnidadHospedaje)
            .options(joinedload(UnidadHospedaje.hospedaje))
            .join(Hospedaje, UnidadHospedaje.id_hospedaje == Hospedaje.id_hospedaje)
            .filter(
                UnidadHospedaje.activa.is_(True),
                UnidadHospedaje.publicada.is_(True),
                Hospedaje.activo.is_(True),
                Hospedaje.publicado.is_(True),
            )
        )
        if ciudad:
            consulta = consulta.filter(
                func.lower(Hospedaje.ciudad) == ciudad.strip().lower()
            )
        return consulta.order_by(UnidadHospedaje.id_unidad).all()

    def listar_reservas_que_bloquean(
        self,
        db: Session,
        ids_unidades: list[int],
        fecha_entrada,
        fecha_salida,
        ahora_utc,
    ) -> list[ReservaHospedaje]:
        """Reservas confirmadas o con retención vigente que cruzan el periodo.

        Es una consulta de solo lectura: una retención vencida deja de
        bloquear sin necesidad de modificar su estado.
        """
        if not ids_unidades:
            return []

        return (
            db.query(ReservaHospedaje)
            .filter(
                ReservaHospedaje.id_unidad.in_(ids_unidades),
                ReservaHospedaje.fecha_entrada < fecha_salida,
                ReservaHospedaje.fecha_salida > fecha_entrada,
                or_(
                    ReservaHospedaje.estado == "CONFIRMADA",
                    (
                        (ReservaHospedaje.estado == "PENDIENTE_DE_PAGO")
                        & (ReservaHospedaje.vence_en > ahora_utc)
                    ),
                ),
            )
            .all()
        )

    def crear_reserva_si_disponible(
        self,
        *,
        id_cliente: int,
        id_unidad: int,
        fecha_entrada,
        fecha_salida,
        huespedes: int,
        noches: int,
        total: int,
        moneda: str,
        ahora_utc,
        vence_utc,
    ) -> ReservaHospedaje:
        """Revalida disponibilidad y guarda la reserva en una transacción."""
        db = SesionLocal()
        try:
            with CANDADO_RESERVAS:
                unidad = (
                    db.query(UnidadHospedaje)
                    .filter(UnidadHospedaje.id_unidad == id_unidad)
                    .first()
                )
                if unidad is None or not unidad.activa or not unidad.publicada:
                    raise UnidadNoEncontradaError("La unidad solicitada no existe")

                if huespedes > unidad.capacidad:
                    raise CapacidadExcedidaError(
                        "El número de huéspedes supera la capacidad de la unidad"
                    )

                # Las retenciones vencidas dejan de bloquear la unidad.
                db.query(ReservaHospedaje).filter(
                    ReservaHospedaje.estado == "PENDIENTE_DE_PAGO",
                    ReservaHospedaje.vence_en <= ahora_utc,
                ).update({ReservaHospedaje.estado: "VENCIDA"}, synchronize_session=False)
                db.flush()

                # Periodo [entrada, salida): se permite entrar el día que otro sale.
                conflicto = (
                    db.query(ReservaHospedaje)
                    .filter(
                        ReservaHospedaje.id_unidad == id_unidad,
                        ReservaHospedaje.fecha_entrada < fecha_salida,
                        ReservaHospedaje.fecha_salida > fecha_entrada,
                        or_(
                            ReservaHospedaje.estado == "CONFIRMADA",
                            (
                                (ReservaHospedaje.estado == "PENDIENTE_DE_PAGO")
                                & (ReservaHospedaje.vence_en > ahora_utc)
                            ),
                        ),
                    )
                    .first()
                )
                if conflicto is not None:
                    raise UnidadNoDisponibleError(
                        "La unidad no está disponible para el periodo solicitado"
                    )

                siguiente = (
                    db.query(func.max(ReservaHospedaje.id_reserva)).scalar() or 0
                ) + 1
                reserva = ReservaHospedaje(
                    id_reserva=siguiente,
                    codigo=f"H-{siguiente}",
                    id_cliente=id_cliente,
                    id_unidad=id_unidad,
                    fecha_entrada=fecha_entrada,
                    fecha_salida=fecha_salida,
                    huespedes=huespedes,
                    noches=noches,
                    total=total,
                    moneda=moneda,
                    estado="PENDIENTE_DE_PAGO",
                    creado_en=ahora_utc,
                    vence_en=vence_utc,
                )
                db.add(reserva)
                db.commit()
                db.refresh(reserva)
                return reserva
        except Exception:
            db.rollback()
            raise
        finally:
            db.close()


hospedaje_repository = HospedajeRepository()
