"""Casos de uso de productividad."""

from typing import Any, Dict, List, Optional
from backend.productividad.domain.constants import (
    CLASIFICACIONES_ARTICULO,
    LIMITE_REVISTAS_MAXIMO,
    LIMITE_REVISTAS_PREDETERMINADO,
    TIPOS_REVISTA_VALIDOS,
)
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

    def tipos_revista(self) -> List[str]:
        return list(TIPOS_REVISTA_VALIDOS)

    def listar_revistas(
        self,
        tipo: Optional[str] = None,
        texto: Optional[str] = None,
        limite: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        tipo_normalizado = (tipo or "").strip().upper() or None
        if tipo_normalizado is not None and tipo_normalizado not in TIPOS_REVISTA_VALIDOS:
            raise ValueError(
                f"Tipo de revista inválido: {tipo}. Valores válidos: {', '.join(TIPOS_REVISTA_VALIDOS)}"
            )
        texto_normalizado = (texto or "").strip() or None
        try:
            limite_normalizado = int(limite) if limite is not None else LIMITE_REVISTAS_PREDETERMINADO
        except (TypeError, ValueError):
            limite_normalizado = LIMITE_REVISTAS_PREDETERMINADO
        limite_normalizado = max(1, min(limite_normalizado, LIMITE_REVISTAS_MAXIMO))
        return self.queries.listar_revistas(tipo_normalizado, texto_normalizado, limite_normalizado)

    def exportar(self, resultados: Dict[str, Any], ruta: str):
        return self.exporter.exportar(resultados, ruta)
