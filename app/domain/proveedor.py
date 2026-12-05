"""Modelos de dominio para proveedores turísticos."""

from enum import Enum

from pydantic import BaseModel, Field


class TipoProveedor(str, Enum):
    HOSPEDAJE = "HOSPEDAJE"
    RESTAURANTE = "RESTAURANTE"
    RECREACION = "RECREACION"


class ProveedorCreate(BaseModel):
    nombreComercial: str = Field(..., min_length=2)
    documentoTributario: str = Field(..., min_length=1)
    correo: str | None = None
    telefono: str | None = None
    tipoProveedor: str
