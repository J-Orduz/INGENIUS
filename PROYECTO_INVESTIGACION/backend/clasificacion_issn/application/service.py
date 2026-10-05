"""Casos de uso. Solo conocen domain."""

from typing import Optional
from backend.clasificacion_issn.domain.ports import RevistaRepository
from backend.shared.domain.errors import ValidationError
from backend.shared.domain.ports import CatalogoRevistas
from backend.shared.domain.result import Result
from backend.shared.domain.value_objects import ISSN

class ClasificacionISSNService:
    def __init__(self, repository: RevistaRepository, catalogo: Optional[CatalogoRevistas] = None):
        self.repository = repository
        self.catalogo = catalogo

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

    def clasificar_articulo(
        self,
        issn: str,
        nombre_revista: Optional[str] = None,
        anio: Optional[int] = None,
    ) -> Result[dict]:
        """Clasifica un articulo:
        Cuando hay año y el puerto `CatalogoRevistas` esta disponible se usa la consulta historica compartida, que es la misma
        que aplica la importacion masiva. Sin año se conserva la consulta simple del repositorio propio del slice."""
        if anio and self.catalogo is not None:
            try:
                normalizado = ISSN(issn).normalizado()
            except ValidationError:
                # Si el ISSN no normaliza, se intentabúsqueda por nombre dentro del adaptador.
                normalizado = str(issn or "").strip()
            resuelta = self.catalogo.resolver(anio, issn=normalizado, nombre_revista=nombre_revista)
            if resuelta and resuelta.encontrado:
                return Result.ok({
                    "encontrado": True,
                    "metodo": resuelta.origen,
                    "nombre": resuelta.nombre or nombre_revista,
                    "tipo": "Nacional" if resuelta.tipo_revista == 1 else "Internacional",
                    "tipo_revista": resuelta.tipo_revista,
                    "clasificacion": resuelta.clasificacion,
                    "anio": anio,
                    "fecha_vigencia": (
                        f"{resuelta.fecha_inicial} - {resuelta.fecha_final}"
                        if resuelta.fecha_inicial and resuelta.fecha_final
                        else None
                    ),
                })
        try:
            normalizado = ISSN(issn).normalizado()
        except ValidationError:
            # Si el ISSN no normaliza, se intenta búsqueda por nombre dentro del adaptador.
            normalizado = str(issn or "").strip()
        return Result.ok(self.repository.clasificar_articulo(normalizado, nombre_revista))