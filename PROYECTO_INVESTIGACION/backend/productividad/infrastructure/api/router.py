"""Driving adapter HTTP del slice productividad. Delgado: HTTP <-> servicio."""

import os
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException, Query
from backend.bootstrap.controlador import get_productividad_service
from backend.productividad.application.service import ProductividadService
from backend.productividad.domain.constants import (
    LIMITE_REVISTAS_MAXIMO,
    LIMITE_REVISTAS_PREDETERMINADO,
    TIPOS_REVISTA_VALIDOS,
)

router = APIRouter(tags=["Productividad"])
Dep = Depends(get_productividad_service)

@router.post("/api/productividad/consultar")
async def consultar_productividad(
    nombre_grupo: Optional[str] = Body(None, description="Nombre del grupo de investigación"),
    proyecto: Optional[str] = Body(None, description="Nombre del proyecto curricular"),
    tipo_producto: Optional[str] = Body(
        None,
        description="Tipo de producto (ARTICULOS, LIBROS, CAPITULOS_LIBROS, SOFTWARE, PROTOTIPOS, TRABAJOS_DIRIGIDOS, EVENTOS_CIENTIFICOS)",
    ),
    nombre_producto: Optional[str] = Body(None, description="Palabra clave en el nombre/título del producto"),
    anio: Optional[int] = Body(None, description="Año específico"),
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango"),
    clasificacion: Optional[str] = Body(None, description="Clasificación de la revista (A1, A2, B, C, RINI, RNNI)"),
    issn: Optional[str] = Body(None, description="ISSN de la revista (para artículos)"),
    tipo_revista: Optional[str] = Body(None, description="Tipo de revista del artículo (NACIONAL, HOMOLOGADA)"),
    nombre_revista: Optional[str] = Body(None, description="Nombre exacto de la revista (para artículos)"),
    service: ProductividadService = Dep,
):
    """
    Consulta productos de investigación con múltiples filtros
    """
    try:
        filtros = {}
        if proyecto:
            filtros["proyecto"] = proyecto
        if nombre_grupo:
            filtros["nombre_grupo"] = nombre_grupo
        if tipo_producto:
            filtros["tipo_producto"] = tipo_producto
        if nombre_producto:
            filtros["nombre_producto"] = nombre_producto
        if anio:
            filtros["anio"] = anio
        if anio_inicio:
            filtros["anio_inicio"] = anio_inicio
        if anio_fin:
            filtros["anio_fin"] = anio_fin
        if clasificacion:
            filtros["clasificacion"] = clasificacion
        if issn:
            filtros["issn"] = issn
        if tipo_revista:
            tipo_normalizado = tipo_revista.strip().upper()
            if tipo_normalizado not in TIPOS_REVISTA_VALIDOS:
                raise HTTPException(
                    status_code=400,
                    detail=f"Tipo de revista inválido: {tipo_revista}. Valores válidos: {', '.join(TIPOS_REVISTA_VALIDOS)}",
                )
            filtros["tipo_revista"] = tipo_normalizado
        if nombre_revista and nombre_revista.strip():
            filtros["nombre_revista"] = nombre_revista.strip()
        resultados = service.consultar(filtros)
        if not resultados:
            return {
                "status": "success",
                "data": None,
                "message": "No se encontraron resultados con los filtros aplicados",
            }
        return {"status": "success", "data": resultados}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al consultar productividad: {str(e)}")


