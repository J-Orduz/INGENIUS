"""Casos de uso de verificaciones. Solo conocen domain."""

from backend.shared.domain.errors import ValidationError
from backend.shared.domain.result import Result
from backend.verificaciones.domain.entities import (
    FUENTE_REVISTAS_HOMOLOGADAS,
    FUENTE_REVISTAS_NACIONALES,
    FUENTES_VERIFICACION,
)
from backend.verificaciones.domain.ports import VerificacionRepository


class VerificacionService:
    def __init__(self, repository: VerificacionRepository):
        self.repository = repository

    def obtener_ultima(self, fuente: str) -> Result[dict]:
        try:
            if fuente not in FUENTES_VERIFICACION:
                raise ValidationError(
                    f"Fuente de verificación inválida: {fuente}. "
                    f"Fuentes válidas: {', '.join(sorted(FUENTES_VERIFICACION))}"
                )
            verificacion = self.repository.obtener_ultima(fuente)
            if verificacion is None:
                return Result.fail(
                    "Aún no se ha cargado ningún archivo para esta fuente"
                )
            return Result.ok(verificacion.to_dict())
        except ValidationError as error:
            return Result.fail(str(error))
        except Exception as error:
            return Result.fail(f"Error al consultar la verificación: {error}")

    def obtener_resumen_revistas(self) -> Result[dict]:
        try:
            resumen = self.repository.obtener_resumen_revistas()
            return Result.ok({
                FUENTE_REVISTAS_NACIONALES: (
                    resumen[FUENTE_REVISTAS_NACIONALES].to_dict()
                    if resumen[FUENTE_REVISTAS_NACIONALES] is not None
                    else None
                ),
                FUENTE_REVISTAS_HOMOLOGADAS: (
                    resumen[FUENTE_REVISTAS_HOMOLOGADAS].to_dict()
                    if resumen[FUENTE_REVISTAS_HOMOLOGADAS] is not None
                    else None
                ),
            })
        except Exception as error:
            return Result.fail(f"Error al consultar las verificaciones: {error}")
