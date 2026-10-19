"""Driving adapter HTTP del slice alertas. Delgado: HTTP <-> servicio."""

from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException, Query
from backend.bootstrap.controlador import get_alerta_service
from backend.alertas.application.service import AlertaService

router = APIRouter(tags=["Alertas"])
Dep = Depends(get_alerta_service)


@router.get("/api/alertas")
async def obtener_alertas(
    estado: Optional[str] = Query(None, description="Filtrar por estado (PENDIENTE, ENVIADA)"),
    tipo_alerta: Optional[str] = Query(
        None, description="Filtrar por tipo (FINALIZACION_PROYECTO, SOLICITUD_INFORME)"
    ),
    dias: Optional[int] = Query(
        None, ge=0, description="Alertas con fecha a 'dias' días o menos (incluye vencidas)"
    ),
    enviadas_dias: Optional[int] = Query(
        None, ge=0, description="Alertas enviadas en los últimos N días (para la campana)"
    ),
    limite: Optional[int] = Query(None, ge=1, le=500, description="Máximo de resultados"),
    service: AlertaService = Dep,
):
    """Lista alertas. Para la campana del front: ?estado=ENVIADA&enviadas_dias=30"""
    try:
        alertas = service.listar(
            estado=estado,
            tipo_alerta=tipo_alerta,
            dias=dias,
            enviadas_dias=enviadas_dias,
            limite=limite,
        )
        return {"status": "success", "total": len(alertas), "data": alertas}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener las alertas: {str(e)}")


@router.post("/api/alertas/verificar")
async def verificar_alertas(
    dias: int = Body(30, embed=True, description="Ventana de días para enviar alertas"),
    service: AlertaService = Dep,
):
    """Corre el verificador: envía las alertas PENDIENTE a 'dias' o menos de su fecha."""
    try:
        resultado = service.verificar_y_enviar(dias)
        if not resultado.get("success"):
            raise HTTPException(
                status_code=500, detail=resultado.get("error", "Error al verificar las alertas")
            )
        return {"status": "success", "data": resultado}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al verificar las alertas: {str(e)}")
