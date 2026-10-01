from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException
from backend.bootstrap.controlador import (
    get_catalogo_novedades_service,
    get_catalogo_productos_service,
)
from backend.catalogos.application.service import CatalogoNovedadesService, CatalogoProductosService

router = APIRouter(tags=["Catálogos"])

def _respuesta(resultado, accion, id_key=None):
    if not resultado["success"]:
        detalle = {"message": resultado.get("error", f"Error al {accion}"), "asociaciones": resultado.get("asociaciones")} if accion == "eliminar" else resultado.get("error", f"Error al {accion}")
        raise HTTPException(status_code=400, detail=detalle)
    respuesta = {"status": "success", "message": resultado["message"]}
    if id_key: respuesta[id_key] = resultado[id_key]
    else: respuesta["data"] = resultado["data"]
    return respuesta


@router.get("/api/tipos-productos")
async def listar_tipos_producto(service: CatalogoProductosService = Depends(get_catalogo_productos_service)):
    try: return {"status": "success", "data": service.listar()}
    except Exception as error: raise HTTPException(500, f"Error al obtener tipos de productos: {error}")


@router.get("/api/tipos-productos/{id_tipo}")
async def obtener_tipo_producto(id_tipo: str, service: CatalogoProductosService = Depends(get_catalogo_productos_service)):
    try:
        tipo = service.obtener(id_tipo)
        if not tipo: raise HTTPException(404, f"No se encontro el tipo de producto con ID: {id_tipo}")
        return {"status": "success", "data": tipo}
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al obtener el tipo de producto: {error}")


@router.post("/api/tipos-productos")
async def crear_tipo_producto(
    nombre_tipo_producto: str = Body(..., embed=True),
    service: CatalogoProductosService = Depends(get_catalogo_productos_service),
):
    try: return _respuesta(service.crear(nombre_tipo_producto), "crear")
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al crear el tipo de producto: {error}")


@router.patch("/api/tipos-productos/{id_tipo}")
async def actualizar_tipo_producto(
    id_tipo: str,
    nombre_tipo_producto: Optional[str] = Body(None, embed=True),
    service: CatalogoProductosService = Depends(get_catalogo_productos_service),
):
    if nombre_tipo_producto is None: raise HTTPException(400, "El nombre del tipo de producto es obligatorio")
    try: return _respuesta(service.actualizar(id_tipo, nombre_tipo_producto), "actualizar")
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al actualizar el tipo de producto: {error}")


@router.delete("/api/tipos-productos/{id_tipo}")
async def eliminar_tipo_producto(id_tipo: str, service: CatalogoProductosService = Depends(get_catalogo_productos_service)):
    try: return _respuesta(service.eliminar(id_tipo), "eliminar", "id_tipo_producto")
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al eliminar el tipo de producto: {error}")


@router.get("/api/tipos-novedad")
async def listar_tipos_novedad(service: CatalogoNovedadesService = Depends(get_catalogo_novedades_service)):
    try: return {"status": "success", "data": service.listar()}
    except Exception as error: raise HTTPException(500, f"Error al obtener tipos de novedad: {error}")


@router.get("/api/tipos-novedad/{id_tipo}")
async def obtener_tipo_novedad(id_tipo: str, service: CatalogoNovedadesService = Depends(get_catalogo_novedades_service)):
    try:
        tipo = service.obtener(id_tipo)
        if not tipo: raise HTTPException(404, f"No se encontro el tipo de novedad con ID: {id_tipo}")
        return {"status": "success", "data": tipo}
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al obtener el tipo de novedad: {error}")


@router.post("/api/tipos-novedad")
async def crear_tipo_novedad(
    nombre_tipo_novedad: str = Body(..., embed=True),
    service: CatalogoNovedadesService = Depends(get_catalogo_novedades_service),
):
    try: return _respuesta(service.crear(nombre_tipo_novedad), "crear")
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al crear el tipo de novedad: {error}")


@router.patch("/api/tipos-novedad/{id_tipo}")
async def actualizar_tipo_novedad(
    id_tipo: str,
    nombre_tipo_novedad: Optional[str] = Body(None, embed=True),
    service: CatalogoNovedadesService = Depends(get_catalogo_novedades_service),
):
    if nombre_tipo_novedad is None: raise HTTPException(400, "El nombre del tipo de novedad es obligatorio")
    try: return _respuesta(service.actualizar(id_tipo, nombre_tipo_novedad), "actualizar")
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al actualizar el tipo de novedad: {error}")


@router.delete("/api/tipos-novedad/{id_tipo}")
async def eliminar_tipo_novedad(id_tipo: str, service: CatalogoNovedadesService = Depends(get_catalogo_novedades_service)):
    try: return _respuesta(service.eliminar(id_tipo), "eliminar", "id_tipo_novedad")
    except HTTPException: raise
    except Exception as error: raise HTTPException(500, f"Error al eliminar el tipo de novedad: {error}")
