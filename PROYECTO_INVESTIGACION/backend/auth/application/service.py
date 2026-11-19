"""Casos de uso de autenticación (login local, registro, Microsoft y gestión de usuarios).

El servicio valida las entradas, delega el hashing en el PasswordHasher, la
persistencia en el UsuarioRepository, la firma del JWT en el TokenService y la
validación del id_token de Microsoft en el MicrosoftTokenVerifier.
"""

from typing import Dict, List, Optional

from backend.auth.domain.entities import (
    JWT_MSAL_TTL_SEGUNDOS,
    JWT_TTL_SEGUNDOS,
    ORIGEN_LOCAL,
    ORIGEN_OAUTH,
    PASSWORD_MAX_BYTES,
    PASSWORD_MIN,
    ROLES_VALIDOS,
    SCOPE_MSAL,
    USERNAME_MIN,
    ROL_INVITADO,
    Usuario,
    es_admin,
    es_super_admin,
    rol_valido,
    usuario_a_diccionario,
)
from backend.auth.domain.errors import (
    CredencialesInvalidas,
    ErrorAuth,
    MicrosoftTokenInvalido,
    RolInvalido,
    TokenInvalido,
    UsuarioDuplicado,
    UsuarioNoEncontrado,
)
from backend.auth.domain.ports import (
    MicrosoftTokenVerifier,
    PasswordHasher,
    TokenService,
    UsuarioRepository,
)


