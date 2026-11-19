"""Driving adapter HTTP del slice auth. Delgado: HTTP <-> servicio.

Endpoints:
- POST /api/auth/login      → JWT propio con usuario/contraseña
- POST /api/auth/register   → crea usuario (rol por defecto Invitado) y retorna JWT
- POST /api/auth/microsoft  → valida id_token de Entra ID y retorna JWT propio
- GET  /api/auth/microsoft-config → clientId/authority para inicializar MSAL
- GET/PUT/DELETE /api/auth/msal-cache → caché MSAL en el almacén seguro del SO
- Gestión de usuarios       → solo SuperAdmin (además del guard global)
  * GET/PATCH/DELETE /api/usuarios[/{id}]
  * POST /api/usuarios/{id}/password → cambio con confirmación del SuperAdmin
  * POST /api/usuarios/{id}/foto     → sube foto de perfil a disco
  * GET  /api/usuarios/{id}/foto     → sirve la foto (PÚBLICO: las <img> del
    navegador no envían Authorization; el archivo solo contiene la foto)

La autorización de roles de estos últimos endpoints se hace aquí con
Depends (defensa en profundidad) además del middleware global de guards.
"""

import os
import re
from typing import Optional

from fastapi import APIRouter, Body, Depends, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse

from backend.auth.application.service import AuthService
from backend.auth.domain.entities import ROL_SUPER_ADMIN, usuario_a_diccionario
from backend.auth.domain.errors import (
    AlmacenamientoSeguroNoDisponible,
    CredencialesInvalidas,
    ErrorAuth,
    MicrosoftNoConfigurado,
    MicrosoftTokenInvalido,
    RolInvalido,
    TokenInvalido,
    UsuarioDuplicado,
    UsuarioNoEncontrado,
)
from backend.auth.infrastructure.adapters.keyring_msal_cache import KeyringMsalCache
from backend.bootstrap.controlador import get_auth_service, get_msal_cache
from backend.bootstrap.settings import auth_settings
from backend.shared.infrastructure.files import (
    ALLOWED_IMAGE_EXTENSIONS,
    MAX_FOTO_BYTES,
    ensure_usuarios_uploads_dir,
)

router = APIRouter(tags=["Autenticación"])
Dep = Depends(get_auth_service)


def _http_error(error: ErrorAuth) -> HTTPException:
    """Traduce los errores de dominio a códigos HTTP."""
    if isinstance(error, CredencialesInvalidas):
        return HTTPException(status_code=401, detail=str(error))
    if isinstance(error, TokenInvalido):
        return HTTPException(status_code=401, detail=str(error))
    if isinstance(error, MicrosoftTokenInvalido):
        return HTTPException(status_code=401, detail=str(error))
    if isinstance(error, UsuarioDuplicado):
        return HTTPException(status_code=409, detail=str(error))
    if isinstance(error, UsuarioNoEncontrado):
        return HTTPException(status_code=404, detail=str(error))
    if isinstance(error, (RolInvalido,)):
        return HTTPException(status_code=400, detail=str(error))
    if isinstance(error, MicrosoftNoConfigurado):
        return HTTPException(status_code=503, detail=str(error))
    if isinstance(error, AlmacenamientoSeguroNoDisponible):
        return HTTPException(status_code=500, detail=str(error))
    return HTTPException(status_code=400, detail=str(error))


def claims_actuales(request: Request) -> dict:
    """Claims validados por el middleware global (con respaldo por si acaso)."""
    claims = getattr(request.state, "claims", None)
    if claims:
        return claims
    encabezado = request.headers.get("Authorization", "")
    partes = encabezado.split(" ", 1)
    if len(partes) == 2 and partes[0].lower() == "bearer":
        try:
            return get_auth_service().verificar_token(partes[1].strip())
        except ErrorAuth as error:
            raise _http_error(error)
    raise HTTPException(status_code=401, detail="Autenticación requerida")


def requiere_super_admin(claims: dict = Depends(claims_actuales)) -> dict:
    if claims.get("role") != ROL_SUPER_ADMIN:
        raise HTTPException(status_code=403, detail="Requiere rol SuperAdmin")
    return claims


def claims_msales(request: Request) -> dict:
    """Claims validados por el guard global para /api/auth/msal-cache
    (JWT de sesión de 8 h o de alcance msal de 90 días)."""
    claims = getattr(request.state, "claims", None)
    if claims:
        return claims
    return claims_actuales(request)  # respaldo por si el guard no corrió


