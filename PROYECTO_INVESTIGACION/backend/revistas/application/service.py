"""Casos de uso del catálogo de revistas. Solo conocen domain."""

import os
from typing import Optional
from backend.revistas.domain.entities import ResumenSincronizacion
from backend.revistas.domain.errors import (
    ArchivoNoSoportadoError,
    RegistroInvalidoError,
)
from backend.revistas.domain.ports import RegistradorVersionesRevistas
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
        registrador_versiones: RegistradorVersionesRevistas | None = None,
    ):
        self.catalogo = catalogo
        self.parser_nacional = parser_nacional
        self.parser_homologadas = parser_homologadas
        self.registrador_versiones = registrador_versiones

    # Sincronización
    def sincronizar_nacionales(
        self,
        ruta: str,
        reemplazar: bool = True,
        nombre_archivo: str | None = None,
    ) -> Result[dict]:
        try:
            self._validar_extension(ruta, EXTENSIONES_NACIONALES)
            self._validar_nombre_archivo(nombre_archivo)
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
            resumen["verificacion"] = self._registrar_version_nacional(nombre_archivo)
            return Result.ok(resumen)
        except (ArchivoNoSoportadoError, RegistroInvalidoError, ValidationError) as error:
            return Result.fail(str(error))
        except Exception as error:  # pragma: no cover - fallo de infraestructura
            return Result.fail(f"Error al sincronizar el Índice Nacional: {error}")

    def sincronizar_homologadas(
        self,
        ruta: str,
        tipo_layout: Optional[str] = None,
        reemplazar: bool = True,
        nombre_archivo: str | None = None,
    ) -> Result[dict]:
        try:
            self._validar_extension(ruta, EXTENSIONES_HOMOLOGADAS)
            self._validar_nombre_archivo(nombre_archivo)
            if self.parser_homologadas is None:
                raise RegistroInvalidoError("El slice no tiene parser de homologadas configurado")
            parseo = self.parser_homologadas.parse(
                ruta,
                tipo=tipo_layout,
                nombre_original=(
                    os.path.basename(nombre_archivo).strip()
                    if nombre_archivo is not None
                    else None
                ),
            )
            if not parseo.registros:
                raise RegistroInvalidoError(
                    f"El PDF no produjo ninguna revista válida: {parseo.filas_invalidas} "
                    f"filas descartadas ({parseo.motivo_invalidas})"
                )
            resumen = self.catalogo.sincronizar_homologadas(parseo.registros, reemplazar)
            resumen["parseo"] = parseo.reporte()
            resumen["verificacion"] = self._registrar_version_homologada(nombre_archivo)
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

    @staticmethod
    def _validar_nombre_archivo(nombre_archivo: str | None) -> None:
        if nombre_archivo is None:
            return
        nombre = os.path.basename(str(nombre_archivo)).strip()
        if not nombre:
            raise ValidationError("El nombre del archivo es obligatorio")
        if len(nombre) > 200:
            raise ValidationError(
                "El nombre del archivo supera los 200 caracteres "
                "permitidos por la tabla VERIFICACIONES"
            )

    def _registrar_version_nacional(self, nombre_archivo: str | None) -> dict | None:
        if self.registrador_versiones is None or nombre_archivo is None:
            return None
        try:
            return self.registrador_versiones.registrar_version_nacional(
                os.path.basename(str(nombre_archivo)).strip()
            )
        except Exception as error:
            print(f"La sincronización terminó, pero no se registró la verificación: {error}")
            return {"registrada": False, "error": str(error)}

    def _registrar_version_homologada(self, nombre_archivo: str | None) -> dict | None:
        if self.registrador_versiones is None or nombre_archivo is None:
            return None
        try:
            return self.registrador_versiones.registrar_version_homologada(
                os.path.basename(str(nombre_archivo)).strip()
            )
        except Exception as error:
            print(f"La sincronización terminó, pero no se registró la verificación: {error}")
            return {"registrada": False, "error": str(error)}
