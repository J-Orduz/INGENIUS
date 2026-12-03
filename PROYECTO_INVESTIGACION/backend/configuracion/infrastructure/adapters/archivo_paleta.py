"""Adaptador de persistencia de la paleta (archivo JSON).

Sin archivo = la aplicación usa la paleta original de variables.css.
El archivo se crea al primer "Guardar" del Admin y se borra al
"Restablecer a la original".
"""

import json
import os
from typing import Dict, Optional

from backend.shared.infrastructure.files import DIR_DATOS

# En desarrollo el JSON vive junto a este adaptador (repositorio); empaquetado,
# en el directorio persistente: dentro de _MEIxxxx se perdería al cerrar el .exe.
PALETA_JSON = (
    os.path.join(str(DIR_DATOS), "paleta.json")
    if DIR_DATOS is not None
    else os.path.join(os.path.dirname(os.path.abspath(__file__)), "paleta.json")
)


class ArchivoPaletaRepository:
    def leer(self) -> Optional[Dict[str, str]]:
        if not os.path.exists(PALETA_JSON):
            return None
        try:
            with open(PALETA_JSON, "r", encoding="utf-8") as archivo:
                datos = json.load(archivo)
            return datos if isinstance(datos, dict) else None
        except (OSError, ValueError):
            # Archivo corrupto: se ignora y se usa la paleta original.
            return None

    def guardar(self, colores: Dict[str, str]) -> None:
        os.makedirs(os.path.dirname(PALETA_JSON), exist_ok=True)
        with open(PALETA_JSON, "w", encoding="utf-8") as archivo:
            json.dump(colores, archivo, ensure_ascii=False, indent=2, sort_keys=True)

    def eliminar(self) -> None:
        if os.path.exists(PALETA_JSON):
            os.remove(PALETA_JSON)
