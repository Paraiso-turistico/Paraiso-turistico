"""Configuración compartida de la base de datos.

Todas las capas usan el mismo motor y la misma sesión para evitar
duplicar conexiones (como ocurría con auth.py y proveedor.py).
"""

import os

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

# En producción se puede cambiar con la variable de entorno DATABASE_URL.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./paraiso.db")

_conectar_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

motor = create_engine(
    DATABASE_URL,
    connect_args=_conectar_args,
    pool_pre_ping=True,
)

if DATABASE_URL.startswith("sqlite"):

    @event.listens_for(motor, "connect")
    def _activar_claves_foraneas(dbapi_connection, _connection_record):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SesionLocal = sessionmaker(
    bind=motor,
    autoflush=False,
    expire_on_commit=False,
)

Base = declarative_base()


def obtener_sesion():
    """Dependencia de FastAPI: entrega una sesión y la cierra al final."""
    sesion = SesionLocal()
    try:
        yield sesion
    finally:
        sesion.close()
