"""Capa API: endpoints de reservas de hospedaje."""

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import requiere_cliente
from app.domain.excepciones import (
    CapacidadExcedidaError,
    PeriodoInvalidoError,
    UnidadNoDisponibleError,
    UnidadNoEncontradaError,
)
from app.domain.hospedaje import ReservaHospedajeCreate
from app.domain.respuesta import Respuesta
from app.repository.models import Usuario
from app.service.hospedaje_service import hospedaje_service

router = APIRouter(prefix="/api/v1/reservas", tags=["Reservas de hospedaje"])


@router.post(
    "/hospedaje",
    status_code=status.HTTP_201_CREATED,
    response_model=Respuesta,
    summary="Crear reserva de hospedaje",
    description=(
        "Crea una reserva pendiente de pago con retención temporal. "
        "El cliente se toma del token de sesión, no del cuerpo. "
        "El total se calcula con la tarifa del servidor."
    ),
    responses={
        400: {"description": "Periodo inválido, capacidad excedida o datos inválidos"},
        401: {"description": "Falta el token o no es válido"},
        403: {"description": "El usuario no es un cliente"},
        404: {"description": "La unidad no existe o no está publicada"},
        409: {"description": "La unidad no está disponible para el periodo"},
        503: {"description": "Base de datos no disponible"},
    },
)
def crear_reserva_hospedaje(
    datos: ReservaHospedajeCreate,
    usuario: Usuario = Depends(requiere_cliente),
):
    try:
        data = hospedaje_service.crear_reserva(datos, usuario)
    except PeriodoInvalidoError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except CapacidadExcedidaError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except UnidadNoEncontradaError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except UnidadNoDisponibleError as error:
        raise HTTPException(status_code=409, detail=str(error))

    return Respuesta(
        mensaje="Reserva de hospedaje creada",
        data=data,
        success=True,
    )
