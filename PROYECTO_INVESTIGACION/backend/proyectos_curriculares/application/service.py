"""Casos de uso del slice; no conocen HTTP ni SQL."""

from typing import Any, Dict, Optional
from backend.proyectos_curriculares.domain.entities import NombreProyecto
from backend.proyectos_curriculares.domain.ports import ProyectoCurricularRepository
from backend.shared.domain.errors import ValidationError
from backend.shared.domain.result import Result


class ProyectoCurricularService:
    def __init__(self, repository: ProyectoCurricularRepository):
        self.repository = repository

    def listar(self):
        return self.repository.listar()

    def obtener(self, id_proyecto: int):
        return self.repository.obtener(id_proyecto)

    def crear(self, nombre_proyecto: str) -> Dict[str, Any]:
        try:
            limpio = NombreProyecto.validar(nombre_proyecto)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.crear(limpio)

    def actualizar(self, id_proyecto: int, datos: Dict[str, Any]) -> Dict[str, Any]:
        if not datos or "nombre_proyecto" not in datos:
            return {"success": False, "error": "No se proporcionaron campos validos para actualizar"}
        try:
            limpio = NombreProyecto.validar(datos.get("nombre_proyecto"))
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.actualizar(id_proyecto, limpio)

    def eliminar(self, id_proyecto: int) -> Dict[str, Any]:
        return self.repository.eliminar(id_proyecto)

    def guardar_imagen(self, id_proyecto: int, nombre_archivo: str) -> Dict[str, Any]:
        existente = self.repository.obtener(id_proyecto)
        if not existente:
            return {"success": False, "error": f"No existe un proyecto curricular con ID: {id_proyecto}"}
        return self.repository.guardar_imagen(id_proyecto, nombre_archivo)

    def eliminar_imagen(self, id_proyecto: int) -> Dict[str, Any]:
        return self.repository.eliminar_imagen(id_proyecto)
