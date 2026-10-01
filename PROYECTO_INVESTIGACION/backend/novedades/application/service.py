"""Casos de uso de novedades."""

from typing import Any, Dict
from backend.novedades.domain.entities import Novedad, filtrar_campos
from backend.novedades.domain.ports import NovedadRepository
from backend.shared.domain.errors import ValidationError

class NovedadService:
    def __init__(self, repository: NovedadRepository):
        self.repository = repository

    def listar_por_proyecto(self, id_proyecto: str):
        return self.repository.listar_por_proyecto(id_proyecto)

    def obtener(self, id_novedad: str):
        return self.repository.obtener(id_novedad)

    def crear(self, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            Novedad(
                proyecto_investigacion_id=datos.get("proyecto_investigacion_id"),
                tipo_novedad_id=datos.get("tipo_novedad_id"),
                motivo=datos.get("motivo"),
                descripcion=datos.get("descripcion"),
            )
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.crear(datos)

    def actualizar(self, id_novedad: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        if not datos:
            return {"success": False, "error": "No se proporcionaron campos para actualizar"}
        filtrados = filtrar_campos(datos)
        if not filtrados:
            return {"success": False, "error": "No se proporcionaron campos validos para actualizar"}
        return self.repository.actualizar(id_novedad, filtrados)

    def eliminar(self, id_novedad: str) -> Dict[str, Any]:
        return self.repository.eliminar(id_novedad)
