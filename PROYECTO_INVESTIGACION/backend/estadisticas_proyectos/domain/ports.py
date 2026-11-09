from typing import Any, Dict, Protocol


class EstadisticasProyectoQuery(Protocol):
    """Puerto de consulta: recibe filtros ya validados y devuelve los datos
    crudos (proyectos, financiadores y catálogos de tipo/subtipo)."""

    def consultar(self, filtros: Dict[str, Any]) -> Dict[str, Any]: ...


class EstadisticasProyectoExporter(Protocol):
    """Puerto de exportación: escribe las estadísticas en un archivo Excel."""

    def exportar(self, datos: Dict[str, Any], ruta: str) -> bool: ...
