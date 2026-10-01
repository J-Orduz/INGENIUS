"""Driving adapter HTTP del slice proyectos_curriculares. Delgado: HTTP <-> servicio."""

import os
from typing import Optional
from fastapi import APIRouter, Body, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from backend.bootstrap.controlador import get_proyecto_curricular_service
from backend.proyectos_curriculares.application.service import ProyectoCurricularService
from backend.shared.infrastructure.files import (
    ALLOWED_IMAGE_EXTENSIONS,
    ensure_proyectos_uploads_dir,
)

router = APIRouter(tags=["Proyectos curriculares"])
Dep = Depends(get_proyecto_curricular_service)

@router.get("/api/proyectos")
async def obtener_lista_proyectos(service: ProyectoCurricularService = Dep):
    """
    Obtiene la lista completa de proyectos curriculares
    Útil para poblar dropdowns en el frontend
    """
    try:
        proyectos = service.listar()
        return {"status": "success", "total": len(proyectos), "data": proyectos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener la lista de proyectos: {str(e)}")


@router.get("/api/proyectos/{id_proyecto}")
async def obtener_proyecto_por_id(id_proyecto: int, service: ProyectoCurricularService = Dep):
    """
    Obtiene un proyecto curricular por ID
    """
    try:
        datos = service.obtener(id_proyecto)
        if not datos:
            raise HTTPException(
                status_code=404, detail=f"No se encontro el proyecto curricular con ID: {id_proyecto}"
            )
        return {"status": "success", "data": datos}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el proyecto curricular: {str(e)}")


@router.post("/api/proyectos")
async def crear_proyecto_curricular(
    nombre_proyecto: str = Body(..., embed=True, description="Nombre del proyecto curricular"),
    service: ProyectoCurricularService = Dep,
):
    """
    Crea un proyecto curricular
    """
    try:
        resultado = service.crear(nombre_proyecto)
        if not resultado["success"]:
            raise HTTPException(
                status_code=400, detail=resultado.get("error", "Error al crear el proyecto curricular")
            )
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el proyecto curricular: {str(e)}")


@router.patch("/api/proyectos/{id_proyecto}")
async def actualizar_proyecto_curricular(
    id_proyecto: int,
    nombre_proyecto: Optional[str] = Body(None, embed=True, description="Nombre del proyecto curricular"),
    service: ProyectoCurricularService = Dep,
):
    """
    Actualiza parcialmente un proyecto curricular
    """
    try:
        datos_actualizar = {}
        if nombre_proyecto is not None:
            datos_actualizar["nombre_proyecto"] = nombre_proyecto
        resultado = service.actualizar(id_proyecto, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(
                status_code=400, detail=resultado.get("error", "Error al actualizar el proyecto curricular")
            )
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el proyecto curricular: {str(e)}")


@router.delete("/api/proyectos/{id_proyecto}")
async def eliminar_proyecto_curricular(id_proyecto: int, service: ProyectoCurricularService = Dep):
    """
    Elimina un proyecto curricular si no tiene grupos asociados
    """
    try:
        resultado = service.eliminar(id_proyecto)
        if not resultado["success"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get("error", "Error al eliminar el proyecto curricular"),
                    "asociaciones": resultado.get("asociaciones"),
                },
            )
        return {
            "status": "success",
            "message": resultado["message"],
            "id_proyecto": resultado["id_proyecto"],
            "nombre_proyecto": resultado["nombre_proyecto"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el proyecto curricular: {str(e)}")


UPLOADS_DIR = ensure_proyectos_uploads_dir()

ALLOWED_EXTENSIONS = ALLOWED_IMAGE_EXTENSIONS


@router.post("/api/proyectos/{id_proyecto}/imagen")
async def subir_imagen_proyecto(
    id_proyecto: int, archivo: UploadFile = File(...), service: ProyectoCurricularService = Dep
):
    ext = os.path.splitext(archivo.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400, detail=f"Tipo de archivo no permitido. Use: {', '.join(ALLOWED_EXTENSIONS)}"
        )
    proyecto = service.obtener(id_proyecto)
    if not proyecto:
        raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")
    nombre_archivo = f"{id_proyecto}{ext}"
    ruta_completa = os.path.join(UPLOADS_DIR, nombre_archivo)
    contenido = await archivo.read()
    with open(ruta_completa, "wb") as f:
        f.write(contenido)
    resultado = service.guardar_imagen(id_proyecto, nombre_archivo)
    if not resultado["success"]:
        os.remove(ruta_completa)
        raise HTTPException(status_code=400, detail=resultado.get("error", "Error al guardar la imagen"))
    return {"status": "success", "message": "Imagen subida correctamente", "imagen": nombre_archivo}


@router.get("/api/proyectos/{id_proyecto}/imagen")
async def obtener_imagen_proyecto(id_proyecto: int, service: ProyectoCurricularService = Dep):
    proyecto = service.obtener(id_proyecto)
    if not proyecto:
        raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")
    imagen = proyecto.get("imagen")
    if not imagen:
        raise HTTPException(status_code=404, detail="El proyecto no tiene imagen")
    ruta_completa = os.path.join(UPLOADS_DIR, imagen)
    if not os.path.exists(ruta_completa):
        raise HTTPException(status_code=404, detail="Archivo de imagen no encontrado")
    ext = os.path.join(imagen)[1:].lower()
    mime_types = {
        "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
        "gif": "image/gif", "webp": "image/webp",
    }
    return FileResponse(ruta_completa, media_type=mime_types.get(ext, "image/png"))


@router.delete("/api/proyectos/{id_proyecto}/imagen")
async def eliminar_imagen_proyecto(id_proyecto: int, service: ProyectoCurricularService = Dep):
    proyecto = service.obtener(id_proyecto)
    if not proyecto:
        raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")
    imagen = proyecto.get("imagen")
    if imagen:
        ruta_completa = os.path.join(UPLOADS_DIR, imagen)
        if os.path.exists(ruta_completa):
            os.remove(ruta_completa)
    resultado = service.eliminar_imagen(id_proyecto)
    if not resultado["success"]:
        raise HTTPException(status_code=400, detail=resultado.get("error", "Error al eliminar la imagen"))
    return {"status": "success", "message": "Imagen eliminada correctamente"}
