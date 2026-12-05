"""Punto de entrada de la API de Paraíso Turístico."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError

from app.api.auth import router as auth_router
from app.api.hospedajes import router as hospedajes_router
from app.api.proveedor import router as proveedor_router
from app.api.reservas import router as reservas_router
from app.core.database import Base, motor
from app.core.seed import sembrar_datos_demo
from app.repository import models  # noqa: F401  (registra las tablas)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=motor)
    sembrar_datos_demo()
    yield


app = FastAPI(
    title="Paraíso Turístico",
    description=(
        "API REST para la gestión de cuentas, proveedores, hospedajes "
        "y reservas turísticas."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(hospedajes_router)
app.include_router(proveedor_router)
app.include_router(reservas_router)


@app.get("/", tags=["Root"])
def inicio():
    return {
        "mensaje": "Bienvenido a Paraíso Turístico",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/health", tags=["Root"])
def salud():
    return {"mensaje": "Servicio disponible", "success": True}


@app.exception_handler(RequestValidationError)
async def validacion(_request: Request, _exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={
            "mensaje": "Solicitud inválida: revise los campos obligatorios y sus tipos",
            "data": None,
            "success": False,
        },
    )


@app.exception_handler(OperationalError)
async def no_disponible(_request: Request, _exc: OperationalError):
    return JSONResponse(
        status_code=503,
        content={
            "mensaje": "Servicio temporalmente no disponible. Intente nuevamente más tarde.",
            "data": None,
            "success": False,
        },
    )


@app.exception_handler(HTTPException)
async def http_error(_request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "mensaje": exc.detail,
            "data": None,
            "success": False,
        },
    )


@app.exception_handler(Exception)
async def generico(_request: Request, exc: Exception):
    logger.exception("Error inesperado en la API", exc_info=exc)
    return JSONResponse(
        status_code=500,
        content={
            "mensaje": "Ocurrió un error inesperado. Intente nuevamente más tarde.",
            "data": None,
            "success": False,
        },
    )
