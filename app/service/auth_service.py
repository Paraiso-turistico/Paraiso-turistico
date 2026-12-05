"""Lógica de negocio de autenticación."""

from sqlalchemy.orm import Session

from app.core.security import crear_sesion, verificar_contrasena
from app.domain.auth import Credenciales
from app.repository.usuario_repository import usuario_repository


class DatosInvalidosError(Exception):
    pass


class CredencialesInvalidasError(Exception):
    pass


class CorreoDuplicadoError(Exception):
    pass


class RolInvalidoError(Exception):
    pass


ROLES_VALIDOS = {"CLIENTE", "ADMINISTRADOR"}


class AuthService:
    def iniciar_sesion(self, db: Session, datos: Credenciales) -> dict:
        if not datos.correo.strip() or not datos.contrasena.strip():
            raise DatosInvalidosError(
                "Solicitud inválida: correo y contraseña son obligatorios"
            )

        usuario = usuario_repository.obtener_por_correo(db, datos.correo)
        if (
            usuario is None
            or not usuario.activo
            or not verificar_contrasena(datos.contrasena, usuario.contrasena_hash)
        ):
            # No se revela si el correo existe o la contraseña está mal.
            raise CredencialesInvalidasError("Credenciales inválidas")

        token, expira_en_segundos = crear_sesion(db, usuario)
        return {
            "token": token,
            "tipo": "Bearer",
            "expiraEnSegundos": expira_en_segundos,
            "usuario": {
                "idUsuario": usuario.id_usuario,
                "rol": usuario.rol,
            },
        }

    def crear_usuario(
        self, db: Session, correo: str, contrasena: str, rol: str
    ):
        if not correo.strip() or not contrasena.strip():
            raise DatosInvalidosError("Correo y contraseña son obligatorios")
        if rol not in ROLES_VALIDOS:
            raise RolInvalidoError("Rol no permitido. Use CLIENTE o ADMINISTRADOR")
        if usuario_repository.obtener_por_correo(db, correo):
            raise CorreoDuplicadoError("Ya existe un usuario con ese correo")
        return usuario_repository.crear(db, correo, contrasena, rol)


auth_service = AuthService()