# Autenticación
@router.post("/api/auth/login")
async def login(
    username: Optional[str] = Body(..., description="Nombre de usuario"),
    password: Optional[str] = Body(..., description="Contraseña en texto plano"),
    service: AuthService = Dep,
):
    """Login local: valida usuario y contraseña y emite el JWT propio (8 h)."""
    try:
        return service.login(username, password)
    except ErrorAuth as error:
        raise _http_error(error)


@router.post("/api/auth/register")
async def register(
    username: Optional[str] = Body(..., description="Nombre de usuario nuevo"),
    password: Optional[str] = Body(..., description="Contraseña en texto plano"),
    service: AuthService = Dep,
):
    """Registro local: guarda el hash bcrypt de la contraseña y asigna el
    rol por defecto Invitado. Devuelve el JWT como en el login."""
    try:
        return service.registrar(username, password)
    except ErrorAuth as error:
        raise _http_error(error)


@router.post("/api/auth/microsoft")
async def microsoft(
    id_token: Optional[str] = Body(
        ..., description="id_token emitido por Microsoft Entra ID", embed=True
    ),
    service: AuthService = Dep,
):
    """Valida el id_token contra Microsoft, busca el correo en la BD local
    (si no existe lo crea como Invitado) y emite el JWT propio."""
    try:
        return service.login_microsoft(id_token)
    except ErrorAuth as error:
        raise _http_error(error)


# Configuración pública de Microsoft para el front
@router.get("/api/auth/microsoft-config")
async def microsoft_config():
    """clientId + authority que el front necesita para crear la instancia de
    MSAL. El .env del backend es la única fuente de verdad de la configuración."""
    settings = auth_settings()
    return {
        "client_id": settings.azure_client_id or None,
        "authority": f"https://login.microsoftonline.com/{settings.azure_tenant_id}",
    }


# Caché MSAL serializada en el almacén seguro del SO (Credential Manager)
@router.get("/api/auth/msal-cache")
async def leer_msal_cache(
    claims: dict = Depends(claims_msales),
    almacen: KeyringMsalCache = Depends(get_msal_cache),
):
    """Devuelve la caché MSAL del usuario (null si aún no existe)."""
    try:
        return {"status": "success", "cache": almacen.leer(claims["sub"])}
    except ErrorAuth as error:
        raise _http_error(error)


@router.put("/api/auth/msal-cache")
async def guardar_msal_cache(
    cache: Optional[str] = Body(
        ..., embed=True, description="Caché MSAL serializada por @azure/msal-browser"
    ),
    claims: dict = Depends(claims_msales),
    almacen: KeyringMsalCache = Depends(get_msal_cache),
):
    """Guarda la caché serializada (incluido el refresh token de Microsoft)
    en el almacén seguro del sistema operativo del backend."""
    try:
        if cache and cache.strip():
            almacen.guardar(claims["sub"], cache)
        else:
            almacen.eliminar(claims["sub"])
        return {"status": "success"}
    except ErrorAuth as error:
        raise _http_error(error)


@router.delete("/api/auth/msal-cache")
async def eliminar_msal_cache(
    claims: dict = Depends(claims_msales),
    almacen: KeyringMsalCache = Depends(get_msal_cache),
):
    """Elimina la caché MSAL del usuario (al cerrar sesión)."""
    try:
        almacen.eliminar(claims["sub"])
        return {"status": "success"}
    except ErrorAuth as error:
        raise _http_error(error)


# Gestión de usuarios (solo SuperAdmin)
@router.get("/api/usuarios")
async def listar_usuarios(
    claims: dict = Depends(requiere_super_admin),
    service: AuthService = Dep,
):
    """Lista todos los usuarios registrados (id, username, email, rol, origen)."""
    try:
        return {"status": "success", "data": service.listar_usuarios()}
    except ErrorAuth as error:
        raise _http_error(error)


@router.patch("/api/usuarios/{id_usuario}")
async def actualizar_usuario(
    id_usuario: str,
    rol: Optional[str] = Body(None, description="INVITADO | ADMIN | SUPERADMIN"),
    password: Optional[str] = Body(None, description="Nueva contraseña en texto plano"),
    claims: dict = Depends(requiere_super_admin),
    service: AuthService = Dep,
):
    """Actualiza el rol y/o la contraseña de un usuario en un solo endpoint
    (al menos un campo en el body). Solo SuperAdmin."""
    try:
        return {
            "status": "success",
            "data": service.actualizar_usuario(id_usuario, rol, password),
        }
    except ErrorAuth as error:
        raise _http_error(error)