@router.post("/api/productividad/exportar")
async def exportar_productividad_excel(
    filtros: Dict[str, Any],
    ruta: str = Body(..., description="Ruta de la carpeta destino"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión"),
    service: ProductividadService = Dep,
):
    """
    Exporta los resultados de productividad a un archivo Excel.
    En el body, los mismos filtros de /api/productividad/consultar más ruta y nombre.
    """
    try:
        resultados = service.consultar(filtros)
        if not resultados or not resultados.get("datos"):
            raise HTTPException(
                status_code=404,
                detail="No hay datos para exportar con los filtros proporcionados",
            )
        if not nombre_excel.endswith(".xlsx"):
            nombre_excel += ".xlsx"
        ruta_destino = os.path.join(ruta, nombre_excel)
        os.makedirs(ruta, exist_ok=True)
        exito = service.exportar(resultados, ruta_destino)
        if exito:
            return {
                "status": "success",
                "message": "Productividad exportada exitosamente",
                "ruta_archivo": ruta_destino,
                "nombre_archivo": nombre_excel,
            }
        raise HTTPException(status_code=500, detail="Error al exportar los resultados a Excel")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al exportar: {str(e)}")


@router.post("/api/productividad/grafico-pastel")
async def obtener_grafico_pastel_por_tipo(
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango"),
    service: ProductividadService = Dep,
):
    """
    Datos para el gráfico de pastel: total de productos por tipo de producto
    """
    try:
        datos = service.grafico_pastel(anio_inicio, anio_fin)
        if not datos:
            return {
                "status": "success",
                "data": {"tipos_producto": [], "total_general": 0},
                "message": "No se encontraron datos",
            }
        return {"status": "success", "data": datos}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error al obtener datos del gráfico de pastel: {str(e)}"
        )


@router.post("/api/productividad/grafico-barras")
async def obtener_grafico_barras_por_proyectos(
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango"),
    service: ProductividadService = Dep,
):
    """
    Datos para el gráfico de barras: por proyecto curricular, barras por tipo de producto
    """
    try:
        datos = service.grafico_barras(anio_inicio, anio_fin)
        if not datos:
            return {
                "status": "success",
                "data": {"proyectos": [], "tipos_producto": [], "datos": []},
                "message": "No se encontraron datos",
            }
        return {"status": "success", "data": datos}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error al obtener datos del gráfico de barras: {str(e)}"
        )


@router.get("/api/grupos")
async def obtener_lista_grupos(service: ProductividadService = Dep):
    """
    Obtiene la lista completa de grupos de investigación
    Útil para poblar dropdowns en el frontend
    """
    try:
        grupos = service.listar_grupos()
        return {"status": "success", "total": len(grupos), "data": grupos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener la lista de grupos: {str(e)}")


@router.get("/api/tipos-producto")
async def obtener_tipos_producto(service: ProductividadService = Dep):
    """
    Obtiene la lista de tipos de producto disponibles
    Útil para poblar dropdowns en el frontend
    """
    try:
        tablas = service.tablas_productos()
        tipos = [{"valor": tabla["nombre_tabla"], "label": tabla["nombre_producto"]} for tabla in tablas]
        return {"status": "success", "data": tipos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener tipos de producto: {str(e)}")


@router.get("/api/clasificaciones")
async def obtener_clasificaciones(service: ProductividadService = Dep):
    """
    Obtiene la lista de clasificaciones posibles para artículos
    """
    return {"status": "success", "data": service.clasificaciones()}


@router.get("/api/productividad/tipos-revista")
async def obtener_tipos_revista(service: ProductividadService = Dep):
    """
    Obtiene los tipos de revista disponibles para filtrar artículos
    (NACIONAL, HOMOLOGADA)
    """
    return {"status": "success", "data": service.tipos_revista()}


@router.get("/api/productividad/revistas")
async def obtener_revistas_filtro(
    tipo: Optional[str] = Query(None, description="Filtrar por tipo de revista (NACIONAL, HOMOLOGADA)"),
    q: Optional[str] = Query(None, description="Texto para buscar por nombre de revista"),
    limite: int = Query(
        LIMITE_REVISTAS_PREDETERMINADO,
        ge=1,
        le=LIMITE_REVISTAS_MAXIMO,
        description="Máximo de resultados para el autocompletado",
    ),
    service: ProductividadService = Dep,
):
    """
    Obtiene las revistas del catálogo que tienen artículos registrados.
    Útil para poblar el autocompletado del filtro por nombre de revista.
    """
    try:
        revistas = service.listar_revistas(tipo, q, limite)
        return {"status": "success", "total": len(revistas), "data": revistas}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener las revistas: {str(e)}")
