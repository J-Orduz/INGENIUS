"""Adaptador HTTP del catálogo de revistas."""

import os
import tempfile
from typing import Optional
from fastapi import APIRouter, Body, Depends, File, Form, HTTPException, UploadFile
from backend.bootstrap.controlador import get_revistas_service
from backend.revistas.application.service import RevistasService

router = APIRouter(tags=["Catálogo de revistas"])

# pdfplumber mantiene el archivo abierto mientras se parsea, por eso el upload
# se materializa en un temporal y no en memoria.
SUFIJOS = {".csv", ".pdf"}


async def _guardar_temporal(upload: UploadFile) -> tuple[str, str]:
    nombre_original = os.path.basename(upload.filename or "archivo")
    extension = os.path.splitext(nombre_original)[1].lower()
    if extension not in SUFIJOS:
        raise HTTPException(400, f"Extensión no soportada: {extension or '(sin extensión)'}")
    contenido = await upload.read()
    if not contenido:
        raise HTTPException(400, "El archivo está vacío")
    descriptor, ruta = tempfile.mkstemp(suffix=extension, prefix="revistas_")
    with os.fdopen(descriptor, "wb") as archivo:
        archivo.write(contenido)
    return ruta, nombre_original


@router.post("/api/revistas/sincronizar-indice-nacional")
async def sincronizar_indice_nacional(
    archivo: UploadFile = File(..., description="CSV del Índice Nacional de Revistas"),
    reemplazar: bool = Form(True),
    service: RevistasService = Depends(get_revistas_service),
):
    ruta, nombre_original = await _guardar_temporal(archivo)
    try:
        resultado = service.sincronizar_nacionales(
            ruta, reemplazar, nombre_archivo=nombre_original
        )
    finally:
        os.remove(ruta)
    if not resultado.success:
        raise HTTPException(400, resultado.error)
    return {"status": "success", "data": resultado.data}


@router.post("/api/revistas/sincronizar-homologadas")
async def sincronizar_homologadas(
    archivo: UploadFile = File(..., description="PDF del listado de revistas homologadas"),
    tipo_layout: Optional[str] = Form(
        None, description="1 para el listado 2018 (nombre repartido en varias líneas), 2 por defecto"
    ),
    reemplazar: bool = Form(True),
    service: RevistasService = Depends(get_revistas_service),
):
    ruta, nombre_original = await _guardar_temporal(archivo)
    try:
        resultado = service.sincronizar_homologadas(
            ruta, tipo_layout, reemplazar, nombre_archivo=nombre_original
        )
    finally:
        os.remove(ruta)
    if not resultado.success:
        raise HTTPException(400, resultado.error)
    return {"status": "success", "data": resultado.data}


@router.post("/api/revistas/reclasificar-articulos")
async def reclasificar_articulos(
    solo_sin_match: bool = Body(False, embed=True),
    service: RevistasService = Depends(get_revistas_service),
):
    resultado = service.reclasificar_articulos(solo_sin_match)
    if not resultado.success:
        raise HTTPException(500, resultado.error)
    return {"status": "success", "data": resultado.data}


@router.post("/api/revistas/resolver")
async def resolver_revista(
    anio: Optional[int] = Body(None, embed=True),
    issn: Optional[str] = Body(None, embed=True),
    nombre: Optional[str] = Body(None, embed=True),
    service: RevistasService = Depends(get_revistas_service),
):
    if not issn and not nombre:
        raise HTTPException(400, "Se requiere al menos `issn` o `nombre`")
    resultado = service.resolver(anio, issn, nombre)
    if not resultado.success:
        raise HTTPException(404, resultado.error)
    return {"status": "success", "data": resultado.data}