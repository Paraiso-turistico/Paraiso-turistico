"""Acceso a datos de proveedores turísticos."""

from sqlalchemy.orm import Session

from app.repository.models import Proveedor


class ProveedorRepository:
    def obtener_por_documento(self, db: Session, documento: str) -> Proveedor | None:
        return (
            db.query(Proveedor)
            .filter(Proveedor.documento_tributario == documento)
            .first()
        )

    def crear(
        self,
        db: Session,
        nombre_comercial: str,
        documento_tributario: str,
        correo: str | None,
        telefono: str | None,
        tipo_proveedor: str,
    ) -> Proveedor:
        proveedor = Proveedor(
            nombre_comercial=nombre_comercial,
            documento_tributario=documento_tributario,
            correo=correo,
            telefono=telefono,
            tipo_proveedor=tipo_proveedor,
            estado="ACTIVO",
        )
        db.add(proveedor)
        db.commit()
        db.refresh(proveedor)
        return proveedor

    def listar(self, db: Session) -> list[Proveedor]:
        return db.query(Proveedor).order_by(Proveedor.id_proveedor).all()


proveedor_repository = ProveedorRepository()
