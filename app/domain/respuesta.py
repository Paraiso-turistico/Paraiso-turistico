"""Contrato de respuesta común para todos los endpoints."""

from typing import Any

from pydantic import BaseModel


class Respuesta(BaseModel):
    mensaje: str
    data: Any | None = None
    success: bool
