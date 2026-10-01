"""Exporta el cuadro maestro a Excel con el módulo trasladado a este slice."""

from typing import Optional
from backend.cuadro_maestro.infrastructure.adapters import cuadro_maestro_mysql

class ExcelCuadroMaestroExporter:
    def exportar_completo(self, ruta_destino: str) -> bool:
        return cuadro_maestro_mysql.CuadroMaestro().exportar_a_excel(ruta_destino)

    def exportar_proyecto(self, id_proyecto: int, ruta_destino: str) -> bool:
        return cuadro_maestro_mysql.exportar_cuadro_maestro_proyecto_a_excel(id_proyecto, ruta_destino)

    def exportar_proyecto_fechas(
        self, id_proyecto: int, ruta_destino: str, inicio: Optional[int], fin: Optional[int]
    ) -> bool:
        return cuadro_maestro_mysql.exportar_cuadro_maestro_proyecto_con_fechas_a_excel(
            id_proyecto, ruta_destino, inicio, fin
        )
