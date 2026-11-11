"""Driving adapter HTTP del slice auth. Delgado: HTTP <-> servicio.

Endpoints:
- POST /api/auth/login      → JWT propio con usuario/contraseña
- POST /api/auth/register   → crea usuario (rol por defecto Invitado) y retorna JWT
- POST /api/auth/microsoft  → valida id_token de Entra ID y retorna JWT propio
- Gestión de usuarios       → solo SuperAdmin (además del guard global)

La autorización de roles de estos últimos endpoints se hace aquí con
Depends (defensa en profundidad) además del middleware global de guards.
"""

from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException, Request

from backend.auth.application.service import AuthService
from backend.auth.domain.entities import ROL_SUPER_ADMIN, usuario_a_diccionario
from backend.auth.domain.errors import (
    CredencialesInvalidas,
    ErrorAuth,
    MicrosoftNoConfigurado,
    MicrosoftTokenInvalido,
    RolInvalido,
    TokenInvalido,
    UsuarioDuplicado,
    UsuarioNoEncontrado,
)
from backend.bootstrap.controlador import get_auth_service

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
        return {
            "status": "success",
            "data": service.eliminar_usuario(id_usuario, claims.get("sub")),
        }
    except ErrorAuth as error:
        raise _http_error(error)
