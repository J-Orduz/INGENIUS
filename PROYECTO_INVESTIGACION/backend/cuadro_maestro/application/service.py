"""Casos de uso del cuadro maestro. Solo conocen domain."""

from typing import Optional
from backend.cuadro_maestro.domain.ports import CuadroMaestroExporter, CuadroMaestroQuery

class CuadroMaestroService:
    def __init__(self, queries: CuadroMaestroQuery, exporter: CuadroMaestroExporter):
        self.queries = queries
        self.exporter = exporter

    def completo(self):
        return self.queries.completo()

    def por_grupo(self, id_grupo: int):
        return self.queries.por_grupo(id_grupo)

    def por_proyecto(self, id_proyecto: int):
        return self.queries.por_proyecto(id_proyecto)

    def por_fechas(self, id_proyecto: int, inicio: Optional[int] = None, fin: Optional[int] = None):
        return self.queries.por_fechas(id_proyecto, inicio, fin)

    def proyectos_con_grupos(self):
        return self.queries.proyectos_con_grupos()

    def exportar_completo(self, ruta_destino: str) -> bool:
        return self.exporter.exportar_completo(ruta_destino)

    def exportar_proyecto(self, id_proyecto: int, ruta_destino: str) -> bool:
        return self.exporter.exportar_proyecto(id_proyecto, ruta_destino)

    def exportar_proyecto_fechas(
        self, id_proyecto: int, ruta_destino: str, inicio: Optional[int], fin: Optional[int]
    ) -> bool:
        return self.exporter.exportar_proyecto_fechas(id_proyecto, ruta_destino, inicio, fin)
