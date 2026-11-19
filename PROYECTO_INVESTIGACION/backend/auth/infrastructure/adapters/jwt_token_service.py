"""Emisión y validación del JWT propio del backend (HS256).

Dos tipos de token, ambos firmados con el mismo secreto:
- Sesión (TTL de 8 horas): claims sub/username/role. Abre todas las rutas.
- Caché MSAL (TTL de 90 días): claims sub/username con scope "msal-cache".
  Solo sirve para leer/escribir la caché serializada de Microsoft, de modo
  que la renovación silenciosa siga funcionando cuando la sesión de 8 h
  venza.
"""

import time
from typing import Dict

import jwt

from backend.auth.domain.entities import JWT_TTL_SEGUNDOS
from backend.auth.domain.errors import TokenInvalido
from backend.bootstrap.settings import auth_settings

ALGORITMO = "HS256"


class JwtTokenService:
    def firmar(self, claims: Dict, ttl: int = JWT_TTL_SEGUNDOS) -> str:
        ahora = int(time.time())
        payload = dict(claims)
        payload["iat"] = ahora
        payload["exp"] = ahora + ttl
        return jwt.encode(payload, auth_settings().jwt_secret, algorithm=ALGORITMO)

    def verificar(self, token: str) -> Dict:
        """Decodifica firma y vigencia. Exige sub (y exp, que PyJWT valida
        solo si está presente en el payload). El resto de claims (role o
        scope) los interpreta cada consumidor: los guards exigen role y la
        ruta de caché MSAL exige scope."""
        try:
            return jwt.decode(
                token,
                auth_settings().jwt_secret,
                algorithms=[ALGORITMO],
                options={"require": ["exp", "sub"]},
            )
        except jwt.ExpiredSignatureError:
            raise TokenInvalido("La sesión ha expirado, inicie sesión de nuevo")
        except jwt.InvalidTokenError:
            raise TokenInvalido("Token inválido")
