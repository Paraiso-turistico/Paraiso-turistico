"""Lógica de negocio de proveedores turísticos."""

from sqlalchemy.orm import Session

from app.domain.proveedor import ProveedorCreate, TipoProveedor
from app.repository.proveedor_repository import proveedor_repository


class TipoProveedorInvalidoError(Exception):
    pass


class ProveedorDuplicadoError(Exception):
    pass


class ProveedorService:
    def registrar(self, db: Session, datos: ProveedorCreate):
        if datos.tipoProveedor not in TipoProveedor.__members__:
            raise TipoProveedorInvalidoError(
                "Tipo de proveedor no permitido. Use HOSPEDAJE, RESTAURANTE o RECREACION"
            )

        if proveedor_repository.obtener_por_documento(
            db, datos.documentoTributario
        ):
            raise ProveedorDuplicadoError(
                f"Ya existe un proveedor con el documento {datos.documentoTributario}"
            )

        return proveedor_repository.crear(
            db=db,
            nombre_comercial=datos.nombreComercial,
            documento_tributario=datos.documentoTributario,
            correo=datos.correo,
            telefono=datos.telefono,
            tipo_proveedor=datos.tipoProveedor,
        )

    def listar(self, db: Session):
        return proveedor_repository.listar(db)


proveedor_service = ProveedorService()
