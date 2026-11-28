"""Guard global de JWT + control de acceso por roles (RBAC).

Cómo funciona:
- Si la petición trae ``Authorization: Bearer <jwt>`` se verifica siempre su
  firma y vigencia (cualquier fallo responde 401) — es el guard global.
- La tabla RUTAS_PROTEGIDAS declara, de forma estricta, qué rutas exigen
  autenticación y con qué roles:
    * exportaciones a Excel ............ Admin / SuperAdmin
    * mutaciones del apartado Actualiza . Admin / SuperAdmin
    * gestión de usuarios .............. SuperAdmin
- La caché MSAL (/api/auth/msal-cache) exige cualquier JWT propio válido:
  el de sesión (8 h) o el de alcance "msal-cache" (90 días), que es el que
  permite renovar en silencio cuando la sesión vence.
- Todo lo demás (lecturas, consultas y los propios endpoints de /api/auth)
  es público: sin token se permite el paso.
"""

import re
from typing import Dict, List, Optional, Tuple, Union

from fastapi import Request
from fastapi.responses import JSONResponse

from backend.auth.domain.entities import ROL_ADMIN, ROL_SUPER_ADMIN, SCOPE_MSAL
from backend.auth.domain.errors import ErrorAuth

ADMIN: Tuple[str, ...] = (ROL_ADMIN, ROL_SUPER_ADMIN)
SOLO_SUPER_ADMIN: Tuple[str, ...] = (ROL_SUPER_ADMIN,)

# Ruta de la caché serializada de MSAL (GET/PUT/DELETE sobre la misma URL).
# No es pública (aunque esté bajo /api/auth/): exige un JWT propio, sea el
# de sesión de 8 h o el de alcance "msal-cache" de 90 días.
RUTA_MSAL_CACHE = "/api/auth/msal-cache"

# (método, patrón con {param}, roles permitidos)
RUTAS_PROTEGIDAS: List[Tuple[str, str, Tuple[str, ...]]] = [
    # Exportaciones a Excel (Admin/SuperAdmin)
    ("POST", "/api/productividad/exportar", ADMIN),
    ("POST", "/api/cuadro-maestro/proyecto/exportar", ADMIN),
    ("POST", "/api/cuadro-maestro/exportar/excel", ADMIN),
    ("POST", "/api/cuadro-maestro/proyecto/fechas/exportar", ADMIN),
    ("POST", "/api/proyectos-investigacion/estadisticas/exportar-excel", ADMIN),
    # Mutaciones del apartado Actualiza del front (Admin/Super)
    ("POST", "/api/productividad/actualizar-productos", ADMIN),
    ("PATCH", "/api/grupos/{id_grupo}", ADMIN),
    ("DELETE", "/api/grupos/{id_grupo}", ADMIN),
    ("POST", "/api/proyectos", ADMIN),
    ("PATCH", "/api/proyectos/{id_proyecto}", ADMIN),
    ("DELETE", "/api/proyectos/{id_proyecto}", ADMIN),
    ("POST", "/api/proyectos/{id_proyecto}/imagen", ADMIN),
    ("DELETE", "/api/proyectos/{id_proyecto}/imagen", ADMIN),
    ("POST", "/api/semilleros", ADMIN),
    ("PATCH", "/api/semilleros/{id_semillero}", ADMIN),
    ("DELETE", "/api/semilleros/{id_semillero}", ADMIN),
    ("POST", "/api/investigadores", ADMIN),
    ("PATCH", "/api/investigadores/{id_investigador}", ADMIN),
    ("DELETE", "/api/investigadores/{id_investigador}", ADMIN),
    ("POST", "/api/estudiantes", ADMIN),
    ("POST", "/api/novedades", ADMIN),
    ("POST", "/api/tipos-productos", ADMIN),
    ("POST", "/api/proyectos-investigacion", ADMIN),
    ("PATCH", "/api/proyectos-investigacion/{id_proyecto}", ADMIN),
    ("POST", "/api/proyectos-investigacion/extraer-pdf", ADMIN),
    ("PATCH", "/api/informes/{id_informe}", ADMIN),
    ("POST", "/api/financiadores", ADMIN),
    # Asociaciones y productos (semilleros, grupos, ODS, líneas, financiadores,
    # proyectos curriculares, productos esperados/entregados, ...): 10 rutas PUT.
    ("PUT", "/api/proyectos-investigacion/{id_proyecto}/{recurso}", ADMIN),
    ("POST", "/api/revistas/sincronizar-indice-nacional", ADMIN),
    ("POST", "/api/revistas/sincronizar-homologadas", ADMIN),
    # Gestión de usuarios (solo SuperAdmin)
    ("GET", "/api/usuarios", SOLO_SUPER_ADMIN),
    ("PATCH", "/api/usuarios/{id_usuario}", SOLO_SUPER_ADMIN),
    ("DELETE", "/api/usuarios/{id_usuario}", SOLO_SUPER_ADMIN),
    ("POST", "/api/usuarios/{id_usuario}/password", SOLO_SUPER_ADMIN),
    ("POST", "/api/usuarios/{id_usuario}/foto", SOLO_SUPER_ADMIN),
    # NOTA: GET /api/usuarios/{id}/foto es PÚBLICO a propósito: las <img>
    # del navegador no envían Authorization. Solo sirve la foto en disco.
    # Configuración visual
    # GET /api/config/paleta y GET /api/config/imagenes son PÚBLICOS:
    # el front los llama al montar para aplicar la paleta y mostrar el
    # catálogo. Solo las mutaciones (guardar/restablecer/reemplazar) ADMIN.
    ("PUT", "/api/config/paleta", ADMIN),
    ("POST", "/api/config/paleta/restablecer", ADMIN),
    ("PUT", "/api/config/imagenes/{nombre}", ADMIN),
]

