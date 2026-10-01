"""Implementa el puerto con el módulo trasladado a este slice."""

from typing import Any, Dict
from backend.grupos_investigacion.infrastructure.adapters import grupos_mysql


class MySQLGrupoRepository:
    def listar(self):
        return grupos_mysql.obtener_todos_los_grupos()

    def obtener(self, id_grupo: int):
        return grupos_mysql.obtener_grupo_por_id(id_grupo)

    def por_proyecto_completo(self, id_proyecto: int):
        return grupos_mysql.obtener_grupos_por_proyecto_completo(id_proyecto)

    def productos_por_grupo(self, id_grupo: int):
        return grupos_mysql.obtener_productos_por_grupo(id_grupo)

    def actualizar(self, id_grupo: int, datos: Dict[str, Any]):
        return grupos_mysql.actualizar_grupo(id_grupo, datos)

    def eliminar(self, id_grupo: int):
        return grupos_mysql.eliminar_grupo(id_grupo)