class AuthService:
    def __init__(
        self,
        repository: UsuarioRepository,
        hasher: PasswordHasher,
        tokens: TokenService,
        microsoft: MicrosoftTokenVerifier,
    ):
        self.repository = repository
        self.hasher = hasher
        self.tokens = tokens
        self.microsoft = microsoft

    # Respuesta común: JWT propio + datos públicos del usuario
    def _respuesta(self, usuario: Usuario) -> Dict:
        token = self.tokens.firmar(
            {"sub": str(usuario.id_usuario), "username": usuario.username, "role": usuario.rol}
        )
        return {
            "access_token": token,
            "token_type": "bearer",
            "expires_in": JWT_TTL_SEGUNDOS,
            "user": usuario_a_diccionario(usuario),
        }

    def verificar_token(self, token: str) -> Dict:
        """Decodifica y valida el JWT propio (firma + vigencia)."""
        return self.tokens.verificar(token)

    # Login local (username + contraseña)
    def login(self, username: Optional[str], password: Optional[str]) -> Dict:
        username = (username or "").strip()
        password = password or ""
        if not username or not password:
            raise CredencialesInvalidas("Usuario y contraseña son obligatorios")

        usuario = self.repository.buscar_por_username(username)
        if usuario is None or not usuario.password_hash:
            # Misma costura de bcrypt que un login real para no revelar por
            # tiempos si el usuario existe o no (timing attack / enumeración).
            self.hasher.verificar_falso(password)
            raise CredencialesInvalidas("Usuario o contraseña incorrectos")

        if not self.hasher.verificar(password, usuario.password_hash):
            raise CredencialesInvalidas("Usuario o contraseña incorrectos")

        return self._respuesta(usuario)

    # Registro local (rol por defecto: Invitado)
    def registrar(self, username: Optional[str], password: Optional[str]) -> Dict:
        username = (username or "").strip()
        password = password or ""

        if len(username) < USERNAME_MIN:
            raise ErrorAuth(f"El nombre de usuario debe tener al menos {USERNAME_MIN} caracteres")
        if len(password) < PASSWORD_MIN:
            raise ErrorAuth(f"La contraseña debe tener al menos {PASSWORD_MIN} caracteres")
        if len(password.encode("utf-8")) > PASSWORD_MAX_BYTES:
            raise ErrorAuth(f"La contraseña no puede superar {PASSWORD_MAX_BYTES} bytes")
        if self.repository.buscar_por_username(username) is not None:
            raise UsuarioDuplicado("Ya existe un usuario con ese nombre")

        hash_seguro = self.hasher.hash(password)
        try:
            usuario = self.repository.crear(
                username=username,
                email=None,
                password_hash=hash_seguro,
                rol=ROL_INVITADO,
                origen=ORIGEN_LOCAL,
            )
        except UsuarioDuplicado:
            raise UsuarioDuplicado("Ya existe un usuario con ese nombre")

        return self._respuesta(usuario)

    # Login con Microsoft (id_token de Entra ID)
    def login_microsoft(self, id_token: Optional[str]) -> Dict:
        id_token = (id_token or "").strip()
        if not id_token:
            raise MicrosoftTokenInvalido("Falta el id_token de Microsoft")

        claims = self.microsoft.verificar(id_token)

        email = (
            claims.get("email")
            or claims.get("preferred_username")
            or claims.get("upn")
            or ""
        ).strip().lower()
        if "@" not in email:
            raise MicrosoftTokenInvalido("El token de Microsoft no contiene un correo válido")

        usuario = self.repository.buscar_por_email(email)
        if usuario is None:
            # Primer inicio con Microsoft: se crea como Invitado. El username
            # es el correo para garantizar unicidad sin colisiones.
            usuario = self.repository.crear(
                username=email,
                email=email,
                password_hash=None,
                rol=ROL_INVITADO,
                origen=ORIGEN_OAUTH,
                foto_url=claims.get("picture"),
            )
        # Si ya existe: se conserva su rol local (Invitado/Admin/SuperAdmin).
        respuesta = self._respuesta(usuario)

        # Token de 90 días con scope "msal-cache": es lo único que abre la
        # caché serializada de MSAL, de modo que cuando venza la sesión de
        # 8 h el front pueda recuperar el refresh token de Microsoft y
        # renovar el id_token en silencio, sin mostrar el login otra vez.
        respuesta["msal_token"] = self.tokens.firmar(
            {
                "sub": str(usuario.id_usuario),
                "username": usuario.username,
                "scope": SCOPE_MSAL,
            },
            ttl=JWT_MSAL_TTL_SEGUNDOS,
        )
        respuesta["msal_expires_in"] = JWT_MSAL_TTL_SEGUNDOS
        return respuesta

    # Gestión de usuarios (exclusiva de SuperAdmin, validado en el guard)
    def listar_usuarios(self) -> List[Dict]:
        return [usuario_a_diccionario(u) for u in self.repository.listar()]

    def obtener_usuario(self, id_usuario: str) -> Dict:
        """Datos públicos de un usuario (sin password_hash)."""
        usuario = self.repository.buscar_por_id(id_usuario)
        if usuario is None:
            raise UsuarioNoEncontrado("No existe el usuario indicado")
        return usuario_a_diccionario(usuario)

    def actualizar_usuario(
        self,
        id_usuario: str,
        rol: Optional[str] = None,
        password: Optional[str] = None,
    ) -> Dict:
        """Actualiza el rol y/o la contraseña de un usuario. Debe venir al
        menos uno de los dos campos (solo SuperAdmin, validado en el guard)."""
        if not rol and not password:
            raise ErrorAuth("Indique el rol y/o la contraseña a actualizar")
        if rol and not rol_valido(rol):
            raise RolInvalido(
                f"Rol inválido: use uno de {', '.join(ROLES_VALIDOS)}"
            )
        if password:
            if len(password) < PASSWORD_MIN:
                raise ErrorAuth(
                    f"La contraseña debe tener al menos {PASSWORD_MIN} caracteres"
                )
            if len(password.encode("utf-8")) > PASSWORD_MAX_BYTES:
                raise ErrorAuth(
                    f"La contraseña no puede superar {PASSWORD_MAX_BYTES} bytes"
                )

        usuario = self.repository.buscar_por_id(id_usuario)
        if usuario is None:
            raise UsuarioNoEncontrado("No existe el usuario indicado")

        if rol:
            self.repository.actualizar_rol(id_usuario, rol)
        if password:
            self.repository.actualizar_password(id_usuario, self.hasher.hash(password))

        actualizado = self.repository.buscar_por_id(id_usuario)
        return usuario_a_diccionario(actualizado or usuario)

    def eliminar_usuario(self, id_usuario: str, id_actor: Optional[str]) -> Dict:
        usuario = self.repository.buscar_por_id(id_usuario)
        if usuario is None:
            raise UsuarioNoEncontrado("No existe el usuario indicado")
        if id_actor is not None and str(id_usuario) == str(id_actor):
            raise ErrorAuth("No puedes eliminar tu propia cuenta")
        self.repository.eliminar(id_usuario)
        return {"eliminado": True, "user": usuario_a_diccionario(usuario)}

    def cambiar_password_usuario(
        self,
        id_usuario: str,
        nueva_password: Optional[str],
        confirmacion: Optional[str],
        id_super_admin: Optional[str],
    ) -> Dict:
        """Cambia la contraseña de un usuario (exclusivo de SuperAdmin).
        Reglas:
        - El usuario destino debe ser LOCAL: los usuarios de Microsoft no tienen contraseña.
        - El SuperAdmin en sesión confirma con SU propia contraseña; si él
          entró con Microsoft (sin contraseña local) se omite la confirmación.
        - Una confirmación incorrecta responde 400 y NO se cambia nada.
        """
        if not nueva_password:
            raise ErrorAuth("La nueva contraseña es obligatoria")

        usuario = self.repository.buscar_por_id(id_usuario)
        if usuario is None:
            raise UsuarioNoEncontrado("No existe el usuario indicado")

        if usuario.origen != ORIGEN_LOCAL:
            raise ErrorAuth(
                "Los usuarios de Microsoft no tienen contraseña local; "
                "no se puede cambiar su contraseña"
            )

        if len(nueva_password) < PASSWORD_MIN:
            raise ErrorAuth(f"La contraseña debe tener al menos {PASSWORD_MIN} caracteres")
        if len(nueva_password.encode("utf-8")) > PASSWORD_MAX_BYTES:
            raise ErrorAuth(f"La contraseña no puede superar {PASSWORD_MAX_BYTES} bytes")

        # Re-autenticación: el SuperAdmin teclea su propia contraseña.
        # Si la cuenta es de Microsoft (sin hash local), no hay nada que verificar y el paso se omite.
        actor = (
            self.repository.buscar_por_id(id_super_admin) if id_super_admin else None
        )
        exige_confirmacion = (
            actor is not None
            and actor.origen == ORIGEN_LOCAL
            and bool(actor.password_hash)
        )
        if exige_confirmacion:
            if not confirmacion or not self.hasher.verificar(
                confirmacion, actor.password_hash or ""
            ):
                raise ErrorAuth("La contraseña de confirmación es incorrecta")

        self.repository.actualizar_password(id_usuario, self.hasher.hash(nueva_password))
        actualizado = self.repository.buscar_por_id(id_usuario)
        return usuario_a_diccionario(actualizado or usuario)

    def actualizar_foto_usuario(self, id_usuario: str, foto_url: str) -> Dict:
        """Guarda la URL de la foto de perfil de un usuario (solo SuperAdmin).
        El archivo ya fue escrito en disco por el router (adapta HTTP <-> FS)."""
        usuario = self.repository.buscar_por_id(id_usuario)
        if usuario is None:
            raise UsuarioNoEncontrado("No existe el usuario indicado")
        if not foto_url or len(foto_url) > 500:
            raise ErrorAuth("La URL de la foto no puede superar 500 caracteres")
        self.repository.actualizar_foto(id_usuario, foto_url)
        actualizado = self.repository.buscar_por_id(id_usuario)
        return usuario_a_diccionario(actualizado or usuario)

    # Helpers re-exportados para que el router no importe entidades directamente.
    @staticmethod
    def es_admin(rol: Optional[str]) -> bool:
        return es_admin(rol)

    @staticmethod
    def es_super_admin(rol: Optional[str]) -> bool:
        return es_super_admin(rol)
