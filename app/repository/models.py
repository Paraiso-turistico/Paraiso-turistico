"""Modelos ORM de Paraíso Turístico.

Se centralizan aquí para que todas las capas compartan el mismo
metadata de SQLAlchemy y no se creen tablas duplicadas.
"""

from datetime import datetime

from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import relationship

from app.core.database import Base


class Usuario(Base):
    __tablename__ = "usuario"

    id_usuario = Column(Integer, primary_key=True, autoincrement=True)
    correo = Column(String(150), nullable=False, unique=True, index=True)
    contrasena_hash = Column(String(200), nullable=False)
    rol = Column(String(30), nullable=False)
    activo = Column(Boolean, nullable=False, default=True)


class Sesion(Base):
    __tablename__ = "sesion"

    id_sesion = Column(Integer, primary_key=True, autoincrement=True)
    token = Column(String(200), nullable=False, unique=True, index=True)
    id_usuario = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    rol = Column(String(30), nullable=False)
    creado_en = Column(DateTime, nullable=False, default=datetime.utcnow)
    expira_en = Column(DateTime, nullable=False)
    activa = Column(Boolean, nullable=False, default=True)

    usuario = relationship("Usuario")


class Proveedor(Base):
    __tablename__ = "proveedor"

    id_proveedor = Column(Integer, primary_key=True, autoincrement=True)
    nombre_comercial = Column(String(200), nullable=False)
    documento_tributario = Column(String(50), nullable=False, unique=True)
    correo = Column(String(150))
    telefono = Column(String(50))
    tipo_proveedor = Column(String(30), nullable=False)
    estado = Column(String(20), nullable=False, default="ACTIVO")


class Hospedaje(Base):
    __tablename__ = "hospedaje"

    id_hospedaje = Column(Integer, primary_key=True, autoincrement=True)
    id_proveedor = Column(Integer, ForeignKey("proveedor.id_proveedor"), nullable=False)
    nombre = Column(String(200), nullable=False)
    ciudad = Column(String(100), nullable=False)
    direccion = Column(String(200))
    activo = Column(Boolean, nullable=False, default=True)
    publicado = Column(Boolean, nullable=False, default=True)


class UnidadHospedaje(Base):
    __tablename__ = "unidad_hospedaje"

    id_unidad = Column(Integer, primary_key=True, autoincrement=True)
    id_hospedaje = Column(Integer, ForeignKey("hospedaje.id_hospedaje"), nullable=False)
    nombre = Column(String(120), nullable=False)
    capacidad = Column(Integer, nullable=False)
    precio_noche = Column(Integer, nullable=False)
    activa = Column(Boolean, nullable=False, default=True)
    publicada = Column(Boolean, nullable=False, default=True)

    hospedaje = relationship("Hospedaje")


class ReservaHospedaje(Base):
    __tablename__ = "reserva_hospedaje"

    id_reserva = Column(Integer, primary_key=True, autoincrement=True)
    codigo = Column(String(30), nullable=False, unique=True)
    id_cliente = Column(Integer, ForeignKey("usuario.id_usuario"), nullable=False)
    id_unidad = Column(Integer, ForeignKey("unidad_hospedaje.id_unidad"), nullable=False)
    fecha_entrada = Column(Date, nullable=False)
    fecha_salida = Column(Date, nullable=False)
    huespedes = Column(Integer, nullable=False)
    noches = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)
    moneda = Column(String(10), nullable=False, default="COP")
    estado = Column(String(30), nullable=False, default="PENDIENTE_DE_PAGO")
    creado_en = Column(DateTime, nullable=False, default=datetime.utcnow)
    vence_en = Column(DateTime, nullable=False, index=True)

    unidad = relationship("UnidadHospedaje")
