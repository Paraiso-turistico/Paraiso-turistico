"""Capa API: endpoints administrativos de proveedores."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import obtener_sesion
from app.core.security import requiere_administrador
from app.domain.proveedor import ProveedorCreate
from app.domain.respuesta import Respuesta
from app.service.proveedor_service import (
    ProveedorDuplicadoError,
    TipoProveedorInvalidoError,
    proveedor_service,
)

router = APIRouter(prefix="/api/v1/admin", tags=["Proveedores"])


@router.post(
    "/proveedores",
    status_code=status.HTTP_201_CREATED,
    response_model=Respuesta,
    summary="Registrar proveedor turístico",
)
def registrar_proveedor(
    datos: ProveedorCreate,
    db: Session = Depends(obtener_sesion),
    _admin=Depends(requiere_administrador),
):
    try:
        proveedor = proveedor_service.registrar(db, datos)
    except TipoProveedorInvalidoError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except ProveedorDuplicadoError as error:
        raise HTTPException(status_code=409, detail=str(error))

    return Respuesta(
        mensaje="Proveedor registrado correctamente",
        data={
            "idProveedor": proveedor.id_proveedor,
            "nombreComercial": proveedor.nombre_comercial,
            "tipoProveedor": proveedor.tipo_proveedor,
            "estado": proveedor.estado,
        },
        success=True,
    )


@router.get(
    "/proveedores",
    response_model=Respuesta,
    summary="Listar proveedores turísticos",
)
def listar_proveedores(
    db: Session = Depends(obtener_sesion),
    _admin=Depends(requiere_administrador),
):
    proveedores = proveedor_service.listar(db)
    return Respuesta(
        mensaje="Listado de proveedores",
        data=[
            {
                "idProveedor": proveedor.id_proveedor,
                "nombreComercial": proveedor.nombre_comercial,
                "documentoTributario": proveedor.documento_tributario,
                "tipoProveedor": proveedor.tipo_proveedor,
                "estado": proveedor.estado,
            }
            for proveedor in proveedores
        ],
        success=True,
    )
