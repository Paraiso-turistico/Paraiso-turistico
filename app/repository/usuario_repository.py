"""Acceso a datos de usuarios. Única capa que consulta la tabla usuario."""

from sqlalchemy.orm import Session

from app.core.security import generar_hash
from app.repository.models import Usuario


class UsuarioRepository:
    def obtener_por_correo(self, db: Session, correo: str) -> Usuario | None:
        return (
            db.query(Usuario)
            .filter(Usuario.correo == correo.strip().lower())
            .first()
        )

    def crear(
        self, db: Session, correo: str, contrasena: str, rol: str
    ) -> Usuario:
        usuario = Usuario(
            correo=correo.strip().lower(),
            contrasena_hash=generar_hash(contrasena),
            rol=rol,
            activo=True,
        )
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        return usuario

    def crear_si_no_existe(
        self, db: Session, correo: str, contrasena: str, rol: str
    ) -> Usuario:
        existente = self.obtener_por_correo(db, correo)
        if existente:
            return existente
        return self.crear(db, correo, contrasena, rol)


usuario_repository = UsuarioRepository()
