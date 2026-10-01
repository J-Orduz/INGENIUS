"""Driving adapter HTTP del slice novedades. Delgado: HTTP <-> servicio."""

from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException
from backend.bootstrap.controlador import get_novedad_service
from backend.novedades.application.service import NovedadService

router = APIRouter(tags=["Novedades"])
Dep = Depends(get_novedad_service)

@router.get("/api/proyectos-investigacion/{id_proyecto}/novedades")
async def obtener_novedades_proyecto(id_proyecto: str, service: NovedadService = Dep):
    try:
        return {"status": "success", "data": service.listar_por_proyecto(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener novedades: {str(e)}")


@router.get("/api/novedades/{id_novedad}")
async def obtener_novedad_por_id(id_novedad: str, service: NovedadService = Dep):
    try:
        novedad = service.obtener(id_novedad)
        if not novedad:
            raise HTTPException(status_code=404, detail=f"No se encontro la novedad con ID: {id_novedad}")
        return {"status": "success", "data": novedad}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener la novedad: {str(e)}")


@router.post("/api/novedades")
async def crear_novedad(
    proyecto_investigacion_id: str = Body(..., embed=True),
    tipo_novedad_id: str = Body(..., embed=True),
    motivo: Optional[str] = Body(None, embed=True),
    descripcion: Optional[str] = Body(None, embed=True),
    fecha_aprob_consejo: Optional[str] = Body(None, embed=True),
    num_acta_consejo: Optional[str] = Body(None, embed=True),
    fecha_aprob_comite: Optional[str] = Body(None, embed=True),
    num_acta_comite: Optional[str] = Body(None, embed=True),
    service: NovedadService = Dep,
):
    try:
        datos = {
            "proyecto_investigacion_id": proyecto_investigacion_id,
            "tipo_novedad_id": tipo_novedad_id,
            "motivo": motivo,
            "descripcion": descripcion,
            "fecha_aprob_consejo": fecha_aprob_consejo,
            "num_acta_consejo": num_acta_consejo,
            "fecha_aprob_comite": fecha_aprob_comite,
            "num_acta_comite": num_acta_comite,
        }
        resultado = service.crear(datos)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al crear la novedad"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear la novedad: {str(e)}")


@router.patch("/api/novedades/{id_novedad}")
async def actualizar_novedad(
    id_novedad: str,
    motivo: Optional[str] = Body(None, embed=True),
    descripcion: Optional[str] = Body(None, embed=True),
    tipo_novedad_id: Optional[str] = Body(None, embed=True),
    fecha_aprob_consejo: Optional[str] = Body(None, embed=True),
    num_acta_consejo: Optional[str] = Body(None, embed=True),
    fecha_aprob_comite: Optional[str] = Body(None, embed=True),
    num_acta_comite: Optional[str] = Body(None, embed=True),
    service: NovedadService = Dep,
):
    try:
        datos_actualizar = {}
        if motivo is not None:
            datos_actualizar["motivo"] = motivo
        if descripcion is not None:
            datos_actualizar["descripcion"] = descripcion
        if tipo_novedad_id is not None:
            datos_actualizar["tipo_novedad_id"] = tipo_novedad_id
        if fecha_aprob_consejo is not None:
            datos_actualizar["fecha_aprob_consejo"] = fecha_aprob_consejo
        if num_acta_consejo is not None:
            datos_actualizar["num_acta_consejo"] = num_acta_consejo
        if fecha_aprob_comite is not None:
            datos_actualizar["fecha_aprob_comite"] = fecha_aprob_comite
        if num_acta_comite is not None:
            datos_actualizar["num_acta_comite"] = num_acta_comite
        resultado = service.actualizar(id_novedad, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al actualizar la novedad"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar la novedad: {str(e)}")


# @router.delete("/api/novedades/{id_novedad}")
# async def eliminar_novedad(id_novedad: str, service: NovedadService = Dep):
#     try:
#         resultado = service.eliminar(id_novedad)
#         if not resultado['success']:
#             raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al eliminar la novedad'))
#         return {"status": "success", "message": resultado['message'], "id_novedad": resultado['id_novedad']}
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error al eliminar la novedad: {str(e)}")
