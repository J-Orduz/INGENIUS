"""Implementa el puerto de consulta con el módulo trasladado a este slice."""

from typing import Any, Dict, List, Optional
from backend.cuadro_maestro.infrastructure.adapters import cuadro_maestro_mysql

class MySQLCuadroMaestroQuery:
    def completo(self) -> List[Dict[str, Any]]:
        return cuadro_maestro_mysql.CuadroMaestro().obtener_cuadro_maestro()

    def por_grupo(self, id_grupo: int) -> Optional[Dict[str, Any]]:
        return cuadro_maestro_mysql.CuadroMaestro().obtener_cuadro_maestro_grupo(id_grupo)

    def por_proyecto(self, id_proyecto: int) -> Optional[Dict[str, Any]]:
        return cuadro_maestro_mysql.obtener_cuadro_maestro_por_proyecto(id_proyecto)

    def por_fechas(self, id_proyecto: int, inicio: Optional[int], fin: Optional[int]):
        return cuadro_maestro_mysql.obtener_cuadro_maestro_por_proyecto_con_fechas(
            id_proyecto, inicio, fin
        )

    def proyectos_con_grupos(self) -> List[Dict[str, Any]]:
        return cuadro_maestro_mysql.obtener_proyectos_con_total_grupos()
