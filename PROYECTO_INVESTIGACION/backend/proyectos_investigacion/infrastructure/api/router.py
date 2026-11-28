"""Driving adapter (adaptador de manejo) HTTP del slice proyectos_investigacion. Conexión: HTTP <-> servicio."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Body, Depends, File, HTTPException, UploadFile
from backend.bootstrap.controlador import get_proyecto_investigacion_service
from backend.proyectos_investigacion.application.service import ProyectoInvestigacionService

router = APIRouter(tags=["Proyectos de investigación"]) #Crea el grupo de rutas para el slice de proyectos de investigación
Dep = Depends(get_proyecto_investigacion_service) #Inyección de dependencias: obtiene el servicio de proyectos de investigación desde el contenedor de dependencias

@router.get("/api/proyectos-investigacion")
async def obtener_proyectos_investigacion(service: ProyectoInvestigacionService = Dep):
    try:
        return {"status": "success", "data": service.listar()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener proyectos de investigacion: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}")
async def obtener_proyecto_investigacion_por_id(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        proyecto = service.obtener_detalle(id_proyecto)
        if not proyecto:
            raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")
        return {"status": "success", "data": proyecto}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el proyecto: {str(e)}")


@router.post("/api/proyectos-investigacion")
async def crear_proyecto_investigacion(
    nombre_proyecto: str = Body(..., embed=True),
    estado: str = Body("VIGENTE", embed=True),
    codigo: str = Body(..., embed=True),
    fecha_inicio: str = Body(..., embed=True),
    fecha_finalizacion: str = Body(..., embed=True),
    convocatoria: Optional[str] = Body(None, embed=True),
    fecha_aprob_cierre_comite: Optional[str] = Body(None, embed=True),
    num_acta_cierre: Optional[str] = Body(None, embed=True),
    investigador_principal_id: Optional[str] = Body(None, embed=True),
    valor_total: Optional[float] = Body(None, embed=True),
    resumen: Optional[str] = Body(None, embed=True),
    problema_investigacion: Optional[str] = Body(None, embed=True),
    pregunta_problema: Optional[str] = Body(None, embed=True),
    objetivo_general: Optional[str] = Body(None, embed=True),
    tipo_proyecto_id: Optional[str] = Body(None, embed=True),
    subtipo_proyecto_id: Optional[str] = Body(None, embed=True),
    tipo_proyecto: Optional[str] = Body(None, embed=True, description="Nombre del tipo (Proyecto Interno/Externo) si no se envía el ID"),
    subtipo_proyecto: Optional[str] = Body(None, embed=True, description="Nombre del subtipo (Recursos en Especie/Dinero) si no se envía el ID"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        datos = {
            "nombre_proyecto": nombre_proyecto,
            "estado": estado,
            "codigo": codigo,
            "fecha_inicio": fecha_inicio,
            "fecha_finalizacion": fecha_finalizacion,
            "convocatoria": convocatoria,
            "fecha_aprob_cierre_comite": fecha_aprob_cierre_comite,
            "num_acta_cierre": num_acta_cierre,
            "investigador_principal_id": investigador_principal_id,
            "valor_total": valor_total,
            "resumen": resumen,
            "problema_investigacion": problema_investigacion,
            "pregunta_problema": pregunta_problema,
            "objetivo_general": objetivo_general,
            "tipo_proyecto_id": tipo_proyecto_id,
            "subtipo_proyecto_id": subtipo_proyecto_id,
            "tipo_proyecto": tipo_proyecto,
            "subtipo_proyecto": subtipo_proyecto,
        }
        resultado = service.crear(datos)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al crear el proyecto"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el proyecto de investigacion: {str(e)}")


@router.patch("/api/proyectos-investigacion/{id_proyecto}")
async def actualizar_proyecto_investigacion(
    id_proyecto: str,
    nombre_proyecto: Optional[str] = Body(None, embed=True),
    estado: Optional[str] = Body(None, embed=True),
    codigo: Optional[str] = Body(None, embed=True),
    fecha_inicio: Optional[str] = Body(None, embed=True),
    fecha_finalizacion: Optional[str] = Body(None, embed=True),
    convocatoria: Optional[str] = Body(None, embed=True),
    fecha_aprob_cierre_comite: Optional[str] = Body(None, embed=True),
    num_acta_cierre: Optional[str] = Body(None, embed=True),
    investigador_principal_id: Optional[str] = Body(None, embed=True),
    valor_total: Optional[float] = Body(None, embed=True),
    resumen: Optional[str] = Body(None, embed=True),
    problema_investigacion: Optional[str] = Body(None, embed=True),
    pregunta_problema: Optional[str] = Body(None, embed=True),
    objetivo_general: Optional[str] = Body(None, embed=True),
    tipo_proyecto_id: Optional[str] = Body(None, embed=True),
    subtipo_proyecto_id: Optional[str] = Body(None, embed=True),
    tipo_proyecto: Optional[str] = Body(None, embed=True),
    subtipo_proyecto: Optional[str] = Body(None, embed=True),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        datos_actualizar = {}
        if nombre_proyecto is not None:
            datos_actualizar["nombre_proyecto"] = nombre_proyecto
        if estado is not None:
            datos_actualizar["estado"] = estado
        if codigo is not None:
            datos_actualizar["codigo"] = codigo
        if fecha_inicio is not None:
            datos_actualizar["fecha_inicio"] = fecha_inicio
        if fecha_finalizacion is not None:
            datos_actualizar["fecha_finalizacion"] = fecha_finalizacion
        if convocatoria is not None:
            datos_actualizar["convocatoria"] = convocatoria
        if fecha_aprob_cierre_comite is not None:
            datos_actualizar["fecha_aprob_cierre_comite"] = fecha_aprob_cierre_comite
        if num_acta_cierre is not None:
            datos_actualizar["num_acta_cierre"] = num_acta_cierre
        if investigador_principal_id is not None:
            datos_actualizar["investigador_principal_id"] = investigador_principal_id
        if valor_total is not None:
            datos_actualizar["valor_total"] = valor_total
        if resumen is not None:
            datos_actualizar["resumen"] = resumen
        if problema_investigacion is not None:
            datos_actualizar["problema_investigacion"] = problema_investigacion
        if pregunta_problema is not None:
            datos_actualizar["pregunta_problema"] = pregunta_problema
        if objetivo_general is not None:
            datos_actualizar["objetivo_general"] = objetivo_general
        if tipo_proyecto_id is not None:
            datos_actualizar["tipo_proyecto_id"] = tipo_proyecto_id
        if subtipo_proyecto_id is not None:
            datos_actualizar["subtipo_proyecto_id"] = subtipo_proyecto_id
        if tipo_proyecto is not None:
            datos_actualizar["tipo_proyecto"] = tipo_proyecto
        if subtipo_proyecto is not None:
            datos_actualizar["subtipo_proyecto"] = subtipo_proyecto
        resultado = service.actualizar(id_proyecto, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al actualizar el proyecto"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el proyecto de investigacion: {str(e)}")


@router.post("/api/proyectos-investigacion/extraer-pdf")
async def extraer_proyecto_desde_pdf(
    archivo: UploadFile = File(...), service: ProyectoInvestigacionService = Dep
):
    """Pre-carga de datos del proyecto desde un PDF (no guarda en BD)."""
    try:
        if not archivo.filename or not archivo.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Debe subir un archivo PDF (.pdf)")
        pdf_bytes = await archivo.read()
        if not pdf_bytes or len(pdf_bytes) < 100:
            raise HTTPException(status_code=400, detail="El archivo PDF está vacío o no se pudo leer")
        return {"status": "success", "data": service.extraer_desde_pdf(pdf_bytes)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al procesar el PDF: {str(e)}")


@router.delete("/api/proyectos-investigacion/{id_proyecto}")
async def eliminar_proyecto_investigacion(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        resultado = service.eliminar(id_proyecto)
        if not resultado["success"]:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get("error", "Error al eliminar el proyecto"),
                    "asociaciones": resultado.get("asociaciones"),
                },
            )
        return {
            "status": "success",
            "message": resultado["message"],
            "id_proyecto_investigacion": resultado["id_proyecto_investigacion"],
            "nombre_proyecto": resultado["nombre_proyecto"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el proyecto de investigacion: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/semilleros")
async def obtener_semilleros_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.semilleros(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener semilleros: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/semilleros")
async def asociar_semilleros_proyecto(
    id_proyecto: str,
    semillero_ids: List[str] = Body(..., embed=True, description="Lista de IDs de semilleros"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_semilleros(id_proyecto, semillero_ids)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar semilleros"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar semilleros: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/coinvestigadores")
async def obtener_coinvestigadores_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.coinvestigadores(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener coinvestigadores: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/coinvestigadores")
async def asociar_coinvestigadores_proyecto(
    id_proyecto: str,
    investigador_ids: List[str] = Body(..., embed=True, description="Lista de IDs de investigadores"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_coinvestigadores(id_proyecto, investigador_ids)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar coinvestigadores"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar coinvestigadores: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/estudiantes")
async def obtener_estudiantes_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.estudiantes(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener estudiantes: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/estudiantes")
async def asociar_estudiantes_proyecto(
    id_proyecto: str,
    estudiante_ids: List[str] = Body(..., embed=True, description="Lista de IDs de estudiantes"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_estudiantes(id_proyecto, estudiante_ids)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar estudiantes"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar estudiantes: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/grupos")
async def obtener_grupos_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.grupos(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener grupos: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/grupos")
async def asociar_grupos_proyecto(
    id_proyecto: str,
    grupo_ids: List[int] = Body(..., embed=True, description="Lista de IDs de grupos"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_grupos(id_proyecto, grupo_ids)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar grupos"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar grupos: {str(e)}")


@router.get("/api/ods")
async def obtener_catalogo_ods(service: ProyectoInvestigacionService = Dep):
    """Catálogo completo de Objetivos de Desarrollo Sostenible (para el selector del frontend)."""
    try:
        return {"status": "success", "data": service.catalogo_ods()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el catalogo de ODS: {str(e)}")


@router.get("/api/lineas-investigacion")
async def obtener_catalogo_lineas_investigacion(service: ProyectoInvestigacionService = Dep):
    """Catálogo completo de líneas de investigación (para el selector del frontend)."""
    try:
        return {"status": "success", "data": service.catalogo_lineas()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el catalogo de lineas de investigacion: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/ods")
async def obtener_ods_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.ods(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener ODS: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/ods")
async def asociar_ods_proyecto(
    id_proyecto: str,
    ods_nombres: List[str] = Body(..., embed=True, description="Lista de nombres de ODS (acepta '2 - Hambre Cero' o 'Hambre Cero')"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_ods(id_proyecto, ods_nombres)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar ODS"))
        return {
            "status": "success",
            "message": resultado["message"],
            "total": resultado["total"],
            "no_encontrados": resultado.get("no_encontrados", []),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar ODS: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/lineas-investigacion")
async def obtener_lineas_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.lineas(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener lineas de investigacion: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/lineas-investigacion")
async def asociar_lineas_proyecto(
    id_proyecto: str,
    lineas_nombres: List[str] = Body(..., embed=True, description="Lista de nombres de lineas de investigacion"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_lineas(id_proyecto, lineas_nombres)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar lineas de investigacion"))
        return {
            "status": "success",
            "message": resultado["message"],
            "total": resultado["total"],
            "no_encontradas": resultado.get("no_encontradas", []),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar lineas de investigacion: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/financiadores")
async def obtener_financiadores_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.financiadores(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener financiadores: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/financiadores")
async def asociar_financiadores_proyecto(
    id_proyecto: str,
    financiadores: List[Dict[str, Any]] = Body(
        ..., embed=True,
        description="Lista de {nombre, dinero, especie, monto_total}; si el financiador no existe se registra",
    ),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_financiadores(id_proyecto, financiadores)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar financiadores"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar financiadores: {str(e)}")


@router.get("/api/financiadores")
async def obtener_catalogo_financiadores(service: ProyectoInvestigacionService = Dep):
    """Catálogo maestro de financiadores (para autocompletado y evitar duplicados)."""
    try:
        return {"status": "success", "data": service.catalogo_financiadores()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener financiadores: {str(e)}")


@router.post("/api/financiadores")
async def crear_financiador(
    nombre_financiador: str = Body(..., embed=True),
    service: ProyectoInvestigacionService = Dep,
):
    """Registra un financiador nuevo; si ya existe (aunque venga con otras
    mayúsculas o sin espacios), devuelve el existente en vez de duplicarlo."""
    try:
        resultado = service.crear_financiador(nombre_financiador)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al crear el financiador"))
        return {
            "status": "success",
            "message": resultado["message"],
            "creado": resultado["creado"],
            "data": resultado["data"],
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el financiador: {str(e)}")


@router.get("/api/tipos-impacto")
async def obtener_catalogo_tipos_impacto(service: ProyectoInvestigacionService = Dep):
    """Catálogo maestro de tipos de impacto (sección 13; comparación normalizada)."""
    try:
        return {"status": "success", "data": service.catalogo_tipos_impacto()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el catalogo de tipos de impacto: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/impactos")
async def obtener_impactos_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    """Impactos del proyecto con su tipo, plazo y justificación (sección 13)."""
    try:
        return {"status": "success", "data": service.impactos(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener impactos: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/impactos")
async def asociar_impactos_proyecto(
    id_proyecto: str,
    impactos: List[Dict[str, Any]] = Body(
        ..., embed=True,
        description=(
            "Lista de {tipo_impacto, tipo_plazo ('Corto Plazo'|'Mediano Plazo'|'Largo Plazo'), "
            "justificacion}; el tipo se compara con TIPOS_IMPACTO y si no existe se registra"
        ),
    ),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_impactos(id_proyecto, impactos)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar impactos"))
        return {
            "status": "success",
            "message": resultado["message"],
            "total": resultado["total"],
            "tipos_nuevos": resultado.get("tipos_nuevos", []),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar impactos: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/proyectos-curriculares")
async def obtener_proyectos_curriculares_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.proyectos_curriculares(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener proyectos curriculares: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/proyectos-curriculares")
async def asociar_proyectos_curriculares_proyecto(
    id_proyecto: str,
    proyecto_curricular_ids: List[int] = Body(..., embed=True, description="Lista de IDs de proyectos curriculares"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.asociar_proyectos_curriculares(id_proyecto, proyecto_curricular_ids)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al asociar proyectos curriculares"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar proyectos curriculares: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/informes")
async def obtener_informes_proyecto(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.informes_por_proyecto(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener informes: {str(e)}")


@router.patch("/api/informes/{id_informe}")
async def actualizar_informe_parcial(
    id_informe: str,
    nombre_informe: Optional[str] = Body(None, embed=True),
    fecha_solicitud: Optional[str] = Body(None, embed=True),
    estado: Optional[str] = Body(None, embed=True),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        datos_actualizar = {}
        if nombre_informe is not None:
            datos_actualizar["nombre_informe"] = nombre_informe
        if fecha_solicitud is not None:
            datos_actualizar["fecha_solicitud"] = fecha_solicitud
        if estado is not None:
            datos_actualizar["estado"] = estado
        resultado = service.actualizar_informe(id_informe, datos_actualizar)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al actualizar el informe"))
        return {"status": "success", "message": resultado["message"], "data": resultado["data"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el informe: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/productos-esperados")
async def obtener_productos_esperados(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.productos_esperados(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener productos esperados: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/productos-esperados")
async def guardar_productos_esperados(
    id_proyecto: str,
    productos: List[Dict[str, Any]] = Body(..., embed=True, description="Lista de productos esperados"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.guardar_productos_esperados(id_proyecto, productos)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al guardar productos esperados"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al guardar productos esperados: {str(e)}")


@router.get("/api/proyectos-investigacion/{id_proyecto}/productos-entregados")
async def obtener_productos_entregados(
    id_proyecto: str, service: ProyectoInvestigacionService = Dep
):
    try:
        return {"status": "success", "data": service.productos_entregados(id_proyecto)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener productos entregados: {str(e)}")


@router.put("/api/proyectos-investigacion/{id_proyecto}/productos-entregados")
async def guardar_productos_entregados(
    id_proyecto: str,
    productos: List[Dict[str, Any]] = Body(..., embed=True, description="Lista de productos entregados"),
    service: ProyectoInvestigacionService = Dep,
):
    try:
        resultado = service.guardar_productos_entregados(id_proyecto, productos)
        if not resultado["success"]:
            raise HTTPException(status_code=400, detail=resultado.get("error", "Error al guardar productos entregados"))
        return {"status": "success", "message": resultado["message"], "total": resultado["total"]}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al guardar productos entregados: {str(e)}")
