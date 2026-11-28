"""Adaptador de imágenes administrables (ui/public).

Lee las dimensiones reales de cada archivo con Pillow (para indicarle al
Admin el tamaño que debe respetar) y reemplaza archivos conservando
SIEMPRE el mismo nombre, de modo que las referencias del código del front
(./fondo.png, ./Artículo.png, ...) no cambian.
"""

import io
import os
from typing import Dict, List

from PIL import Image

from backend.configuracion.domain.entities import IMAGENES, ImagenApp
from backend.shared.infrastructure.files import UI_PUBLIC_DIR

# Tamaño sugerido cuando la imagen aún no existe y no hay referencia.
TAMANO_SUGERIDO = (64, 64)


class ImagenesAppAdapter:
    def _ruta(self, nombre: str) -> str:
        return os.path.join(UI_PUBLIC_DIR, nombre)

    def _dimensiones(self, nombre: str):
        """(ancho, alto) del archivo en disco, o None si no existe."""
        ruta = self._ruta(nombre)
        if not os.path.exists(ruta):
            return None
        try:
            with Image.open(ruta) as imagen:
                return imagen.size
        except Exception:
            return None

    def _dimensiones_sugeridas(self, entrada: ImagenApp):
        """Tamaño a recomendar: el propio si existe; si no, el del archivo
        de referencia (similar_a) o el tamaño por defecto."""
        propias = self._dimensiones(entrada.nombre)
        if propias:
            return propias
        if entrada.similar_a:
            referencia = self._dimensiones(entrada.similar_a)
            if referencia:
                return referencia
        return TAMANO_SUGERIDO

    def metadatos(self) -> List[Dict]:
        resultado = []
        for entrada in IMAGENES:
            propias = self._dimensiones(entrada.nombre)
            sugerido = self._dimensiones_sugeridas(entrada)
            resultado.append(
                {
                    "nombre": entrada.nombre,
                    "categoria": entrada.categoria,
                    "descripcion": entrada.descripcion,
                    "existe": propias is not None,
                    "ancho": propias[0] if propias else None,
                    "alto": propias[1] if propias else None,
                    "sugerido_ancho": sugerido[0],
                    "sugerido_alto": sugerido[1],
                    "url": f"/{entrada.nombre}",
                }
            )
        return resultado

    def reemplazar(self, nombre: str, contenido: bytes) -> Dict:
        """Guarda el contenido como {nombre} en ui/public y devuelve sus
        metadatos. Cualquier formato que Pillow abra se re codifica a PNG
        (el nombre termina en .png: el Content-Type debe corresponder)."""
        with Image.open(io.BytesIO(contenido)) as imagen:
            imagen.load()
            formato = (imagen.format or "").upper()
            if formato == "PNG":
                # Se conservan los bytes originales tal cual.
                bytes_png = contenido
            else:
                # Se recodifica (jpg/webp/gif/primer cuadro) a PNG.
                if imagen.mode not in ("RGB", "RGBA"):
                    imagen = imagen.convert("RGBA")
                buffer = io.BytesIO()
                imagen.save(buffer, format="PNG")
                bytes_png = buffer.getvalue()
            ancho, alto = imagen.size

        with open(self._ruta(nombre), "wb") as archivo:
            archivo.write(bytes_png)

        return {"nombre": nombre, "ancho": ancho, "alto": alto, "url": f"/{nombre}"}
