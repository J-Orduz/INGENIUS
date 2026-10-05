"""Driving adapter HTTP del slice verificaciones. Delgado: HTTP <-> servicio."""

from fastapi import APIRouter, Depends, HTTPException
from backend.bootstrap.controlador import get_verificacion_service
from backend.verificaciones.application.service import VerificacionService
from backend.verificaciones.domain.entities import (
    FUENTE_REVISTAS_HOMOLOGADAS,
    FUENTE_REVISTAS_NACIONALES,
)

router = APIRouter(tags=["Verificaciones"])
Dep = Depends(get_verificacion_service)


@router.get("/api/verificaciones/revistas")
async def obtener_verificaciones_revistas(service: VerificacionService = Dep):
    try:
        resultado = service.obtener_resumen_revistas()
        if not resultado.success:
            raise HTTPException(status_code=500, detail=resultado.error)
        return {"status": "success", "data": resultado.data}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener las verificaciones de revistas: {error}",
        )


@router.get("/api/verificaciones/revistas-nacionales")
async def obtener_verificacion_nacionales(service: VerificacionService = Dep):
    resultado = service.obtener_ultima(FUENTE_REVISTAS_NACIONALES)
    if not resultado.success:
        raise HTTPException(status_code=404, detail=resultado.error)
    return {"status": "success", "data": resultado.data}


@router.get("/api/verificaciones/revistas-homologadas")
async def obtener_verificacion_homologadas(service: VerificacionService = Dep):
    resultado = service.obtener_ultima(FUENTE_REVISTAS_HOMOLOGADAS)
    if not resultado.success:
        raise HTTPException(status_code=404, detail=resultado.error)
    return {"status": "success", "data": resultado.data}
