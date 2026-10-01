"""Rutas de ficheros compartidas.

`PROYECTOS_UPLOADS_DIR` conserva la ubicación histórica
(`backend/shared/infrastructure/api/uploads/proyectos`), que antes se
calculaba con `__file__` desde `legacy_app.py`. Al extraer el router de
proyectos curriculares a su slice, el `__file__` cambió, así que la ruta se
ancla aquí para no alterar el comportamiento.
"""

import os
from pathlib import Path

PROYECTOS_UPLOADS_DIR = str(Path(__file__).resolve().parent / "api" / "uploads" / "proyectos")

ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


def ensure_proyectos_uploads_dir() -> str:
    os.makedirs(PROYECTOS_UPLOADS_DIR, exist_ok=True)
    return PROYECTOS_UPLOADS_DIR
