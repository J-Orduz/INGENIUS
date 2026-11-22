"""API de configuración visual (paleta de colores e imágenes de la app).

GET /api/config/paleta                 -> paleta efectiva (público: el front la aplica al cargar)
PUT /api/config/paleta                 -> guarda la paleta (ADMIN)
POST /api/config/paleta/restablecer    -> vuelve a la original   (ADMIN)
GET /api/config/imagenes               -> catálogo con tamaños   (público)
PUT /api/config/imagenes/{nombre}      -> reemplaza conservando el nombre (ADMIN)
"""

from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel

from backend.bootstrap.controlador import get_configuracion_service
from backend.configuracion.application.service import ConfiguracionService, MAX_IMAGEN_BYTES
from backend.configuracion.domain.errors import (
    ErrorConfiguracion,
    ImagenNoEncontrada,
)

router = APIRouter(prefix="/api/config", tags=["configuracion"])


class PaletaBody(BaseModel):
    colores: dict


def _servicio(service: ConfiguracionService = Depends(get_configuracion_service)) -> ConfiguracionService:
    return service


@router.get("/paleta")
def obtener_paleta(service: ConfiguracionService = Depends(_servicio)):
    """Paleta efectiva (original o personalizada). Pública: el front la aplica al montar."""
    return service.obtener_paleta()


@router.put("/paleta")
def guardar_paleta(body: PaletaBody, service: ConfiguracionService = Depends(_servicio)):
    try:
        return service.guardar_paleta(body.colores)
    except ErrorConfiguracion as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/paleta/restablecer")
def restablecer_paleta(service: ConfiguracionService = Depends(_servicio)):
    """Borra la paleta personalizada: la aplicación vuelve a la original."""
    try:
        return service.restablecer_paleta()
    except ErrorConfiguracion as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/imagenes")
def listar_imagenes(categoria: Optional[str] = None, service: ConfiguracionService = Depends(_servicio)):
    """Catálogo de imágenes con dimensiones reales y tamaño sugerido."""
    try:
        return service.listar_imagenes(categoria)
    except ErrorConfiguracion as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.put("/imagenes/{nombre}")
async def reemplazar_imagen(
    nombre: str,
    archivo: UploadFile = File(...),
    service: ConfiguracionService = Depends(_servicio),
):
    """Reemplaza la imagen conservando el mismo nombre en ui/public."""
    try:
        contenido = await archivo.read()
        return service.reemplazar_imagen(nombre, contenido)
    except ImagenNoEncontrada as exc:
        raise HTTPException(status_code=404, detail=f"Imagen no encontrada: {exc}") from exc
    except ErrorConfiguracion as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        await archivo.close()


__all__ = ["router", "MAX_IMAGEN_BYTES"]
