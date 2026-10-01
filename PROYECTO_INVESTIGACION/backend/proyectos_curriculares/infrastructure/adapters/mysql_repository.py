"""Implementa el puerto con la persistencia propia del slice."""

from typing import Any, Dict, List, Optional
from backend.proyectos_curriculares.infrastructure.adapters.guardar_proyecto import (
    GuardarProyecto,
)

class MySQLProyectoCurricularRepository:
    def listar(self) -> List[Dict[str, Any]]:
        return GuardarProyecto().obtener_todos()

    def obtener(self, id_proyecto: int) -> Optional[Dict[str, Any]]:
        return GuardarProyecto().obtener_por_id(id_proyecto)

    def crear(self, nombre_proyecto: str) -> Dict[str, Any]:
        return GuardarProyecto().crear(nombre_proyecto)

    def actualizar(self, id_proyecto: int, nombre_proyecto: str) -> Dict[str, Any]:
        return GuardarProyecto().actualizar(id_proyecto, nombre_proyecto)

    def eliminar(self, id_proyecto: int) -> Dict[str, Any]:
        return GuardarProyecto().eliminar(id_proyecto)

    def guardar_imagen(self, id_proyecto: int, nombre_archivo: str) -> Dict[str, Any]:
        return GuardarProyecto().guardar_imagen(id_proyecto, nombre_archivo)

    def eliminar_imagen(self, id_proyecto: int) -> Dict[str, Any]:
        return GuardarProyecto().eliminar_imagen(id_proyecto)
