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
