"""Implementa el puerto de consulta con el módulo trasladado a este slice."""

from typing import Any, Dict
from backend.productividad.infrastructure.adapters import productividad_mysql

class MySQLProductividadQuery:
    def consultar(self, filtros: Dict[str, Any]):
        return productividad_mysql.consultar_productividad(filtros)

    def grafico_pastel(self, anio_inicio, anio_fin):
        return productividad_mysql.obtener_datos_grafico_pastel_por_tipo_producto(anio_inicio, anio_fin)

    def grafico_barras(self, anio_inicio, anio_fin):
        return productividad_mysql.obtener_datos_grafico_barras_por_proyectos_y_tipo(anio_inicio, anio_fin)

    def listar_grupos(self):
        return productividad_mysql.Productividad().consultar_grupos()

    def listar_revistas(self, tipo=None, texto=None, limite=50):
        return productividad_mysql.Productividad().listar_revistas(tipo, texto, limite)

    def tablas_productos(self):
        return productividad_mysql.Productividad().obtener_tablas_productos()
