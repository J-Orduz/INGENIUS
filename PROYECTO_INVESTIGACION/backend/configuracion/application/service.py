"""Casos de uso de configuración visual: paleta de colores e imágenes."""

from typing import Dict, List, Optional

from backend.configuracion.domain.entities import (
    CATEGORIAS_VALIDAS,
    COLOR_HEX_RE,
    IMAGENES_POR_NOMBRE,
    PALETA_ORIGINAL,
    PALETA_GRUPOS,
)
from backend.configuracion.domain.errors import ErrorConfiguracion, ImagenNoEncontrada
from backend.configuracion.domain.ports import PaletaRepository, RepositorioImagenes

MAX_IMAGEN_BYTES = 5 * 1024 * 1024  # 5 MB


class ConfiguracionService:
    def __init__(self, paleta: PaletaRepository, imagenes: RepositorioImagenes) -> None:
        self._paleta = paleta
        self._imagenes = imagenes

    # Paleta
    def obtener_paleta(self) -> Dict:
        """Paleta efectiva + grupos para la UI + si es original."""
        custom = self._paleta.leer()
        actual = dict(PALETA_ORIGINAL)
        personalizada = bool(custom)
        if custom:
            # Solo se sobrescriben las claves válidas; el resto usa el original.
            for variable, valor in custom.items():
                if variable in PALETA_ORIGINAL and COLOR_HEX_RE.match(str(valor).strip()):
                    actual[variable] = str(valor).strip()
        grupos = [
            {
                "grupo": nombre,
                "colores": [
                    {
                        "variable": variable,
                        "etiqueta": etiqueta,
                        "original": original,
                        "actual": actual[variable],
                    }
                    for variable, original, etiqueta in pares
                ],
            }
            for nombre, pares in PALETA_GRUPOS
        ]
        return {
            "grupos": grupos,
            "colores": actual,
            "original": PALETA_ORIGINAL,
            "personalizada": personalizada,
        }

    def guardar_paleta(self, colores: Optional[Dict[str, str]]) -> Dict:
        if not isinstance(colores, dict) or not colores:
            raise ErrorConfiguracion("Debes enviar al menos un color.")
        desconocidas = [k for k in colores if k not in PALETA_ORIGINAL]
        if desconocidas:
            raise ErrorConfiguracion(
                "Variables de color no reconocidas: " + ", ".join(sorted(desconocidas))
            )
        limpios: Dict[str, str] = {}
        for variable, valor in colores.items():
            if not isinstance(valor, str) or not COLOR_HEX_RE.match(valor.strip()):
                raise ErrorConfiguracion(f"Valor inválido para {variable}: {valor!r} (usa #rgb o #rrggbb).")
            limpios[variable] = valor.strip().lower()
        self._paleta.guardar(limpios)
        return self.obtener_paleta()

    def restablecer_paleta(self) -> Dict:
        self._paleta.eliminar()
        return self.obtener_paleta()

    # Imágenes
    def listar_imagenes(self, categoria: Optional[str] = None) -> List[Dict]:
        if categoria is not None and categoria not in CATEGORIAS_VALIDAS:
            raise ErrorConfiguracion(f"Categoría inválida: {categoria!r}.")
        return [
            meta
            for meta in self._imagenes.metadatos()
            if categoria is None or meta["categoria"] == categoria
        ]

    def reemplazar_imagen(self, nombre: str, contenido: bytes) -> Dict:
        if nombre not in IMAGENES_POR_NOMBRE:
            raise ImagenNoEncontrada(nombre)
        if not contenido:
            raise ErrorConfiguracion("El archivo está vacío.")
        if len(contenido) > MAX_IMAGEN_BYTES:
            raise ErrorConfiguracion("La imagen supera el máximo de 5 MB.")
        try:
            return self._imagenes.reemplazar(nombre, contenido)
        except ErrorConfiguracion:
            raise
        except Exception as exc:  # Pillow no pudo abrirlo / error de escritura
            raise ErrorConfiguracion(
                f"No se pudo procesar el archivo como imagen: {exc}"
            ) from exc
