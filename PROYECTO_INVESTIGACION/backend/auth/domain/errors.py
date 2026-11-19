"""Errores de dominio del slice auth. El router los traduce a códigos HTTP."""


class ErrorAuth(Exception):
    """Base de todos los errores de autenticación/autorización."""


class CredencialesInvalidas(ErrorAuth):
    """Usuario o contraseña incorrectos (login local)."""


class TokenInvalido(ErrorAuth):
    """JWT propio ausente, malformado, con firma inválida o expirado."""


class UsuarioDuplicado(ErrorAuth):
    """Ya existe un usuario con ese username."""


class UsuarioNoEncontrado(ErrorAuth):
    """No existe el usuario solicitado (gestión de usuarios)."""


class RolInvalido(ErrorAuth):
    """El rol indicado no es uno de los tres válidos."""


class MicrosoftTokenInvalido(ErrorAuth):
    """El id_token de Microsoft no supera la validación contra Entra ID."""


class MicrosoftNoConfigurado(ErrorAuth):
    """Falta AZURE_CLIENT_ID/AZURE_TENANT_ID en el .env."""


class AlmacenamientoSeguroNoDisponible(ErrorAuth):
    """No se pudo leer/escribir la caché MSAL en el almacén seguro del SO
    (Credential Manager / Keychain / Secret Service vía keyring)."""
