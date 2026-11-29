"""Configuración de infraestructura sin reglas de negocio."""

from dataclasses import dataclass
import os
import sys
from dotenv import load_dotenv


def cargar_env() -> None:
    """Carga el `.env` tanto en desarrollo como en el ejecutable empaquetado.

    En desarrollo `load_dotenv()` busca el archivo subiendo desde la carpeta
    de este módulo (`backend/bootstrap`) hasta la raíz del repositorio, donde
    vive el `.env`.

    Al empaquetar con PyInstaller (`sys.frozen`) esa búsqueda parte del
    directorio de trabajo del proceso y no encuentra nada, así que se miran
    explícitamente las dos rutas posibles: dentro del propio `.exe` (si se
    compiló con `--add-data ".env;."`) y junto al `.exe` (si se copió el
    archivo a mano). Si ninguna existe se deja que `load_dotenv()` haga su
    búsqueda normal, sin lanzar error.
    """
    if getattr(sys, "frozen", False):
        raiz = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
        candidatas = [
            os.path.join(raiz, ".env"),  # empaquetado con --add-data ".env;."
            os.path.join(os.path.dirname(sys.executable), ".env"),  # junto al .exe
        ]
        for ruta in candidatas:
            if os.path.isfile(ruta):
                load_dotenv(ruta)
                return
        load_dotenv()
        return

    load_dotenv()


@dataclass(frozen=True)
class MySQLSettings:
    host: str
    database: str
    user: str
    password: str


def mysql_settings() -> MySQLSettings:
    cargar_env()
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
    cargar_env()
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
    cargar_env()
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
    cargar_env()
    return os.getenv(
        "CHROME_EXECUTABLE_PATH",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    )


def excel_generados_dir() -> str:
    """Carpeta donde el extractor deposita los Excel."""
    cargar_env()
    por_defecto = os.path.join(
        os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
        "..",
        "Excel_Generados",
    )
    ruta = os.getenv("EXCEL_GENERADOS_DIR", os.path.normpath(por_defecto))
    os.makedirs(ruta, exist_ok=True)
    return ruta