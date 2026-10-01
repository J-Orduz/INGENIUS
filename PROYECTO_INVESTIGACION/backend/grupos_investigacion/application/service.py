"""Casos de uso de grupos."""

from typing import Any, Dict
from backend.grupos_investigacion.domain.ports import GrupoRepository

class GrupoService:
    def __init__(self, repository: GrupoRepository):
        self.repository = repository

    def listar(self):
        return self.repository.listar()

    def obtener(self, id_grupo: int):
        return self.repository.obtener(id_grupo)

    def por_proyecto(self, id_proyecto: int):
        return self.repository.por_proyecto_completo(id_proyecto)

    def productos_por_grupo(self, id_grupo: int):
        return self.repository.productos_por_grupo(id_grupo)

    def actualizar(self, id_grupo: int, datos: Dict[str, Any]) -> Dict[str, Any]:
        return self.repository.actualizar(id_grupo, datos)

    def eliminar(self, id_grupo: int) -> Dict[str, Any]:
        return self.repository.eliminar(id_grupo)
