"""Modelos y reglas de dominio para hospedajes y reservas.

Esta capa no importa FastAPI ni SQLAlchemy: solo define los contratos
de entrada y las validaciones propias del negocio.
"""

from datetime import date

from pydantic import BaseModel, Field


class ReservaHospedajeCreate(BaseModel):
    idUnidad: int = Field(..., gt=0, description="Identificador de la unidad")
    fechaEntrada: date = Field(..., description="Fecha de entrada (YYYY-MM-DD)")
    fechaSalida: date = Field(..., description="Fecha de salida (YYYY-MM-DD)")
    huespedes: int = Field(..., gt=0, description="Cantidad de huéspedes")


class ConsultaDisponibilidad(BaseModel):
    """Filtros de búsqueda de unidades disponibles."""

    ciudad: str | None = Field(default=None, description="Ciudad del hospedaje")
    fechaEntrada: date = Field(..., description="Fecha de entrada (YYYY-MM-DD)")
    fechaSalida: date = Field(..., description="Fecha de salida (YYYY-MM-DD)")
    huespedes: int = Field(..., gt=0, description="Cantidad de huéspedes")


def calcular_noches(entrada: date, salida: date) -> int:
    """Calcula las noches del periodo [entrada, salida)."""
    return (salida - entrada).days


def validar_periodo(entrada: date, salida: date) -> None:
    if salida <= entrada:
        raise ValueError("La salida debe ser posterior a la entrada")


def validar_entrada_no_pasada(entrada: date, hoy: date | None = None) -> None:
    """Regla de negocio: la entrada no puede ser anterior a hoy."""
    referencia = hoy or date.today()
    if entrada < referencia:
        raise ValueError("La fecha de entrada no puede ser pasada")
