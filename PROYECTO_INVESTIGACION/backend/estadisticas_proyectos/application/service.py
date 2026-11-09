"""Casos de uso de estadísticas de proyectos de investigación.

El servicio valida los filtros, pide los datos crudos al adaptador de consulta
y arma la respuesta para las gráficas (anillos, resumen, financiadores y lista
de proyectos). La exportación a Excel reutiliza la misma consulta.
"""

from typing import Any, Dict, List, Optional

from backend.estadisticas_proyectos.domain.constants import (
    ESTADOS_PI,
    ORDEN_SUBTIPOS,
    ORDEN_TIPOS,
    SIN_ESTADO,
    SIN_SUBTIPO,
    SIN_TIPO,
)
from backend.estadisticas_proyectos.domain.entities import validar_filtros
from backend.estadisticas_proyectos.domain.ports import (
    EstadisticasProyectoExporter,
    EstadisticasProyectoQuery,
)


def _porcentaje(parte: int, total: int) -> float:
    """Porcentaje redondeado a 2 decimales sobre el total."""
    if not total:
        return 0.0
    return round((parte / total) * 100, 2)


def _entero(valor: Any) -> int:
    """Convierte Decimal/None a entero para los conteos."""
    if valor is None:
        return 0
    return int(valor)


def _moneda(valor: Any) -> float:
    """Convierte Decimal/None a float para los montos."""
    if valor is None:
        return 0.0
    return float(valor)


