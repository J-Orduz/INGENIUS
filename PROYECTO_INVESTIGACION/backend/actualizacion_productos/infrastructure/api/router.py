from fastapi import APIRouter, Depends, HTTPException, Request
from backend.actualizacion_productos.application.service import ActualizacionProductosService
from backend.bootstrap.controlador import get_actualizacion_productos_service

router = APIRouter(tags=["Actualización de productos"])

@router.post("/api/productividad/actualizar-productos")
async def actualizar_productos_desde_urls(
    request: Request,
    service: ActualizacionProductosService = Depends(get_actualizacion_productos_service),
):
    try:
        urls = (await request.json()).get("urls", [])
        if not urls: raise HTTPException(400, "Se requiere al menos una URL")
        resultados = await service.desde_urls(urls)
        return {"status": "success", "data": resultados, "total_procesados": len(resultados)}
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al actualizar productos: {error}")
