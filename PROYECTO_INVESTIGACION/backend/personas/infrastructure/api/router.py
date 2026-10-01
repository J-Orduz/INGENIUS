"""Driving adapter HTTP del slice personas. Delgado: HTTP <-> servicios."""

from typing import Optional
from fastapi import APIRouter, Body, Depends, HTTPException
from backend.bootstrap.controlador import get_estudiante_service, get_investigador_service
from backend.personas.application.service import EstudianteService, InvestigadorService

router = APIRouter(tags=["Personas"])
DepInv = Depends(get_investigador_service)
DepEst = Depends(get_estudiante_service)


@router.get("/api/investigadores")
async def obtener_investigadores(service: InvestigadorService = DepInv): 
    try:
        return {"status": "success", "data": service.listar()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener investigadores: {str(e)}")


@router.get("/api/investigadores/{id_investigador}")
async def obtener_investigador_por_id(id_investigador: str, service: InvestigadorService = DepInv):
    try:
        investigador = service.obtener(id_investigador)
        if not investigador:
            raise HTTPException(status_code=404, detail=f"No se encontro el investigador con ID: {id_investigador}")
        return {"status": "success", "data": investigador}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el investigador: {str(e)}")


@router.post("/api/investigadores")
async def crear_investigador(
    nombre: str = Body(..., embed=True, description="Nombre del investigador"),
    link_cvlac: Optional[str] = Body(None, embed=True, description="Link a CVLAC"),
    link_google_scholar: Optional[str] = Body(None, embed=True, description="Link a Google Scholar"),
    link_orcid: Optional[str] = Body(None, embed=True, description="Link a ORCID"),
    service: InvestigadorService = DepInv,
):
    try:
        resultado = service.crear(nombre, link_cvlac, link_google_scholar, link_orcid)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al crear el investigador"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el investigador: {str(e)}")


@router.patch("/api/investigadores/{id_investigador}")
async def actualizar_investigador(
    id_investigador: str,
    nombre: Optional[str] = Body(None, embed=True, description="Nombre del investigador"),
    link_cvlac: Optional[str] = Body(None, embed=True, description="Link a CVLAC"),
    link_google_scholar: Optional[str] = Body(None, embed=True, description="Link a Google Scholar"),
    link_orcid: Optional[str] = Body(None, embed=True, description="Link a ORCID"),
    service: InvestigadorService = DepInv,
):
    try:
        datos_actualizar = {}
        if nombre is not None:
            datos_actualizar["nombre"] = nombre
        if link_cvlac is not None:
            datos_actualizar["link_cvlac"] = link_cvlac
        if link_google_scholar is not None:
            datos_actualizar["link_google_scholar"] = link_google_scholar
        if link_orcid is not None:
            datos_actualizar["link_orcid"] = link_orcid
        resultado = service.actualizar(id_investigador, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al actualizar el investigador"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el investigador: {str(e)}")


@router.delete("/api/investigadores/{id_investigador}")
async def eliminar_investigador(id_investigador: str, service: InvestigadorService = DepInv):
    try:
        resultado = service.eliminar(id_investigador)
        if not resultado["success"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get("error", "Error al eliminar el investigador"),
                    "asociaciones": resultado.get("asociaciones"),
                },
            )
        return {
            "status": "success",
            "message": resultado["message"],
            "id_investigador": resultado["id_investigador"],
            "nombre": resultado["nombre"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el investigador: {str(e)}")


@router.get("/api/estudiantes")
async def obtener_estudiantes(service: EstudianteService = DepEst):
    try:
        return {"status": "success", "data": service.listar()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener estudiantes: {str(e)}")


@router.get("/api/estudiantes/{id_estudiante}")
async def obtener_estudiante_por_id(id_estudiante: str, service: EstudianteService = DepEst):
    try:
        estudiante = service.obtener(id_estudiante)
        if not estudiante:
            raise HTTPException(status_code=404, detail=f"No se encontro el estudiante con ID: {id_estudiante}")
        return {"status": "success", "data": estudiante}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el estudiante: {str(e)}")


@router.post("/api/estudiantes")
async def crear_estudiante(
    nombre_estudiante: str = Body(..., embed=True, description="Nombre del estudiante"),
    service: EstudianteService = DepEst,
):
    try:
        resultado = service.crear(nombre_estudiante)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al crear el estudiante"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el estudiante: {str(e)}")


@router.patch("/api/estudiantes/{id_estudiante}")
async def actualizar_estudiante(
    id_estudiante: str,
    nombre_estudiante: Optional[str] = Body(None, embed=True, description="Nombre del estudiante"),
    service: EstudianteService = DepEst,
):
    try:
        datos_actualizar = {}
        if nombre_estudiante is not None:
            datos_actualizar["nombre_estudiante"] = nombre_estudiante
        resultado = service.actualizar(id_estudiante, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al actualizar el estudiante"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el estudiante: {str(e)}")


@router.delete("/api/estudiantes/{id_estudiante}")
async def eliminar_estudiante(id_estudiante: str, service: EstudianteService = DepEst):
    try:
        resultado = service.eliminar(id_estudiante)
        if not resultado["success"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get("error", "Error al eliminar el estudiante"),
                    "asociaciones": resultado.get("asociaciones"),
                },
            )
        return {
            "status": "success",
            "message": resultado["message"],
            "id_estudiante": resultado["id_estudiante"],
            "nombre_estudiante": resultado["nombre_estudiante"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el estudiante: {str(e)}")
