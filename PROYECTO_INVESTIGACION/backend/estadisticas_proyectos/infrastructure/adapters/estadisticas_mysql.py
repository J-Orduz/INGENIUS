"""Adaptador de salida: consultas de estadísticas sobre MySQL."""

from typing import Any, Dict, List, Optional, Tuple
from backend.shared.infrastructure.database.mysql_connection import get_connection


def _construir_where(filtros: Dict[str, Any]) -> Tuple[str, List[Any]]:
    """Arma el WHERE a partir de los filtros ya validados (pueden venir vacíos).

    - anio_especifico: el proyecto debe estar activo en algún momento de ese año.
    - anio_inicio (solo): el proyecto debe terminar en o después de ese año.
    - anio_fin (solo): el proyecto debe empezar en o antes de ese año.
    - proyecto_curricular_id: asociación directa o vía grupos del proyecto curricular.
    - grupo_id: asociación en PROYECTOSINVESTIGACIONGRUPO.
    """
    condiciones: List[str] = []
    params: List[Any] = []

    anio_especifico = filtros.get("anio_especifico")
    anio_inicio = filtros.get("anio_inicio")
    anio_fin = filtros.get("anio_fin")

    if anio_especifico is not None:
        condiciones.append("p.fecha_inicio <= %s AND p.fecha_finalizacion >= %s")
        params.extend([f"{int(anio_especifico)}-12-31", f"{int(anio_especifico)}-01-01"])
    else:
        if anio_inicio is not None:
            condiciones.append("p.fecha_finalizacion >= %s")
            params.append(f"{int(anio_inicio)}-01-01")
        if anio_fin is not None:
            condiciones.append("p.fecha_inicio <= %s")
            params.append(f"{int(anio_fin)}-12-31")

    proyecto_curricular_id = filtros.get("proyecto_curricular_id")
    if proyecto_curricular_id is not None:
        condiciones.append(
            "(EXISTS (SELECT 1 FROM PRO_CURRICULARES_PRO_INVESTIGACION pcpi"
            " WHERE pcpi.proyecto_investigacion_id = p.id_proyecto_investigacion"
            " AND pcpi.proyecto_curricular_id = %s)"
            " OR EXISTS (SELECT 1 FROM PROYECTOSINVESTIGACIONGRUPO pig"
            " INNER JOIN GRUPOINVESTIGACION g ON g.id_grupo = pig.grupo_id"
            " WHERE pig.proyecto_investigacion_id = p.id_proyecto_investigacion"
            " AND g.id_proyecto = %s))"
        )
        params.extend([int(proyecto_curricular_id), int(proyecto_curricular_id)])

    grupo_id = filtros.get("grupo_id")
    if grupo_id is not None:
        condiciones.append(
            "EXISTS (SELECT 1 FROM PROYECTOSINVESTIGACIONGRUPO pig2"
            " WHERE pig2.proyecto_investigacion_id = p.id_proyecto_investigacion"
            " AND pig2.grupo_id = %s)"
        )
        params.append(int(grupo_id))

    if not condiciones:
        return "", []
    return " WHERE " + " AND ".join(condiciones), params


def _ejecutar(sql: str, params: List[Any]) -> List[Dict[str, Any]]:
    """Ejecuta una consulta y devuelve filas como diccionarios."""
    connection = get_connection()
    if not connection:
        raise RuntimeError("No hay conexión con la base de datos")
    cursor = connection.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return list(cursor.fetchall() or [])
    finally:
        cursor.close()
        connection.close()


class EstadisticasProyectoMySQLQuery:
    """Puerto de consulta del slice: datos crudos para el servicio."""

    def consultar(self, filtros: Dict[str, Any]) -> Dict[str, Any]:
        where, params = _construir_where(filtros or {})
        proyectos = self._proyectos(where, params)
        financiadores = self._financiadores(where, params)
        return {"proyectos": proyectos, "financiadores": financiadores}

    # Privadas
    def _proyectos(self, where: str, params: List[Any]) -> List[Dict[str, Any]]:
        sql = (
            "SELECT p.id_proyecto_investigacion, p.nombre_proyecto, p.estado,"
            " p.fecha_inicio, p.fecha_finalizacion,"
            " tp.nombre_tipo AS nombre_tipo,"
            " st.nombre_subtipo AS nombre_subtipo"
            " FROM PROYECTOS_INVESTIGACION p"
            " LEFT JOIN TIPOS_PROYECTOS_INVESTIGACION tp ON p.tipo_proyecto_id = tp.id_tipo_proyecto"
            " LEFT JOIN SUBTIPOS_PROYECTOS_INVESTIGACION st ON p.subtipo_proyecto_id = st.id_subtipo_proyecto"
            f"{where}"
            " ORDER BY p.nombre_proyecto"
        )
        return _ejecutar(sql, params)

    def _financiadores(self, where: str, params: List[Any]) -> List[Dict[str, Any]]:
        # El WHERE filtra PROYECTOS_INVESTIGACION vía alias p; se repite el FROM
        # con el mismo alias dentro de un JOIN correlacionado.
        sql = (
            "SELECT f.nombre_financiador,"
            " COUNT(DISTINCT fp.proyecto_investigacion_id) AS cantidad_proyectos,"
            " COALESCE(SUM(fp.especie), 0) AS monto_especie,"
            " COALESCE(SUM(fp.dinero), 0) AS monto_dinero"
            " FROM FINANCIADORES_PROYECTO_INVESTIGACION fp"
            " INNER JOIN FINANCIADORES f ON f.id_financiador = fp.financiador_id"
            " INNER JOIN PROYECTOS_INVESTIGACION p ON p.id_proyecto_investigacion = fp.proyecto_investigacion_id"
            f"{where}"
            " GROUP BY f.id_financiador, f.nombre_financiador"
            " ORDER BY f.nombre_financiador"
        )
        return _ejecutar(sql, params)


def consultar_estadisticas(filtros: Dict[str, Any]) -> Dict[str, Any]:
    """Función global (estilo del resto del backend)."""
    return EstadisticasProyectoMySQLQuery().consultar(filtros)
