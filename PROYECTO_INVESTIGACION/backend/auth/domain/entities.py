"""Entidades del slice auth: usuarios y roles de la aplicación."""

from dataclasses import dataclass
from typing import Optional

# Roles de la aplicación
ROL_INVITADO = "INVITADO"
ROL_ADMIN = "ADMIN"
ROL_SUPER_ADMIN = "SUPERADMIN"
ROLES_VALIDOS = (ROL_INVITADO, ROL_ADMIN, ROL_SUPER_ADMIN)

# Origen de la cuenta: LOCAL (username + contraseña) u OAUTH (Microsoft).
ORIGEN_LOCAL = "LOCAL"
ORIGEN_OAUTH = "OAUTH"
ORIGENES_VALIDOS = (ORIGEN_LOCAL, ORIGEN_OAUTH)

# TTL exacto del JWT propio: 8 horas
JWT_TTL_SEGUNDOS = 8 * 60 * 60

# TTL del token que habilita la renovación silenciosa con Microsoft: 90 días.
# Solo da acceso a la caché MSAL (/api/auth/msal-cache), nunca a datos.
JWT_MSAL_TTL_SEGUNDOS = 90 * 24 * 60 * 60

# Alcance del token de caché MSAL (claim "scope" del JWT).
SCOPE_MSAL = "msal-cache"

# Límites de la contraseña (bcrypt trabaja con un máximo de 72 bytes).
PASSWORD_MIN = 5
PASSWORD_MAX_BYTES = 72
USERNAME_MIN = 5


@dataclass(frozen=True)
class Usuario:
    """Usuario de la aplicación. id_usuario es el UUID (VARCHAR(36)) de la BD.
    password_hash solo existe para los usuarios locales (origen LOCAL); los
    usuarios de Microsoft no tienen contraseña. Nunca se serializa tal cual:
    los endpoints usan usuario_a_diccionario()."""

    id_usuario: str
    username: str
    rol: str
    email: Optional[str] = None
    origen: str = ORIGEN_LOCAL
    foto_url: Optional[str] = None
    password_hash: Optional[str] = None


def usuario_a_diccionario(usuario: Usuario) -> dict:
    """Representación pública del usuario (sin password_hash)."""
    return {
        "id": usuario.id_usuario,
        "username": usuario.username,
        "email": usuario.email,
        "rol": usuario.rol,
        "origen": usuario.origen,
        "foto_url": usuario.foto_url,
    }


def es_admin(rol: Optional[str]) -> bool:
    """Admin y SuperAdmin tienen acceso al apartado Actualiza y a Excel."""
    return rol in (ROL_ADMIN, ROL_SUPER_ADMIN)


def es_super_admin(rol: Optional[str]) -> bool:
    """Solo SuperAdmin gestiona usuarios."""
    return rol == ROL_SUPER_ADMIN


def rol_valido(rol: Optional[str]) -> bool:
    return rol in ROLES_VALIDOS
