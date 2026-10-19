"""Adaptador de envío de correos con la API de Brevo (transaccional)."""

import json
import urllib.error
import urllib.request
from typing import Any, Dict

from backend.bootstrap.settings import brevo_settings

# Endpoint transaccional de correo de la API v3 de Brevo.
BREVO_API_URL = "https://api.brevo.com/v3/smtp/email"


class BrevoMailer:
    """Envía correos llamando a la API de Brevo con la clave del .env."""

    def enviar(self, asunto: str, cuerpo: str) -> Dict[str, Any]:
        cfg = brevo_settings()
        if not cfg.api_key:
            return {"success": False, "error": "Falta la clave de la API de Brevo (BREVO_API_KEY)"}
        if not cfg.sender:
            return {"success": False, "error": "Falta el correo remitente (BREVO_SENDER)"}
        if not cfg.destinatario:
            return {"success": False, "error": "Falta el correo destinatario (BREVO_DESTINATARIO)"}

        payload = {
            "sender": {"email": cfg.sender, "name": "Alertas INGENIUS-UIFI"},
            "to": [{"email": cfg.destinatario}],
            "subject": asunto,
            "textContent": cuerpo,
        }

        peticion = urllib.request.Request(
            BREVO_API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "accept": "application/json",
                "api-key": cfg.api_key,
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(peticion, timeout=30) as respuesta:
                cuerpo_respuesta = respuesta.read().decode("utf-8", "replace")
                if 200 <= respuesta.status < 300:
                    return {"success": True, "data": _seguro_json(cuerpo_respuesta)}
                return {
                    "success": False,
                    "error": f"Brevo respondió HTTP {respuesta.status}: {cuerpo_respuesta}",
                }
        except urllib.error.HTTPError as error:
            detalle = error.read().decode("utf-8", "replace") if error.fp else ""
            return {
                "success": False,
                "error": f"Brevo rechazó la petición (HTTP {error.code}): {detalle or str(error)}",
            }
        except Exception as error:
            return {"success": False, "error": f"Error llamando a la API de Brevo: {error}"}


def _seguro_json(texto: str) -> Any:
    try:
        return json.loads(texto)
    except Exception:
        return texto
