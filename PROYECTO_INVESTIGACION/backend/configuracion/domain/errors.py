"""Errores de dominio del slice configuración. El router los traduce a HTTP."""


class ErrorConfiguracion(Exception):
    """Base de los errores de configuración visual (paleta/imagenes)."""


class ImagenNoEncontrada(ErrorConfiguracion):
    """El nombre solicitado no pertenece al catálogo de imágenes."""
