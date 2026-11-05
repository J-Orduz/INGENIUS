"""Driving adapter HTTP del slice estadisticas_proyectos. Delgado: HTTP <-> servicio."""

import os
from typing import Any, Dict, Optional

from fastapi import APIRouter, Body, Depends, HTTPException

from backend.bootstrap.controlador import get_estadisticas_proyectos_service
from backend.estadisticas_proyectos.application.service import (
    EstadisticasProyectosService,
    ValidationErrorRuta,
)
from backend.shared.domain.errors import ValidationError

router = APIRouter(tags=["Estadísticas de proyectos"])
Dep = Depends(get_estadisticas_proyectos_service)


@router.post("/api/proyectos-investigacion/estadisticas")
async def obtener_estadisticas_proyectos(
    anio_especifico: Optional[int] = Body(None, description="Año específico (piso 1980)"),
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango (piso 1980)"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango (piso 1980)"),
    proyecto_curricular_id: Optional[int] = Body(None, description="ID del proyecto curricular"),
    grupo_id: Optional[int] = Body(None, description="ID del grupo de investigación"),
    service: EstadisticasProyectosService = Dep,
):
    """Estadísticas de los proyectos de investigación para las gráficas del frontend.
    Todos los filtros son opcionales; sin filtros devuelve los totales de todos
    los proyectos. El año específico y el rango de años son excluyentes.
    """
    try:
        datos = service.consultar(
            {
                "anio_especifico": anio_especifico,
                "anio_inicio": anio_inicio,
                "anio_fin": anio_fin,
                "proyecto_curricular_id": proyecto_curricular_id,
                "grupo_id": grupo_id,
            }
        )
        return {"status": "success", "data": datos}
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error al obtener las estadísticas: {str(e)}"
        )


@router.post("/api/proyectos-investigacion/estadisticas/exportar-excel")
async def exportar_estadisticas_excel(
    filtros: Dict[str, Any] = Body(default={}, description="Mismos filtros de la consulta"),
    ruta: str = Body(..., description="Ruta de la carpeta destino"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión"),
    service: EstadisticasProyectosService = Dep,
):
    """Exporta las estadísticas (con o sin filtros) a un Excel de 4 hojas:
    Subtipos, Estados, Financiadores y Proyectos."""
    try:
        ruta_destino = service.exportar_excel(filtros, ruta, nombre_excel)
        nombre = os.path.basename(ruta_destino)
        return {
            "status": "success",
            "message": "Estadísticas exportadas exitosamente",
            "ruta_archivo": ruta_destino,
            "nombre_archivo": nombre,
        }
    except (ValidationError, ValidationErrorRuta) as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al exportar: {str(e)}")
