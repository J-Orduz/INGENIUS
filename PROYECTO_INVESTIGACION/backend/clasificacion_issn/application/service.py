"""Casos de uso. Solo conocen domain."""

from typing import Optional
from backend.clasificacion_issn.domain.ports import RevistaRepository
from backend.clasificacion_issn.domain.value_objects import ISSN
from backend.shared.domain.errors import ValidationError
from backend.shared.domain.result import Result

class ClasificacionISSNService:
    def __init__(self, repository: RevistaRepository):
        self.repository = repository

    def obtener_info(self, issn: str) -> Result[dict]:
        try:
            normalizado = ISSN(issn).normalizado()
        except ValidationError as error:
            return Result.fail(str(error))
        info = self.repository.obtener_info(normalizado)
        if not info:
            return Result.fail(f"No se encontró información para el ISSN: {issn}")
        return Result.ok(info.to_dict())

    def obtener_clasificacion(self, issn: str) -> Result[str]:
        try:
            normalizado = ISSN(issn).normalizado()
        except ValidationError as error:
            return Result.fail(str(error))
        clasificacion = self.repository.obtener_clasificacion(normalizado)
        if not clasificacion:
            return Result.fail(f"No se encontró clasificación para el ISSN: {issn}")
        return Result.ok(clasificacion)

    def obtener_nombre(self, issn: str) -> Result[str]:
        try:
            normalizado = ISSN(issn).normalizado()
        except ValidationError as error:
            return Result.fail(str(error))
        nombre = self.repository.obtener_nombre(normalizado)
        if not nombre:
            return Result.fail(f"No se encontró nombre para el ISSN: {issn}")
        return Result.ok(nombre)

    def clasificar_articulo(self, issn: str, nombre_revista: Optional[str] = None) -> Result[dict]:
        try:
            normalizado = ISSN(issn).normalizado()
        except ValidationError:
            # Comportamiento histórico: si el ISSN no normaliza, se intenta
            # búsqueda por nombre dentro del adaptador.
            normalizado = str(issn or "").strip()
        return Result.ok(self.repository.clasificar_articulo(normalizado, nombre_revista))