class EstadisticasProyectosService:
    def __init__(self, queries: EstadisticasProyectoQuery, exporter: EstadisticasProyectoExporter):
        self.queries, self.exporter = queries, exporter

    # Consulta
    def consultar(self, filtros: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        limpios = validar_filtros(filtros)
        crudo = self.queries.consultar(limpios)
        return self._construir_respuesta(limpios, crudo)

    def _construir_respuesta(
        self, filtros: Dict[str, Any], crudo: Dict[str, Any]
    ) -> Dict[str, Any]:
        proyectos: List[Dict[str, Any]] = crudo.get("proyectos", [])
        total = len(proyectos)

        subtipos = self._agrupar(proyectos, total, "nombre_subtipo", ORDEN_SUBTIPOS, SIN_SUBTIPO)
        # El desglose de tipos no incluye "(Sin tipo)": todos los proyectos deben
        # tener tipo (los datos incompletos se corrigen en la BD).
        tipos = [
            fila
            for fila in self._agrupar(proyectos, total, "nombre_tipo", ORDEN_TIPOS, SIN_TIPO)
            if fila["nombre"] != SIN_TIPO
        ]
        estados = self._agrupar_estados(proyectos, total)

        # Desglose: por cada tipo (Internos/Externos), total y sus subtipos.
        desglose = []
        for nombre_tipo in ORDEN_TIPOS:
            datos_tipo = next((t for t in tipos if t["nombre"] == nombre_tipo), None)
            if datos_tipo is None:
                datos_tipo = {"nombre": nombre_tipo, "cantidad": 0, "porcentaje": 0.0}
            por_subtipo: Dict[str, int] = {}
            for p in proyectos:
                if p.get("nombre_tipo") == nombre_tipo:
                    clave = p.get("nombre_subtipo") or SIN_SUBTIPO
                    por_subtipo[clave] = por_subtipo.get(clave, 0) + 1
            desglose.append(
                {
                    "nombre": nombre_tipo,
                    "cantidad": datos_tipo["cantidad"],
                    "porcentaje": datos_tipo["porcentaje"],
                    "especie": _entero(por_subtipo.get("Recursos en Especie", 0)),
                    "dinero": _entero(por_subtipo.get("Recursos en Dinero", 0)),
                }
            )

        resumen = {
            "total_pi": total,
            "interno_especie": desglose[0]["especie"],
            "interno_dinero": desglose[0]["dinero"],
            "externo_especie": desglose[1]["especie"],
            "externo_dinero": desglose[1]["dinero"],
            "proyectos_internos": desglose[0]["cantidad"],
            "proyectos_externos": desglose[1]["cantidad"],
        }

        financiadores = [
            {
                "nombre_financiador": f.get("nombre_financiador"),
                "cantidad_proyectos": _entero(f.get("cantidad_proyectos")),
                "monto_especie": _moneda(f.get("monto_especie")),
                "monto_dinero": _moneda(f.get("monto_dinero")),
            }
            for f in crudo.get("financiadores", [])
        ]

        lista_proyectos = [
            {
                "id_proyecto_investigacion": p.get("id_proyecto_investigacion"),
                "nombre_proyecto": p.get("nombre_proyecto"),
                "estado": p.get("estado"),
                "nombre_tipo": p.get("nombre_tipo") or SIN_TIPO,
                "nombre_subtipo": p.get("nombre_subtipo") or SIN_SUBTIPO,
                "fecha_inicio": str(p.get("fecha_inicio") or ""),
                "fecha_finalizacion": str(p.get("fecha_finalizacion") or ""),
            }
            for p in proyectos
        ]
        lista_proyectos.sort(key=lambda p: (p["nombre_proyecto"] or "").lower())

        return {
            "filtros": filtros,
            "total_proyectos": total,
            "subtipos": {"donut": subtipos, "resumen": resumen, "desglose": desglose},
            "tipos": tipos,
            "estados": estados,
            "financiadores": financiadores,
            "proyectos": lista_proyectos,
        }

    # Agregación
    def _agrupar(
        self,
        proyectos: List[Dict[str, Any]],
        total: int,
        campo: str,
        orden: List[str],
        etiqueta_vacio: str,
    ) -> List[Dict[str, Any]]:
        """Cuenta proyectos por un campo y los ordena según el catálogo."""
        conteos: Dict[str, int] = {}
        for p in proyectos:
            clave = p.get(campo) or etiqueta_vacio
            conteos[clave] = conteos.get(clave, 0) + 1

        def fila(nombre: str, cantidad: int) -> Dict[str, Any]:
            return {
                "nombre": nombre,
                "cantidad": cantidad,
                "porcentaje": _porcentaje(cantidad, total),
            }

        filas = [fila(nombre, conteos.get(nombre, 0)) for nombre in orden]
        # Cualquier valor fuera del catálogo se agrega al final.
        for nombre in sorted(conteos):
            if nombre not in orden:
                filas.append(fila(nombre, conteos[nombre]))
        return filas

    def _agrupar_estados(self, proyectos: List[Dict[str, Any]], total: int) -> List[Dict[str, Any]]:
        """Todos los estados del catálogo (aunque tengan 0) más los desconocidos."""
        conteos: Dict[str, int] = {}
        for p in proyectos:
            clave = p.get("estado") or SIN_ESTADO
            conteos[clave] = conteos.get(clave, 0) + 1

        filas = []
        vistos = set()
        for codigo, nombre in ESTADOS_PI:
            cantidad = conteos.get(codigo, 0)
            vistos.add(codigo)
            filas.append(
                {
                    "estado": codigo,
                    "nombre": nombre,
                    "cantidad": cantidad,
                    "porcentaje": _porcentaje(cantidad, total),
                }
            )
        for codigo in sorted(conteos):
            if codigo not in vistos:
                filas.append(
                    {
                        "estado": codigo,
                        "nombre": codigo.title(),
                        "cantidad": conteos[codigo],
                        "porcentaje": _porcentaje(conteos[codigo], total),
                    }
                )
        return filas

    # Exportación
    def exportar_excel(self, filtros: Optional[Dict[str, Any]], ruta: str, nombre_excel: str) -> str:
        """Genera el Excel con las 4 hojas y devuelve la ruta completa."""
        if not ruta or not str(ruta).strip():
            raise ValidationErrorRuta("Debe seleccionar la carpeta de destino")
        if not nombre_excel or not str(nombre_excel).strip():
            raise ValidationErrorRuta("Debe indicar el nombre del archivo")

        datos = self.consultar(filtros)
        destino = self._unir_ruta(str(ruta).strip(), str(nombre_excel).strip())
        if not self.exporter.exportar(datos, destino):
            raise ValidationErrorRuta("No se pudo generar el archivo Excel")
        return destino

    @staticmethod
    def _unir_ruta(carpeta: str, nombre: str) -> str:
        import os

        if not nombre.lower().endswith((".xlsx", ".xls")):
            nombre += ".xlsx"
        return os.path.join(carpeta, nombre)


class ValidationErrorRuta(Exception):
    """Error de entrada para la exportación (se mapea a HTTP 400)."""
