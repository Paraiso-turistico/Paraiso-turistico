"""Modelos de entrada y salida para autenticación."""

from pydantic import BaseModel, Field


class Credenciales(BaseModel):
    correo: str = Field(..., description="Correo registrado del usuario")
    contrasena: str = Field(..., description="Contraseña del usuario")


class NuevoUsuario(BaseModel):
    correo: str = Field(..., description="Correo del nuevo usuario")
    contrasena: str = Field(..., description="Contraseña del nuevo usuario")
    rol: str = Field(default="CLIENTE", description="CLIENTE o ADMINISTRADOR")
