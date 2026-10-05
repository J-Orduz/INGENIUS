from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException
from backend.bootstrap.controlador import get_clasificacion_issn_service
from backend.clasificacion_issn.application.service import ClasificacionISSNService

router = APIRouter(tags=["Clasificador ISSN"])

def _o_404(resultado, codigo: int = 404) -> object:
    if not resultado.success:
        raise HTTPException(codigo, resultado.error)
    return resultado.data


@router.get("/api/clasificador-issn/{issn}")
async def obtener_info_issn(issn: str, service: ClasificacionISSNService = Depends(get_clasificacion_issn_service)):
    try:
        return {"status": "success", "data": _o_404(service.obtener_info(issn))}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, f"Error al consultar el ISSN: {error}")


@router.get("/api/clasificador-issn/{issn}/clasificacion")
async def obtener_clasificacion_issn(issn: str, service: ClasificacionISSNService = Depends(get_clasificacion_issn_service)):
    try:
        return {"status": "success", "issn": issn, "clasificacion": _o_404(service.obtener_clasificacion(issn))}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, f"Error al consultar la clasificación: {error}")


@router.get("/api/clasificador-issn/{issn}/nombre")
async def obtener_nombre_issn(issn: str, service: ClasificacionISSNService = Depends(get_clasificacion_issn_service)):
    try:
        return {"status": "success", "issn": issn, "nombre": _o_404(service.obtener_nombre(issn))}
    except HTTPException:
        raise
    except Exception as error:
        raise HTTPException(500, f"Error al consultar el nombre: {error}")


@router.post("/api/clasificador-issn/clasificar-articulo")
async def clasificar_articulo(
    issn: str = Body(...),
    nombre_revista: Optional[str] = Body(None),
    anio: Optional[int] = Body(None, description="Año de publicación para resolver la vigencia histórica"),
    service: ClasificacionISSNService = Depends(get_clasificacion_issn_service),
):
    try:
        resultado = service.clasificar_articulo(issn, nombre_revista, anio)
        return {"status": "success", "data": resultado.data}
    except Exception as error:
        raise HTTPException(500, f"Error al clasificar el artículo: {error}")
