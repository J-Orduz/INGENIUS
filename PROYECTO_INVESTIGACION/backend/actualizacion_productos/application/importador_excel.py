"""Orquestación de importación Excel. Solo conoce domain. Recibe persistidores por DI."""
from typing import Dict, List, Protocol
from backend.actualizacion_productos.domain.ports import ImportadorExcelGrupo

class ImportadorExcelService:
    """Caso de uso: importa un grupo y sus productos desde un Excel ya descargado."""

    def __init__(self, importador: ImportadorExcelGrupo):
        self.importador = importador

    def procesar_completo(self, ruta_excel: str, url_index: int, info_grupo: dict | None = None) -> None:
        self.importador.procesar_completo(ruta_excel, url_index, info_grupo or {})

    def procesar_con_estadisticas(
        self, ruta_excel: str, url_index: int, info_grupo: dict | None = None, grupo_existia: bool = False
    ) -> dict:
        return self.importador.procesar_con_estadisticas(ruta_excel, url_index, info_grupo or {}, grupo_existia)
