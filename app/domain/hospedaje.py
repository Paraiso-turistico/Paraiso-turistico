"""Modelos y reglas de dominio para reservas de hospedaje.

Esta capa no importa FastAPI ni SQLAlchemy: solo define el contrato
de entrada y las validaciones propias del negocio.
"""

from datetime import date

from pydantic import BaseModel, Field


class ReservaHospedajeCreate(BaseModel):
    idUnidad: int = Field(..., gt=0, description="Identificador de la unidad")
    fechaEntrada: date = Field(..., description="Fecha de entrada (YYYY-MM-DD)")
    fechaSalida: date = Field(..., description="Fecha de salida (YYYY-MM-DD)")
    huespedes: int = Field(..., gt=0, description="Cantidad de huéspedes")


def calcular_noches(entrada: date, salida: date) -> int:
    """Calcula las noches del periodo [entrada, salida)."""
    return (salida - entrada).days


def validar_periodo(entrada: date, salida: date) -> None:
    if salida <= entrada:
        raise ValueError("La salida debe ser posterior a la entrada")
