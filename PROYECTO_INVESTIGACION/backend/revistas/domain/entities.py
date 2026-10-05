from dataclasses import dataclass, field
from datetime import date
from typing import Dict, List, Optional, Tuple

CLASIFICACIONES = ("A1", "A2", "B", "C")
TIPOS_ISSN = ("P", "E", "L")

# tipo_revista que guarda ARTICULOS.tipo_revista
TIPO_NACIONAL = 1
TIPO_INTERNACIONAL = 2


@dataclass(frozen=True)
class RegistroVigencia:
    fecha_inicial: date
    fecha_final: date
    clasificacion: str

    def valido(self) -> bool:
        return (
            self.clasificacion in CLASIFICACIONES
            and self.fecha_inicial is not None
            and self.fecha_final is not None
            and self.fecha_final >= self.fecha_inicial
        )


@dataclass(frozen=True)
class RevistaNacionalRegistro:
    """Una revista del Índice Nacional con sus ISSN y su historial de años."""

    nombre: str
    issns: Tuple[Tuple[str, str], ...] = ()          # (issn_normalizado, tipo P/E/L)
    publicaciones: Tuple[Tuple[int, str], ...] = ()   # (anio, clasificacion)

    def clave(self) -> str:
        from backend.shared.domain.value_objects import NombreRevista

        return NombreRevista(self.nombre).clave()


@dataclass(frozen=True)
class RevistaHomologadaRegistro:
    """Una revista del Publindex homologado con sus ISSN y sus vigencias."""

    nombre: str
    issns: Tuple[Tuple[str, str], ...] = ()
    vigencias: Tuple[RegistroVigencia, ...] = ()

    def clave(self) -> str:
        from backend.shared.domain.value_objects import NombreRevista

        return NombreRevista(self.nombre).clave()


@dataclass
class ResultadoParseo:
    """Salida de un parser: registros válidos + diagnóstico de los descartados."""

    registros: List[object] = field(default_factory=list)
    filas_leidas: int = 0
    filas_validas: int = 0
    filas_invalidas: int = 0
    motivo_invalidas: Dict[str, int] = field(default_factory=dict)
    conflictos: List[dict] = field(default_factory=list)

    def descartar(self, motivo: str) -> None:
        self.filas_invalidas += 1
        self.motivo_invalidas[motivo] = self.motivo_invalidas.get(motivo, 0) + 1

    def reporte(self) -> dict:
        return {
            "filas_leidas": self.filas_leidas,
            "filas_validas": self.filas_validas,
            "filas_invalidas": self.filas_invalidas,
            "motivo_invalidas": dict(self.motivo_invalidas),
            "conflictos": list(self.conflictos),
        }


@dataclass
class ResumenSincronizacion:
    """Informe de una sincronización."""

    tipo: str
    revistas_insertadas: int = 0
    revistas_actualizadas: int = 0
    issn_insertados: int = 0
    issn_actualizados: int = 0
    publicacion_insertadas: int = 0
    vigencia_insertadas: int = 0
    vigencia_actualizadas: int = 0
    omitidos: int = 0
    conflictos_issn: List[dict] = field(default_factory=list)
    parseo: Optional[dict] = None

    def to_dict(self) -> dict:
        return {
            "tipo": self.tipo,
            "revistas_insertadas": self.revistas_insertadas,
            "revistas_actualizadas": self.revistas_actualizadas,
            "issn_insertados": self.issn_insertados,
            "issn_actualizados": self.issn_actualizados,
            "publicacion_insertadas": self.publicacion_insertadas,
            "vigencia_insertadas": self.vigencia_insertadas,
            "vigencia_actualizadas": self.vigencia_actualizadas,
            "omitidos": self.omitidos,
            "conflictos_issn": self.conflictos_issn,
            "parseo": self.parseo,
        }