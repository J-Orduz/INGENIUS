"""Casos de uso de semilleros."""

from typing import Any, Dict, Optional
from backend.semilleros.domain.entities import NombreSemillero
from backend.semilleros.domain.ports import SemilleroRepository
from backend.shared.domain.errors import ValidationError

class SemilleroService:
    def __init__(self, repository: SemilleroRepository):
        self.repository = repository

    def listar(self):
        return self.repository.listar()

    def obtener(self, id_semillero: str):
        return self.repository.obtener(id_semillero)

    def crear(self, nombre_semillero: str, grupo_id: Optional[int] = None) -> Dict[str, Any]:
        try:
            limpio = NombreSemillero.validar(nombre_semillero)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.crear(limpio, grupo_id)

    def actualizar(self, id_semillero: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        if not datos:
            return {"success": False, "error": "No se proporcionaron campos para actualizar"}
        actualizados: Dict[str, Any] = {}
        if "nombre_semillero" in datos:
            try:
                actualizados["nombre_semillero"] = NombreSemillero.validar(datos.get("nombre_semillero"))
            except ValidationError as error:
                return {"success": False, "error": str(error)}
        if "grupo_id" in datos:
            actualizados["grupo_id"] = datos["grupo_id"]
        if not actualizados:
            return {"success": False, "error": "No se proporcionaron campos validos para actualizar"}
        return self.repository.actualizar(id_semillero, actualizados)

    def eliminar(self, id_semillero: str) -> Dict[str, Any]:
        return self.repository.eliminar(id_semillero)
