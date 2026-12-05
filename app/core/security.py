"""Seguridad compartida: hash de contraseñas, tokens y dependencias.

Los tokens de sesión se guardan en la tabla `sesion`, por lo que el
token entregado por el login sirve para autenticar las demás historias
(por ejemplo, crear una reserva de hospedaje).
"""

import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import obtener_sesion
from app.repository.models import Sesion, Usuario

EXPIRA_EN_SEGUNDOS = 3600
PBKDF2_ITERACIONES = 210_000

# Tokens fijos históricos de la HU-002. Se conservan solo para no romper
# pruebas antiguas; lo recomendable es iniciar sesión y usar el token real.
TOKENS_HISTORICOS = {
    "token-admin": ("admin@paraiso.com", "ADMINISTRADOR"),
    "token-cliente": ("leidycamaron19@gmail.com", "CLIENTE"),
}

esquema_bearer = HTTPBearer(auto_error=False)


def generar_hash(contrasena: str) -> str:
    """Genera un hash PBKDF2-SHA256 con sal aleatoria."""
    sal = secrets.token_hex(16)
    derivada = hashlib.pbkdf2_hmac(
        "sha256", contrasena.encode("utf-8"), sal.encode("utf-8"), PBKDF2_ITERACIONES
    )
    return f"pbkdf2_sha256${PBKDF2_ITERACIONES}${sal}${derivada.hex()}"


def verificar_contrasena(contrasena: str, hash_guardado: str) -> bool:
    """Verifica PBKDF2 y también hashes SHA-256 antiguos."""
    if hash_guardado.startswith("pbkdf2_sha256$"):
        try:
            _, iteraciones, sal, esperado = hash_guardado.split("$", 3)
            derivada = hashlib.pbkdf2_hmac(
                "sha256",
                contrasena.encode("utf-8"),
                sal.encode("utf-8"),
                int(iteraciones),
            )
            return hmac.compare_digest(derivada.hex(), esperado)
        except (ValueError, TypeError):
            return False

    # Compatibilidad con los hashes SHA-256 creados por la versión anterior.
    return hmac.compare_digest(
        hashlib.sha256(contrasena.encode("utf-8")).hexdigest(), hash_guardado
    )


def _ahora_utc_naive() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None)


def crear_sesion(db: Session, usuario: Usuario) -> tuple[str, int]:
    """Crea un token persistente y devuelve (token, segundos de vigencia)."""
    ahora = _ahora_utc_naive()
    token = secrets.token_urlsafe(32)
    db.add(
        Sesion(
            token=token,
            id_usuario=usuario.id_usuario,
            rol=usuario.rol,
            creado_en=ahora,
            expira_en=ahora + timedelta(seconds=EXPIRA_EN_SEGUNDOS),
            activa=True,
        )
    )
    db.commit()
    return token, EXPIRA_EN_SEGUNDOS


def _usuario_por_token(db: Session, token: str) -> Usuario | None:
    ahora = _ahora_utc_naive()
    sesion = (
        db.query(Sesion)
        .filter(Sesion.token == token, Sesion.activa.is_(True))
        .first()
    )
    if sesion and sesion.expira_en > ahora:
        usuario = (
            db.query(Usuario)
            .filter(Usuario.id_usuario == sesion.id_usuario, Usuario.activo.is_(True))
            .first()
        )
        if usuario:
            return usuario

    # Compatibilidad con tokens fijos de la versión anterior.
    if token in TOKENS_HISTORICOS:
        correo, _rol = TOKENS_HISTORICOS[token]
        return (
            db.query(Usuario)
            .filter(Usuario.correo == correo, Usuario.activo.is_(True))
            .first()
        )

    return None


def usuario_autenticado(
    credencial: HTTPAuthorizationCredentials | None = Depends(esquema_bearer),
    db: Session = Depends(obtener_sesion),
) -> Usuario:
    """Dependencia: exige un Bearer token válido y vigente."""
    if credencial is None or not credencial.credentials:
        raise HTTPException(status_code=401, detail="No autenticado")

    usuario = _usuario_por_token(db, credencial.credentials)
    if usuario is None:
        raise HTTPException(status_code=401, detail="No autenticado")
    return usuario


def requiere_cliente(usuario: Usuario = Depends(usuario_autenticado)) -> Usuario:
    if usuario.rol != "CLIENTE":
        raise HTTPException(
            status_code=403,
            detail="No tiene permisos para realizar esta operación",
        )
    return usuario


def requiere_administrador(usuario: Usuario = Depends(usuario_autenticado)) -> Usuario:
    if usuario.rol != "ADMINISTRADOR":
        raise HTTPException(
            status_code=403,
            detail="No tiene permisos para realizar esta operación",
        )
    return usuario
