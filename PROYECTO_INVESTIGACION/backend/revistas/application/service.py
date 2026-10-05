"""Casos de uso del catálogo de revistas. Solo conocen domain."""

import os
from typing import Optional
from backend.revistas.domain.entities import ResumenSincronizacion
from backend.revistas.domain.errors import (
    ArchivoNoSoportadoError,
    RegistroInvalidoError,
)
from backend.shared.domain.errors import ValidationError
from backend.shared.domain.ports import CatalogoRevistas
from backend.shared.domain.result import Result

EXTENSIONES_NACIONALES = {".csv"}
EXTENSIONES_HOMOLOGADAS = {".pdf"}


class RevistasService:
    def __init__(
        self,
        catalogo: CatalogoRevistas,
        parser_nacional=None,
        parser_homologadas=None,
    ):
        self.catalogo = catalogo
        self.parser_nacional = parser_nacional
        self.parser_homologadas = parser_homologadas

    # Sincronización
    def sincronizar_nacionales(self, ruta: str, reemplazar: bool = True) -> Result[dict]:
        try:
            self._validar_extension(ruta, EXTENSIONES_NACIONALES)
            if self.parser_nacional is None:
                raise RegistroInvalidoError("El slice no tiene parser de nacionales configurado")
            parseo = self.parser_nacional.parse(ruta)
            if not parseo.registros:
                raise RegistroInvalidoError(
                    "El CSV no produjo ninguna revista válida: "
                    f"{parseo.filas_invalidas} filas descartadas ({parseo.motivo_invalidas})"
                )
            resumen = self.catalogo.sincronizar_nacionales(parseo.registros, reemplazar)
            resumen["parseo"] = parseo.reporte()
            return Result.ok(resumen)
        except (ArchivoNoSoportadoError, RegistroInvalidoError, ValidationError) as error:
            return Result.fail(str(error))
        except Exception as error:  # pragma: no cover - fallo de infraestructura
            return Result.fail(f"Error al sincronizar el Índice Nacional: {error}")

    def sincronizar_homologadas(
        self, ruta: str, tipo_layout: Optional[str] = None, reemplazar: bool = True
    ) -> Result[dict]:
        try:
            self._validar_extension(ruta, EXTENSIONES_HOMOLOGADAS)
            if self.parser_homologadas is None:
                raise RegistroInvalidoError("El slice no tiene parser de homologadas configurado")
            parseo = self.parser_homologadas.parse(ruta, tipo=tipo_layout)
            if not parseo.registros:
                raise RegistroInvalidoError(
                    f"El PDF no produjo ninguna revista válida: {parseo.filas_invalidas} "
                    f"filas descartadas ({parseo.motivo_invalidas})"
                )
            resumen = self.catalogo.sincronizar_homologadas(parseo.registros, reemplazar)
            resumen["parseo"] = parseo.reporte()
            return Result.ok(resumen)
        except (ArchivoNoSoportadoError, RegistroInvalidoError, ValidationError) as error:
            return Result.fail(str(error))
        except Exception as error:  # pragma: no cover
            return Result.fail(f"Error al sincronizar las revistas homologadas: {error}")

    # Consulta y mantenimiento
    def reclasificar_articulos(self, solo_sin_match: bool = False) -> Result[dict]:
        try:
            return Result.ok(self.catalogo.reclasificar_articulos(solo_sin_match))
        except Exception as error:  # pragma: no cover
            return Result.fail(f"Error al reclasificar los artículos: {error}")

    def resolver(
        self, anio: Optional[int], issn: Optional[str] = None, nombre: Optional[str] = None
    ) -> Result[dict]:
        try:
            resuelta = self.catalogo.resolver(anio, issn=issn, nombre_revista=nombre)
            if not resuelta:
                return Result.fail(
                    f"El catálogo no conoce la revista (issn={issn}, nombre={nombre})"
                )
            return Result.ok({
                "encontrado": resuelta.encontrado,
                "nombre": resuelta.nombre,
                "tipo_revista": resuelta.tipo_revista,
                "clasificacion": resuelta.clasificacion,
                "metodo": resuelta.origen,
                "anio": resuelta.anio,
                "fecha_vigencia": (
                    f"{resuelta.fecha_inicial} - {resuelta.fecha_final}"
                    if resuelta.fecha_inicial and resuelta.fecha_final
                    else None
                ),
            })
        except Exception as error:  # pragma: no cover
            return Result.fail(f"Error al consultar el catálogo: {error}")

    @staticmethod
    def _validar_extension(ruta: str, permitidas: set) -> None:
        extension = os.path.splitext(str(ruta))[1].lower()
        if extension not in permitidas:
            raise ArchivoNoSoportadoError(
                f"Extensión no soportada: {extension or '(sin extensión)'}. "
                f"Se esperaba: {', '.join(sorted(permitidas))}"
            )