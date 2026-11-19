"""Puertos del slice auth: lo que la aplicación necesita."""

from typing import Dict, List, Optional, Protocol
from backend.auth.domain.entities import Usuario


class UsuarioRepository(Protocol):
    """Persistencia de usuarios en la BD local."""

    def buscar_por_username(self, username: str) -> Optional[Usuario]: ...

    def buscar_por_email(self, email: str) -> Optional[Usuario]: ...

    def buscar_por_id(self, id_usuario: str) -> Optional[Usuario]: ...

    def crear(
        self,
        username: str,
        email: Optional[str],
        password_hash: Optional[str],
        rol: str,
        origen: str,
        foto_url: Optional[str] = None,
    ) -> Usuario: ...

    def listar(self) -> List[Usuario]: ...

    def actualizar_rol(self, id_usuario: str, rol: str) -> None: ...

    def actualizar_password(self, id_usuario: str, password_hash: str) -> None: ...

    def actualizar_foto(self, id_usuario: str, foto_url: Optional[str]) -> None: ...

    def eliminar(self, id_usuario: str) -> None: ...


class PasswordHasher(Protocol):
    """Hashing de contraseñas con sal automático y comparación segura."""

    def hash(self, password: str) -> str: ...

    def verificar(self, password: str, hash_guardado: str) -> bool: ...

    def verificar_falso(self, password: str) -> bool:
        """Comparación simulada con el mismo costo de bcrypt para igualar el
        tiempo de respuesta cuando el usuario no existe (evita enumeración)."""
        ...


class TokenService(Protocol):
    """Emisión y validación del JWT propio del backend."""

    def firmar(self, claims: Dict, ttl: int = ...) -> str: ...

    def verificar(self, token: str) -> Dict: ...


class MicrosoftTokenVerifier(Protocol):
    """Validación del id_token emitido por Microsoft Entra ID."""

    def verificar(self, id_token: str) -> Dict: ...
