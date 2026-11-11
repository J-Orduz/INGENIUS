"""Validación del id_token de Microsoft Entra ID (OpenID Connect).

Flujo: se toma el header del token para obtener su "kid", se descarga (y
cachea) el JWKS publicado por Entra y se verifica la firma RS256, además de
la audiencia (AZURE_CLIENT_ID) y el emisor (tenant configurado). Cualquier
fallo se traduce en MicrosoftTokenInvalido.
"""

import json
import time
from typing import Dict, List, Optional

import httpx
import jwt

from backend.auth.domain.errors import MicrosoftNoConfigurado, MicrosoftTokenInvalido
from backend.bootstrap.settings import auth_settings

TTL_CACHE_SEGUNDOS = 300  # 5 minutos con la discovery/JWKS en memoria


class MicrosoftIdTokenVerifier:
    def __init__(self):
        self._discovery: Optional[Dict] = None
        self._discovery_en: float = 0.0
        self._jwks: Optional[Dict] = None
        self._jwks_en: float = 0.0

    def verificar(self, id_token: str) -> Dict:
        settings = auth_settings()
        if not settings.azure_client_id:
            raise MicrosoftNoConfigurado(
                "Microsoft no está configurado: defina AZURE_CLIENT_ID en el .env"
            )

        try:
            header = jwt.get_unverified_header(id_token)
        except jwt.InvalidTokenError:
            raise MicrosoftTokenInvalido("id_token de Microsoft malformado")

        clave = self._buscar_clave(header.get("kid"), forzar_refresco=False)
        if clave is None:
            # El JWKS pudo rotar: se refresca una vez y se reintenta.
            clave = self._buscar_clave(header.get("kid"), forzar_refresco=True)
        if clave is None:
            raise MicrosoftTokenInvalido("No se encontró la clave pública de Microsoft")

        try:
            clave_publica = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(clave))
            claims = jwt.decode(
                id_token,
                clave_publica,
                algorithms=["RS256"],
                audience=settings.azure_client_id,
                options={"verify_at_hash": False},
            )
        except jwt.ExpiredSignatureError:
            raise MicrosoftTokenInvalido("id_token de Microsoft expirado")
        except jwt.InvalidAudienceError:
            raise MicrosoftTokenInvalido("id_token emitido para otra aplicación")
        except jwt.InvalidTokenError:
            raise MicrosoftTokenInvalido("id_token de Microsoft no válido")

        self._validar_emisor(claims, settings.azure_tenant_id)
        return claims


    def _validar_emisor(self, claims: Dict, tenant: str) -> None:
        issuer = str(claims.get("iss", ""))
        if not (
            issuer.startswith("https://login.microsoftonline.com/")
            or issuer.startswith("https://sts.windows.net/")
        ):
            raise MicrosoftTokenInvalido("Emisor del id_token no reconocido")
        # Con un tenant fijo, el token debe pertenecer a ese tenant.
        if tenant and tenant.lower() not in ("common", "consumers", "organizations"):
            if f"/{tenant}/" not in issuer and f"/{tenant}" not in issuer:
                raise MicrosoftTokenInvalido("id_token de otro tenant")

    def _buscar_clave(self, kid: Optional[str], forzar_refresco: bool) -> Optional[Dict]:
        if not kid:
            return None
        jwks = self._obtener_jwks(forzar_refresco)
        clave = self._encontrar_por_kid(jwks, kid)
        if clave is None and not forzar_refresco:
            jwks = self._obtener_jwks(forzar_refresco=True)
            clave = self._encontrar_por_kid(jwks, kid)
        return clave

    @staticmethod
    def _encontrar_por_kid(jwks: Dict, kid: str) -> Optional[Dict]:
        for clave in jwks.get("keys", []):
            if clave.get("kid") == kid and clave.get("kty") == "RSA":
                return clave
        return None

    def _obtener_jwks(self, forzar: bool) -> Dict:
        ahora = time.monotonic()
        if not forzar and self._jwks and (ahora - self._jwks_en) < TTL_CACHE_SEGUNDOS:
            return self._jwks
        uri = self._obtener_discovery().get("jwks_uri")
        if not uri:
            raise MicrosoftTokenInvalido("Entra ID no publica su JWKS (OpenID discovery)")
        datos = self._descargar(uri)
        self._jwks = datos
        self._jwks_en = time.monotonic()
        return datos

    def _obtener_discovery(self) -> Dict:
        ahora = time.monotonic()
        if self._discovery and (ahora - self._discovery_en) < TTL_CACHE_SEGUNDOS:
            return self._discovery
        tenant = auth_settings().azure_tenant_id or "common"
        uri = (
            f"https://login.microsoftonline.com/{tenant}/v2.0/"
            ".well-known/openid-configuration"
        )
        datos = self._descargar(uri)
        self._discovery = datos
        self._discovery_en = time.monotonic()
        return datos

    @staticmethod
    def _descargar(uri: str) -> Dict:
        try:
            respuesta = httpx.get(uri, timeout=10.0)
            respuesta.raise_for_status()
            return respuesta.json()
        except (httpx.HTTPError, ValueError) as error:
            raise MicrosoftTokenInvalido(
                f"No se pudo consultar a Microsoft: {error}"
            )
