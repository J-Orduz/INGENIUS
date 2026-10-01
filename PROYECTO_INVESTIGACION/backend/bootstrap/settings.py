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