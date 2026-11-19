"""Configuración de infraestructura sin reglas de negocio."""

from dataclasses import dataclass
import os
from dotenv import load_dotenv

@dataclass(frozen=True)
class MySQLSettings:
    host: str
    database: str
    user: str
    password: str


def mysql_settings() -> MySQLSettings:
    load_dotenv()
    return MySQLSettings(
        host=os.getenv("BD_HOST"),
        database=os.getenv("BD_NAME"),
        user=os.getenv("BD_USER"),
        password=os.getenv("BD_PASSWORD"),
    )


@dataclass(frozen=True)
class BrevoSettings:
    """Configuración para el envío de correos con la API de Brevo."""

    api_key: str
    sender: str
    destinatario: str


def brevo_settings() -> BrevoSettings:
    """Configuración de Brevo para el envío de alertas.

    En el .env se definen: BREVO_API_KEY (clave de la API de Brevo),
    BREVO_SENDER (correo remitente) y
    BREVO_DESTINATARIO (correo que recibe las alertas).
    """
    load_dotenv()
    return BrevoSettings(
        api_key=os.getenv("BREVO_API_KEY", ""),
        sender=os.getenv("BREVO_SENDER", ""),
        destinatario=os.getenv("BREVO_DESTINATARIO", ""),
    )


@dataclass(frozen=True)
class AuthSettings:
    """Configuración de autenticación: JWT propio y Microsoft Entra ID.

    En el .env se definen: JWT_SECRET (clave secreta para firmar el JWT),
    AZURE_CLIENT_ID (Application ID de la app registrada en Entra ID) y
    AZURE_TENANT_ID (directorio tenant, "common" por defecto).
    """

    jwt_secret: str
    azure_client_id: str
    azure_tenant_id: str


def auth_settings() -> AuthSettings:
    load_dotenv()
    secreto = os.getenv("JWT_SECRET", "").strip()
    if not secreto:
        secreto = "uifi-jwt-secret-desarrollo"
        print("Advertencia: JWT_SECRET no definido en .env; se usa un secreto de desarrollo (no usar en producción).")
    return AuthSettings(
        jwt_secret=secreto,
        azure_client_id=os.getenv("AZURE_CLIENT_ID", "").strip(),
        azure_tenant_id=(os.getenv("AZURE_TENANT_ID", "").strip() or "common"),
    )


def chrome_executable_path() -> str:
    """Ruta de Chrome para pyppeteer."""
    load_dotenv()
    return os.getenv(
        "CHROME_EXECUTABLE_PATH",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    )


def excel_generados_dir() -> str:
    """Carpeta donde el extractor deposita los Excel."""
    load_dotenv()
    por_defecto = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "..",
        "Excel_Generados",
    )
    ruta = os.getenv("EXCEL_GENERADOS_DIR", os.path.normpath(por_defecto))
    os.makedirs(ruta, exist_ok=True)
    return ruta