@router.delete("/api/usuarios/{id_usuario}")
async def eliminar_usuario(
    id_usuario: str,
    claims: dict = Depends(requiere_super_admin),
    service: AuthService = Dep,
):
    """Elimina un usuario. No permite eliminarse a sí mismo."""
    try:
        resultado = service.eliminar_usuario(id_usuario, claims.get("sub"))
    except ErrorAuth as error:
        raise _http_error(error)
    # La BD no guarda la ruta del archivo: se borra la foto huérfana.
    for archivo in _fotos_en_disco(id_usuario):
        try:
            os.remove(archivo)
        except OSError:
            pass
    return {"status": "success", "data": resultado}


# Contraseña y foto de perfil (página de Configuración del SuperAdmin)

USUARIOS_UPLOADS_DIR = ensure_usuarios_uploads_dir()

# Los id_usuario son UUID (VARCHAR(36)): validado antes de usarlos como
# nombre de archivo para que ningún segmento de URL salga del directorio.
_UUID_RE = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)

_MIME_FOTO = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".gif": "image/gif",
    ".webp": "image/webp",
}


def _fotos_en_disco(id_usuario: str) -> list:
    """Rutas de todas las fotos guardadas para un usuario ({id}.ext)."""
    if not _UUID_RE.match(id_usuario):
        return []
    return [
        os.path.join(USUARIOS_UPLOADS_DIR, nombre)
        for nombre in os.listdir(USUARIOS_UPLOADS_DIR)
        if nombre.startswith(f"{id_usuario}.")
    ]


@router.post("/api/usuarios/{id_usuario}/password")
async def cambiar_password_usuario(
    id_usuario: str,
    nueva_password: Optional[str] = Body(None, description="Nueva contraseña en texto plano"),
    confirmacion: Optional[str] = Body(
        None, description="Contraseña del SuperAdmin en sesión (confirmación)"
    ),
    claims: dict = Depends(requiere_super_admin),
    service: AuthService = Dep,
):
    """Cambia la contraseña de un usuario. El SuperAdmin confirma con SU
    propia contraseña (se omite si su cuenta es Microsoft). Una confirmación
    incorrecta responde 400 y no se cambia nada. Solo SuperAdmin."""
    try:
        return {
            "status": "success",
            "data": service.cambiar_password_usuario(
                id_usuario, nueva_password, confirmacion, claims.get("sub")
            ),
        }
    except ErrorAuth as error:
        raise _http_error(error)


@router.post("/api/usuarios/{id_usuario}/foto")
async def subir_foto_usuario(
    id_usuario: str,
    archivo: UploadFile = File(...),
    claims: dict = Depends(requiere_super_admin),
    service: AuthService = Dep,
):
    """Sube la foto de perfil de un usuario a disco y guarda en la BD la URL
    relativa /api/usuarios/{id}/foto (foto_url es VARCHAR(500): no admite
    data-URLs). Solo SuperAdmin."""
    ext = os.path.splitext(archivo.filename or "")[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de archivo no permitido. Use: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}",
        )

    # Existencia del usuario ANTES de tocar el disco (404 si no existe).
    try:
        service.obtener_usuario(id_usuario)
    except ErrorAuth as error:
        raise _http_error(error)

    contenido = await archivo.read()
    if not contenido:
        raise HTTPException(status_code=400, detail="El archivo está vacío")
    if len(contenido) > MAX_FOTO_BYTES:
        raise HTTPException(status_code=400, detail="La foto no puede superar 5 MB")

    nombre_archivo = f"{id_usuario}{ext}"
    ruta_completa = os.path.join(USUARIOS_UPLOADS_DIR, nombre_archivo)

    # Se retira la foto anterior con otra extensión para no dejar huérfanos.
    for vieja in _fotos_en_disco(id_usuario):
        if vieja != ruta_completa:
            try:
                os.remove(vieja)
            except OSError:
                pass

    with open(ruta_completa, "wb") as f:
        f.write(contenido)

    try:
        usuario = service.actualizar_foto_usuario(
            id_usuario, f"/api/usuarios/{id_usuario}/foto"
        )
    except ErrorAuth as error:
        try:
            os.remove(ruta_completa)
        except OSError:
            pass
        raise _http_error(error)

    return {"status": "success", "message": "Foto actualizada correctamente", "data": usuario}


@router.get("/api/usuarios/{id_usuario}/foto")
async def obtener_foto_usuario(id_usuario: str):
    """Sirve la foto de perfil desde disco. PÚBLICO: las etiquetas <img> del
    navegador no envían la cabecera Authorization, así que este GET no puede
    exigir JWT. Devuelve 404 si el usuario no tiene foto."""
    fotos = _fotos_en_disco(id_usuario)
    if not fotos:
        raise HTTPException(status_code=404, detail="El usuario no tiene foto")
    ruta = fotos[0]
    return FileResponse(
        ruta,
        media_type=_MIME_FOTO.get(os.path.splitext(ruta)[1].lower(), "image/png"),
    )
