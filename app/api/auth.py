"""Capa API: endpoints de autenticación."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import obtener_sesion
from app.core.security import requiere_administrador
from app.domain.auth import Credenciales, NuevoUsuario
from app.domain.respuesta import Respuesta
from app.service.auth_service import (
    CorreoDuplicadoError,
    CredencialesInvalidasError,
    DatosInvalidosError,
    RolInvalidoError,
    auth_service,
)

router = APIRouter(prefix="/api/v1/auth", tags=["Autenticación"])


@router.post(
    "/login",
    response_model=Respuesta,
    summary="Iniciar sesión",
    description=(
        "Autentica con correo y contraseña. Devuelve un token Bearer con "
        "vencimiento y los datos mínimos del usuario. No revela si el "
        "correo existe cuando las credenciales son inválidas."
    ),
    responses={
        400: {"description": "Campos obligatorios ausentes"},
        401: {"description": "Credenciales inválidas"},
    },
)
def iniciar_sesion(
    datos: Credenciales,
    db: Session = Depends(obtener_sesion),
):
    try:
        data = auth_service.iniciar_sesion(db, datos)
    except DatosInvalidosError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except CredencialesInvalidasError as error:
        raise HTTPException(status_code=401, detail=str(error))

    return Respuesta(mensaje="Inicio de sesión exitoso", data=data, success=True)


@router.post(
    "/usuarios-demo",
    response_model=Respuesta,
    status_code=status.HTTP_201_CREATED,
    include_in_schema=False,
    summary="Crear usuario de prueba (solo administrador)",
)
def crear_usuario_demo(
    datos: NuevoUsuario,
    db: Session = Depends(obtener_sesion),
    _admin=Depends(requiere_administrador),
):
    try:
        usuario = auth_service.crear_usuario(
            db, datos.correo, datos.contrasena, datos.rol
        )
    except DatosInvalidosError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except RolInvalidoError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except CorreoDuplicadoError as error:
        raise HTTPException(status_code=409, detail=str(error))

    return Respuesta(
        mensaje="Usuario demo creado",
        data={"idUsuario": usuario.id_usuario, "rol": usuario.rol},
        success=True,
    )
