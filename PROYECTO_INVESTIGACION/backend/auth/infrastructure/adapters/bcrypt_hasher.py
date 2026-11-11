"""Hashing de contraseñas con bcrypt (sal automática por hash)."""

import bcrypt

_HASH_FALSO: bytes | None = None


def _hash_falso() -> bytes:
    """Hash de referencia con el mismo costo de bcrypt que uno real; se calcula
    una sola vez por proceso para igualar el tiempo de respuesta cuando el
    usuario no existe."""
    global _HASH_FALSO
    if _HASH_FALSO is None:
        _HASH_FALSO = bcrypt.hashpw(b"uifi-timing-safe", bcrypt.gensalt())
    return _HASH_FALSO


class BcryptPasswordHasher:
    def hash(self, password: str) -> str:
        # gensalt() genera un sal nuevo en cada hash (salting automático).
        return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def verificar(self, password: str, hash_guardado: str) -> bool:
        if not hash_guardado:
            return False
        try:
            # checkpw compara en tiempo constante (previene timing attacks).
            return bcrypt.checkpw(password.encode("utf-8"), hash_guardado.encode("utf-8"))
        except (ValueError, TypeError):
            return False

    def verificar_falso(self, password: str) -> bool:
        try:
            return bcrypt.checkpw(password.encode("utf-8"), _hash_falso())
        except (ValueError, TypeError):
            return False
