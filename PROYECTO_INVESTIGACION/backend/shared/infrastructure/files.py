"""Rutas de ficheros compartidas.

En DESARROLLO las rutas se calculan con `__file__` y quedan dentro del
repositorio (carpetas versionadas):

* `PROYECTOS_UPLOADS_DIR` = `backend/shared/infrastructure/api/uploads/proyectos`
* `USUARIOS_UPLOADS_DIR`  = `backend/shared/infrastructure/api/uploads/usuarios`
* `UI_PUBLIC_DIR`         = `ui/public` (fondo.png, logos, íconos)

En la app EMPAQUETADA (PyInstaller `--onefile`) `__file__` apunta a la carpeta
temporal `_MEIxxxx`, que se borra al cerrar el proceso: ahí no se puede ni
leer ni escribir de forma persistente. Por eso, cuando `sys.frozen`, los datos
viven en un directorio persistente (`INGENIUS_DATOS_DIR`, que Electron pasa al
arraancar el `backend.exe`; si se ejecuta suelto, `%APPDATA%\\Ingenius\\datos`).
La primera vez ese directorio se "siembra" con los archivos incluidos en el
propio `.exe` vía `--add-data`.
"""

import os
import shutil
import sys
from pathlib import Path
from typing import Optional


def _dir_datos() -> Optional[Path]:
    """Raíz persistente de datos si la app está empaquetada; None en desarrollo."""
    variable = os.environ.get("INGENIUS_DATOS_DIR")
    if variable:
        return Path(variable)
    if getattr(sys, "frozen", False):
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
        return base / "Ingenius" / "datos"
    return None


DIR_DATOS: Optional[Path] = _dir_datos()


def _sembrar(origen_relativo: str, destino: Path) -> None:
    """Copia al directorio persistente los archivos empaquetados en el `.exe`.

    Solo archivos de primer nivel (no subcarpetas) y solo si aún no existen:
    lo que el Admin haya reemplazado se conserva entre sesiones y actualizaciones.
    """
    destino.mkdir(parents=True, exist_ok=True)
    raiz = getattr(sys, "_MEIPASS", None)
    if not raiz:
        return
    origen = Path(raiz) / origen_relativo
    if not origen.is_dir():
        return
    for item in origen.iterdir():
        if item.is_file():
            copia = destino / item.name
            if not copia.exists():
                shutil.copy2(item, copia)


if DIR_DATOS is not None:
    # Modo empaquetado: todo el estado vive en el directorio persistente.
    UI_PUBLIC_DIR = str(DIR_DATOS / "imagenes")
    PROYECTOS_UPLOADS_DIR = str(DIR_DATOS / "uploads" / "proyectos")
    USUARIOS_UPLOADS_DIR = str(DIR_DATOS / "uploads" / "usuarios")
    # Originales incluidos en el .exe:
    #   --add-data "ui\public;datos/imagenes"
    #   --add-data "backend\shared\infrastructure\api\uploads\proyectos;datos/uploads/proyectos"
    _sembrar(os.path.join("datos", "imagenes"), Path(UI_PUBLIC_DIR))
    _sembrar(os.path.join("datos", "uploads", "proyectos"), Path(PROYECTOS_UPLOADS_DIR))
    Path(USUARIOS_UPLOADS_DIR).mkdir(parents=True, exist_ok=True)
else:
    # Desarrollo: rutas históricas del repositorio (sin cambios).
    PROYECTOS_UPLOADS_DIR = str(Path(__file__).resolve().parent / "api" / "uploads" / "proyectos")

    # Fotos de perfil de los usuarios (página de Configuración del SuperAdmin).
    # La columna usuarios.foto_url es VARCHAR(500): no admite data-URLs, así que
    # el archivo vive en disco y la BD guarda la URL relativa
    # (/api/usuarios/{id}/foto), igual que los proyectos con sus imágenes.
    USUARIOS_UPLOADS_DIR = str(Path(__file__).resolve().parent / "api" / "uploads" / "usuarios")

    # Carpeta pública del front (ui/public): allí viven fondo.png, los logos y
    # los íconos de la interfaz. La página de Configuración del Admin reemplaza
    # estos archivos CON EL MISMO NOMBRE para que las referencias del código
    # (./fondo.png, ./Artículo.png, ...) sigan funcionando sin cambios.
    UI_PUBLIC_DIR = str(Path(__file__).resolve().parents[3] / "ui" / "public")

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

# Tamaño máximo de una foto de perfil (5 MB).
MAX_FOTO_BYTES = 5 * 1024 * 1024


def ensure_proyectos_uploads_dir() -> str:
    os.makedirs(PROYECTOS_UPLOADS_DIR, exist_ok=True)
    return PROYECTOS_UPLOADS_DIR


def ensure_usuarios_uploads_dir() -> str:
    os.makedirs(USUARIOS_UPLOADS_DIR, exist_ok=True)
    return USUARIOS_UPLOADS_DIR
