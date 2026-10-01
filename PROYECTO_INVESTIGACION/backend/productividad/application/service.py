"""Casos de uso de productividad."""

from typing import Any, Dict, List, Optional
from backend.productividad.domain.constants import CLASIFICACIONES_ARTICULO
from backend.productividad.domain.ports import ProductividadExporter, ProductividadQuery


class ProductividadService:
    def __init__(self, queries: ProductividadQuery, exporter: ProductividadExporter):
        self.queries, self.exporter = queries, exporter

    def consultar(self, filtros: Dict[str, Any]):
        return self.queries.consultar(filtros)

    def grafico_pastel(self, inicio: Optional[int], fin: Optional[int]):
        return self.queries.grafico_pastel(inicio, fin)

    def grafico_barras(self, inicio: Optional[int], fin: Optional[int]):
        return self.queries.grafico_barras(inicio, fin)

    def listar_grupos(self) -> List[Dict[str, Any]]:
        return self.queries.listar_grupos()

    def tablas_productos(self) -> List[Dict[str, Any]]:
        return self.queries.tablas_productos()

    def clasificaciones(self) -> List[str]:
        return list(CLASIFICACIONES_ARTICULO)

    def exportar(self, resultados: Dict[str, Any], ruta: str):
        return self.exporter.exportar(resultados, ruta)
