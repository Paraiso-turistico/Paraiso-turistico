"""Capa API: consulta de disponibilidad de hospedaje."""

from datetime import date

from fastapi import APIRouter, HTTPException, Query

from app.domain.excepciones import PeriodoInvalidoError
from app.domain.hospedaje import ConsultaDisponibilidad
from app.domain.respuesta import Respuesta
from app.service.hospedaje_service import hospedaje_service

router = APIRouter(prefix="/api/v1/hospedajes", tags=["Hospedajes"])


@router.get(
    "/disponibilidad",
    response_model=Respuesta,
    summary="Consultar disponibilidad de hospedaje",
    description=(
        "Busca unidades publicadas y activas con capacidad suficiente para "
        "el periodo solicitado. El periodo se maneja como [entrada, salida), "
        "por lo que se permite entrar el día en que otro huésped sale. La "
        "consulta es de solo lectura y no bloquea recursos."
    ),
    responses={
        400: {"description": "Fechas inválidas, periodo inválido o huéspedes inválidos"},
        503: {"description": "Base de datos no disponible"},
    },
)
def consultar_disponibilidad(
    fechaEntrada: date = Query(
        ..., description="Fecha de entrada en formato YYYY-MM-DD"
    ),
    fechaSalida: date = Query(
        ..., description="Fecha de salida en formato YYYY-MM-DD"
    ),
    huespedes: int = Query(..., gt=0, description="Cantidad de huéspedes"),
    ciudad: str | None = Query(
        default=None, description="Ciudad del hospedaje (opcional)"
    ),
):
    filtros = ConsultaDisponibilidad(
        ciudad=ciudad,
        fechaEntrada=fechaEntrada,
        fechaSalida=fechaSalida,
        huespedes=huespedes,
    )

    try:
        data = hospedaje_service.consultar_disponibilidad(filtros)
    except PeriodoInvalidoError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return Respuesta(
        mensaje="Consulta de disponibilidad exitosa",
        data=data,
        success=True,
    )
