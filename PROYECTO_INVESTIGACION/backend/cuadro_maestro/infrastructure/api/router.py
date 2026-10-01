"""Driving adapter HTTP del slice cuadro_maestro. Delgado: HTTP <-> servicio."""

import os
from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException
from backend.bootstrap.controlador import get_cuadro_maestro_service
from backend.cuadro_maestro.application.service import CuadroMaestroService

router = APIRouter(tags=["Cuadro maestro"])
Dep = Depends(get_cuadro_maestro_service)

@router.post("/api/cuadro-maestro/proyecto")
async def obtener_cuadro_maestro_por_proyecto(
    id_proyecto: int = Body(..., embed=True, description="ID del proyecto curricular"),
    service: CuadroMaestroService = Dep,
):
    """
    Obtiene el cuadro maestro para un proyecto curricular específico con todos sus grupos
    """
    try:
        datos = service.por_proyecto(id_proyecto)
        if not datos:
            raise HTTPException(status_code=404, detail=f"No se encontró el proyecto con ID: {id_proyecto}")
        return {"status": "success", "data": datos}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error al obtener el cuadro maestro del proyecto: {str(e)}"
        )


@router.post("/api/cuadro-maestro/proyecto/exportar")
async def exportar_cuadro_maestro_proyecto_excel(
    id_proyecto: int = Body(..., description="ID del proyecto curricular"),
    ruta: str = Body(..., description="Ruta de la carpeta donde se guardará"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión"),
    service: CuadroMaestroService = Dep,
):
    """
    Exporta el cuadro maestro de un proyecto específico a un archivo Excel
    """
    try:
        if not nombre_excel.endswith(".xlsx"):
            nombre_excel += ".xlsx"
        ruta_destino = os.path.join(ruta, nombre_excel)
        os.makedirs(ruta, exist_ok=True)
        exito = service.exportar_proyecto(id_proyecto, ruta_destino)
        if exito:
            return {
                "status": "success",
                "message": "Cuadro maestro del proyecto exportado exitosamente",
                "ruta_archivo": ruta_destino,
                "nombre_archivo": nombre_excel,
            }
        raise HTTPException(
            status_code=500, detail="Error al exportar el cuadro maestro del proyecto a Excel"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al exportar: {str(e)}")


@router.get("/api/cuadro-maestro")
async def obtener_cuadro_maestro(service: CuadroMaestroService = Dep):
    """
    Obtiene el cuadro maestro completo con todos los grupos de investigación
    """
    try:
        datos = service.completo()
        if not datos:
            return {
                "status": "success",
                "data": [],
                "message": "No se encontraron datos de grupos de investigación",
            }
        return {"status": "success", "total_grupos": len(datos), "data": datos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el cuadro maestro: {str(e)}")


@router.get("/api/cuadro-maestro/grupo/{id_grupo}")
async def obtener_cuadro_maestro_por_grupo(id_grupo: int, service: CuadroMaestroService = Dep):
    """
    Obtiene el cuadro maestro para un grupo específico
    """
    try:
        datos = service.por_grupo(id_grupo)
        if not datos:
            raise HTTPException(status_code=404, detail=f"No se encontró el grupo con ID: {id_grupo}")
        return {"status": "success", "data": datos}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error al obtener el cuadro maestro del grupo: {str(e)}"
        )


@router.post("/api/cuadro-maestro/exportar/excel")
async def exportar_cuadro_maestro_excel(
    ruta: str = Body(..., description="Ruta de la carpeta donde se guardará"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión"),
    service: CuadroMaestroService = Dep,
):
    """
    Exporta el cuadro maestro a una ubicación y nombre definidos por el front-end
    """
    try:
        if not nombre_excel.endswith(".xlsx"):
            nombre_excel += ".xlsx"
        ruta_destino = os.path.join(ruta, nombre_excel)
        os.makedirs(ruta, exist_ok=True)
        exito = service.exportar_completo(ruta_destino)
        if exito:
            return {
                "status": "success",
                "message": "Archivo exportado correctamente",
                "ruta_final": ruta_destino,
            }
        raise HTTPException(status_code=500, detail="Error al generar el Excel")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al exportar: {str(e)}")


@router.get("/api/proyectos-con-grupos")
async def obtener_proyectos_con_grupos(service: CuadroMaestroService = Dep):
    """
    Obtiene la lista de proyectos curriculares con el total de grupos asociados a cada uno
    """
    try:
        proyectos = service.proyectos_con_grupos()
        if not proyectos:
            return {"status": "success", "data": [], "message": "No se encontraron proyectos"}
        return {"status": "success", "total": len(proyectos), "data": proyectos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener proyectos con grupos: {str(e)}")


@router.post("/api/cuadro-maestro/proyecto/fechas")
async def obtener_cuadro_maestro_por_proyecto_con_fechas(
    id_proyecto: int = Body(..., embed=True, description="ID del proyecto curricular"),
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango"),
    service: CuadroMaestroService = Dep,
):
    """
    Obtiene el cuadro maestro de un proyecto con filtro por rango de años
    """
    try:
        datos = service.por_fechas(id_proyecto, anio_inicio, anio_fin)
        if not datos:
            raise HTTPException(status_code=404, detail=f"No se encontró el proyecto con ID: {id_proyecto}")
        return {"status": "success", "data": datos}
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error en endpoint: {e}")
        import traceback

        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener el cuadro maestro del proyecto con fechas: {str(e)}",
        )


@router.post("/api/cuadro-maestro/proyecto/fechas/exportar")
async def exportar_cuadro_maestro_proyecto_con_fechas_excel(
    id_proyecto: int = Body(..., description="ID del proyecto curricular"),
    ruta: str = Body(..., description="Ruta de la carpeta donde se guardará"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión"),
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango"),
    service: CuadroMaestroService = Dep,
):
    """
    Exporta el cuadro maestro de un proyecto a Excel filtrando por rango de años
    """
    try:
        if not nombre_excel.endswith(".xlsx"):
            nombre_excel += ".xlsx"
        ruta_destino = os.path.join(ruta, nombre_excel)
        os.makedirs(ruta, exist_ok=True)
        exito = service.exportar_proyecto_fechas(id_proyecto, ruta_destino, anio_inicio, anio_fin)
        if exito:
            return {
                "status": "success",
                "message": "Cuadro maestro del proyecto exportado exitosamente",
                "ruta_archivo": ruta_destino,
                "nombre_archivo": nombre_excel,
                "filtros": {"anio_inicio": anio_inicio, "anio_fin": anio_fin},
            }
        raise HTTPException(
            status_code=500, detail="Error al exportar el cuadro maestro del proyecto a Excel"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al exportar: {str(e)}")
