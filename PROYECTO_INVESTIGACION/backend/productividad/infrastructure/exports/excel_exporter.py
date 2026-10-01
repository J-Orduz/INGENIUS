"""Exporta resultados a Excel con el módulo trasladado a este slice."""

from typing import Any, Dict
from backend.productividad.infrastructure.adapters import productividad_mysql

class ExcelProductividadExporter:
    def exportar(self, resultados: Dict[str, Any], ruta: str) -> bool:
        return productividad_mysql.exportar_resultados(resultados, ruta)
