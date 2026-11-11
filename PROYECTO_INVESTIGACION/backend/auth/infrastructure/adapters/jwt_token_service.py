"""Emisión y validación del JWT propio del backend (HS256, TTL de 8 horas)."""

import time
from typing import Dict

import jwt

from backend.auth.domain.entities import JWT_TTL_SEGUNDOS
from backend.auth.domain.errors import TokenInvalido
from backend.bootstrap.settings import auth_settings

ALGORITMO = "HS256"


class JwtTokenService:
    def firmar(self, claims: Dict) -> str:
        ahora = int(time.time())
        payload = dict(claims)
        payload["iat"] = ahora
        payload["exp"] = ahora + JWT_TTL_SEGUNDOS  # exactamente 8 horas
        return jwt.encode(payload, auth_settings().jwt_secret, algorithm=ALGORITMO)

    def verificar(self, token: str) -> Dict:
        try:
            return jwt.decode(
                token,
                auth_settings().jwt_secret,
                algorithms=[ALGORITMO],
                options={"require": ["exp", "sub", "role"]},
            )
        except jwt.ExpiredSignatureError:
            raise TokenInvalido("La sesión ha expirado, inicie sesión de nuevo")
        except jwt.InvalidTokenError as error:
            raise TokenInvalido("Token inválido")
