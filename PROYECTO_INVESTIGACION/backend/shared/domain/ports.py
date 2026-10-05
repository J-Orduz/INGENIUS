"""CatalogoRevistas es el contrato de lectura del catalogo de revistas (Indice Nacional + Publindex homologado). 
Lo consumen varios slices, por eso vive en el kernel compartido en lugar de duplicarse"""

from dataclasses import dataclass
from datetime import date
from typing import List, Optional, Protocol


@dataclass(frozen=True)
class RevistaResuelta:
    """Resultado de resolver una revista en el catalogo. clasificacion es None cuando el ISSN existe pero no hay vigencia que
    cubra el año consultado"""

    issn: Optional[str]
    nombre: Optional[str]
    tipo_revista: Optional[int]
    clasificacion: Optional[str]
    origen: str
    fecha_inicial: Optional[date] = None
    fecha_final: Optional[date] = None
    anio: Optional[int] = None

    @property
    def encontrado(self) -> bool:
        return self.clasificacion is not None

    def revista_id(self) -> int:
        """Id interno de la revista, extraído de la marca `columna=valor` que
        deja el adaptador cuando el match fue por nombre."""
        return int(str(self.issn).split("=")[-1])


class CatalogoRevistas(Protocol):
    """Puerto de salida para consultar y sincronizar el catalogo."""

    # Lectura
    def resolver(
        self,
        anio: Optional[int],
        issn: Optional[str] = None,
        nombre_revista: Optional[str] = None,
    ) -> Optional[RevistaResuelta]:
        """Resuelve por ISSN y, si falla, por nombre normalizado.
           Devuelve None si el catalogo no conoce la revista."""
        ...

    def buscar_por_nombre(self, nombre_revista: Optional[str]) -> List[RevistaResuelta]:
        ...

    # Escritura (sincronizacion)
    def sincronizar_nacionales(
        self, registros, reemplazar: bool = True
    ) -> dict: ...

    def sincronizar_homologadas(
        self, registros, reemplazar: bool = True
    ) -> dict: ...

    def reclasificar_articulos(self, solo_sin_match: bool = False) -> dict: ...