"""Driving adapter HTTP del slice grupos_investigacion. Delgado: HTTP <-> servicio."""

from typing import List, Optional
from fastapi import APIRouter, Body, Depends, HTTPException
from backend.bootstrap.controlador import get_grupo_service
from backend.grupos_investigacion.application.service import GrupoService

router = APIRouter(tags=["Grupos de investigación"])
Dep = Depends(get_grupo_service)

@router.get("/api/grupos/todos")
async def obtener_todos_los_grupos(service: GrupoService = Dep):
    """
    Obtiene toda la información de todos los grupos de investigación
    """
    try:
        datos = service.listar()
        if not datos:
            return {
                "status": "success",
                "data": [],
                "message": "No se encontraron grupos de investigación",
            }
        return {"status": "success", "total": len(datos), "data": datos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener los grupos: {str(e)}")


@router.post("/api/grupos/id")
async def obtener_grupo_por_id(
    id_grupo: int = Body(..., embed=True, description="ID del grupo de investigación"),
    service: GrupoService = Dep,
):
    """
    Obtiene toda la información de un grupo específico por su ID
    """
    try:
        datos = service.obtener(id_grupo)
        if not datos:
            raise HTTPException(status_code=404, detail=f"No se encontró el grupo con ID: {id_grupo}")
        return {"status": "success", "data": datos}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el grupo: {str(e)}")


@router.post("/api/grupos/proyecto")
async def obtener_grupos_por_proyecto(
    id_proyecto: int = Body(..., embed=True, description="ID del proyecto curricular"),
    service: GrupoService = Dep,
):
    """
    Obtiene todos los grupos que pertenecen a un proyecto curricular específico,
    incluyendo los que tienen este proyecto como principal o como adicional.
    """
    try:
        datos = service.por_proyecto(id_proyecto)
        if not datos:
            return {
                "status": "success",
                "data": [],
                "message": f"No se encontraron grupos para el proyecto con ID: {id_proyecto}",
            }
        return {"status": "success", "total": len(datos), "data": datos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener grupos por proyecto: {str(e)}")


@router.post("/api/grupos/productos")
async def obtener_productos_por_grupo(
    id_grupo: int = Body(..., embed=True, description="ID del grupo de investigación"),
    service: GrupoService = Dep,
):
    """
    Obtiene la cantidad de cada tipo de producto para un grupo específico
    """
    try:
        datos = service.productos_por_grupo(id_grupo)
        if not datos:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontraron productos para el grupo con ID: {id_grupo}",
            )
        return {"status": "success", "data": datos}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener productos del grupo: {str(e)}")


@router.patch("/api/grupos/{id_grupo}")
async def actualizar_grupo_parcial(
    id_grupo: int,
    id_proyecto: Optional[int] = Body(None, description="ID del proyecto curricular"),
    cod_minciencias: Optional[str] = Body(None, description="Código MinCiencias del grupo"),
    nombre_grupo: Optional[str] = Body(None, description="Nombre del grupo de investigación"),
    sigla: Optional[str] = Body(None, description="Sigla del grupo"),
    director: Optional[str] = Body(None, description="Director del grupo"),
    clasificacion: Optional[str] = Body(None, description="Clasificación en MinCiencias (A1, A2, B, C)"),
    lineas_investigacion: Optional[str] = Body(None, description="Líneas de investigación"),
    num_proyectos_recursos_especie: Optional[int] = Body(None, description="Número de proyectos con recursos en especie"),
    correo: Optional[str] = Body(None, description="Correo electrónico del grupo"),
    areas_conocimiento: Optional[str] = Body(None, description="Áreas de conocimiento"),
    link_gruplac: Optional[str] = Body(None, description="Enlace al GrupLAC"),
    link_pagina_web: Optional[str] = Body(None, description="Enlace a la página web del grupo"),
    proyectos_adicionales: Optional[List[int]] = Body(None, description="Lista de IDs de proyectos curriculares adicionales"),
    service: GrupoService = Dep,
):
    """
    Actualiza parcialmente los datos de un grupo de investigación (PATCH).
    Solo se actualizan los campos que se proporcionan en la solicitud.
    """
    try:
        datos_actualizar = {}
        if id_proyecto is not None:
            datos_actualizar["id_proyecto"] = id_proyecto
        if cod_minciencias is not None:
            datos_actualizar["cod_minciencias"] = cod_minciencias
        if nombre_grupo is not None:
            datos_actualizar["nombre_grupo"] = nombre_grupo
        if sigla is not None:
            datos_actualizar["sigla"] = sigla
        if director is not None:
            datos_actualizar["director"] = director
        if clasificacion is not None:
            datos_actualizar["clasificacion"] = clasificacion
        if lineas_investigacion is not None:
            datos_actualizar["lineas_investigacion"] = lineas_investigacion
        if num_proyectos_recursos_especie is not None:
            datos_actualizar["num_proyectos_recursos_especie"] = num_proyectos_recursos_especie
        if correo is not None:
            datos_actualizar["correo"] = correo
        if areas_conocimiento is not None:
            datos_actualizar["areas_conocimiento"] = areas_conocimiento
        if link_gruplac is not None:
            datos_actualizar["link_gruplac"] = link_gruplac
        if link_pagina_web is not None:
            datos_actualizar["link_pagina_web"] = link_pagina_web
        if proyectos_adicionales is not None:
            datos_actualizar["proyectos_adicionales"] = proyectos_adicionales
        resultado = service.actualizar(id_grupo, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al actualizar el grupo"))
        return {
            "status": "success",
            "message": resultado["message"],
            "campos_actualizados": resultado["campos_actualizados"],
            "data": resultado["data"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el grupo: {str(e)}")


@router.delete("/api/grupos/{id_grupo}")
async def eliminar_grupo(id_grupo: int, service: GrupoService = Dep):
    """
    Elimina un grupo de investigación y todos sus productos asociados
    """
    try:
        resultado = service.eliminar(id_grupo)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al eliminar el grupo"))
        return {
            "status": "success",
            "message": resultado["message"],
            "id_grupo": resultado["id_grupo"],
            "nombre_grupo": resultado["nombre_grupo"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el grupo: {str(e)}")
