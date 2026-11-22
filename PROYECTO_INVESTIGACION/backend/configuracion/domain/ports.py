"""Puertos del slice configuración: lo que la aplicación necesita."""

from typing import Dict, List, Optional, Protocol


class PaletaRepository(Protocol):
    """Persistencia de la paleta personalizada (archivo JSON; sin archivo
    significa que la aplicación usa la paleta original)."""

    def leer(self) -> Optional[Dict[str, str]]: ...

    def guardar(self, colores: Dict[str, str]) -> None: ...

    def eliminar(self) -> None: ...


class RepositorioImagenes(Protocol):
    """Lectura/escritura de las imágenes administrables (ui/public)."""

    def metadatos(self) -> List[Dict]: ...

    def reemplazar(self, nombre: str, contenido: bytes) -> Dict: ...
