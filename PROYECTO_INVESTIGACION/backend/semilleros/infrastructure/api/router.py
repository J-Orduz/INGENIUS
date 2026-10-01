"""Driving adapter HTTP del slice semilleros. Delgado: HTTP <-> servicio."""

from typing import Optional

from fastapi import APIRouter, Body, Depends, HTTPException

from backend.bootstrap.controlador import get_semillero_service
from backend.semilleros.application.service import SemilleroService

router = APIRouter(tags=["Semilleros"])

Dep = Depends(get_semillero_service)


@router.get("/api/semilleros")
async def obtener_semilleros(service: SemilleroService = Dep):
    try:
        return {"status": "success", "data": service.listar()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener semilleros: {str(e)}")


@router.get("/api/semilleros/{id_semillero}")
async def obtener_semillero_por_id(id_semillero: str, service: SemilleroService = Dep):
    try:
        semillero = service.obtener(id_semillero)
        if not semillero:
            raise HTTPException(status_code=404, detail=f"No se encontro el semillero con ID: {id_semillero}")
        return {"status": "success", "data": semillero}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el semillero: {str(e)}")


@router.post("/api/semilleros")
async def crear_semillero(
    nombre_semillero: str = Body(..., embed=True, description="Nombre del semillero"),
    grupo_id: Optional[int] = Body(None, embed=True, description="ID del grupo de investigacion asociado"),
    service: SemilleroService = Dep,
):
    try:
        resultado = service.crear(nombre_semillero, grupo_id)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al crear el semillero"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el semillero: {str(e)}")


@router.patch("/api/semilleros/{id_semillero}")
async def actualizar_semillero(
    id_semillero: str,
    nombre_semillero: Optional[str] = Body(None, embed=True, description="Nombre del semillero"),
    grupo_id: Optional[int] = Body(None, embed=True, description="ID del grupo de investigacion"),
    service: SemilleroService = Dep,
):
    try:
        datos_actualizar = {}
        if nombre_semillero is not None:
            datos_actualizar["nombre_semillero"] = nombre_semillero
        if grupo_id is not None:
            datos_actualizar["grupo_id"] = grupo_id
        resultado = service.actualizar(id_semillero, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al actualizar el semillero"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el semillero: {str(e)}")


@router.delete("/api/semilleros/{id_semillero}")
async def eliminar_semillero(id_semillero: str, service: SemilleroService = Dep):
    try:
        resultado = service.eliminar(id_semillero)
        if not resultado["success"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get("error", "Error al eliminar el semillero"),
                    "asociaciones": resultado.get("asociaciones"),
                },
            )
        return {
            "status": "success",
            "message": resultado["message"],
            "id_semillero": resultado["id_semillero"],
            "nombre_semillero": resultado["nombre_semillero"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el semillero: {str(e)}")