_REGEX_CACHE: Dict[str, re.Pattern] = {}


def _regex_del_patron(patron: str) -> re.Pattern:
    """Convierte '/api/x/{id}' en un regex que hace match exacto por segmentos."""
    if patron not in _REGEX_CACHE:
        fragmentos = [
            r"[^/]+" if pieza.startswith("{") and pieza.endswith("}") else re.escape(pieza)
            for pieza in patron.split("/")
        ]
        _REGEX_CACHE[patron] = re.compile("^" + "/".join(fragmentos) + "$")
    return _REGEX_CACHE[patron]


def roles_permitidos(metodo: str, ruta: str) -> Optional[Tuple[str, ...]]:
    """Roles permitidos para (método, ruta); None si la ruta es pública."""
    for m, patron, roles in RUTAS_PROTEGIDAS:
        if m == metodo and _regex_del_patron(patron).match(ruta):
            return roles
    return None


def _respuesta(status: int, detalle: str) -> JSONResponse:
    return JSONResponse(status_code=status, content={"detail": detalle})


def _token_de_peticion(request: Request) -> Optional[str]:
    """Extrae el token de Authorization: Bearer, o None si no viene."""
    encabezado = request.headers.get("Authorization", "")
    if not encabezado:
        return None
    partes = encabezado.split(" ", 1)
    if len(partes) == 2 and partes[0].lower() == "bearer" and partes[1].strip():
        return partes[1].strip()
    return None


def _verificar_requerido(request: Request) -> Union[Dict, JSONResponse]:
    """Verifica el JWT de la petición. Devuelve los claims o una 401."""
    token = _token_de_peticion(request)
    if not token:
        return _respuesta(401, "Autenticación requerida")
    try:
        from backend.bootstrap.controlador import get_auth_service

        return get_auth_service().verificar_token(token)
    except ErrorAuth as error:
        return _respuesta(401, str(error))


async def auth_middleware(request: Request, call_next):
    """Guard global: valida el JWT (siempre que venga) y aplica la RBAC."""
    # Preflight CORS (OPTIONS): por especificación nunca trae Authorization.
    # Debe pasar al middleware de CORS (que corre por dentro) para que responda
    # con Access-Control-Allow-Origin; si este guard lo interceptara devolvería
    # un 401 sin esas cabeceras y el navegador bloquearía la petición real.
    if request.method == "OPTIONS":
        return await call_next(request)

    ruta = request.url.path
    permitidos = roles_permitidos(request.method, ruta)

    # Caché MSAL: cualquier JWT propio válido (sesión o alcance msal) abre
    # esta ruta; los claims quedan disponibles para el router (sub = usuario).
    if ruta == RUTA_MSAL_CACHE:
        claims = _verificar_requerido(request)
        if isinstance(claims, JSONResponse):
            return claims
        request.state.claims = claims
        return await call_next(request)

    # Los demás endpoints de /api/auth no validan token: un JWT vencido no
    # debe impedir que el usuario vuelva a iniciar sesión.
    if ruta.startswith("/api/auth/"):
        return await call_next(request)

    claims: Optional[Dict] = None
    token = _token_de_peticion(request)

    if token:
        try:
            from backend.bootstrap.controlador import get_auth_service

            claims = get_auth_service().verificar_token(token)
        except ErrorAuth as error:
            return _respuesta(401, str(error))
        # El token de caché MSAL (90 días) solo abre /api/auth/msal-cache.
        if claims.get("scope") == SCOPE_MSAL:
            return _respuesta(401, "Token no válido para esta ruta")

    if permitidos is None:
        # Ruta pública: si el token venía, ya se verificó arriba.
        return await call_next(request)

    if claims is None:
        return _respuesta(401, "Autenticación requerida")

    # Se deja el resultado a disposición de las dependencias del router
    # (defensa en profundidad en los endpoints de gestión de usuarios).
    request.state.claims = claims

    rol = claims.get("role")
    if rol not in permitidos:
        return _respuesta(403, "No tienes permiso para realizar esta acción")

    return await call_next(request)
