from fastapi import FastAPI, Body, Query, HTTPException, Request, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from typing import Optional, List, Dict, Any
import pandas as pd
from datetime import datetime
import os

# Importar los módulos existentes
from modules import clasificador_issn
from modules import cuadro_maestro
from modules import productividad

# Crear la aplicación FastAPI
app = FastAPI(
    title="API del Proyecto de Investigación",
    description="API para la gestión de productividad, cuadro maestro y clasificación de revistas científicas",
    version="1.0.0",
    docs_url="/docs",  # Documentación Swagger UI
    redoc_url="/redoc"  # Documentación ReDoc
)

# --- Configuración CORS ---
# Permite que React (u otros frontends) puedan comunicarse con esta API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, específica los orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== ENDPOINTS DE PRUEBA ====================

@app.get("/")
async def root():
    """Endpoint raíz para verificar que la API está funcionando"""
    return {
        "mensaje": "API del Proyecto de Investigación funcionando correctamente",
        "version": "1.0.0",
        "endpoints_disponibles": {
            "productividad": "/api/productividad/consultar",
            "grafico_pastel_productividad": "/api/productividad/grafico-pastel (POST)",
            "grafico_barras_productividad": "/api/productividad/grafico-barras (POST)",
            "cuadro_maestro": "/api/cuadro-maestro",
            "cuadro_maestro_grupo": "/api/cuadro-maestro/grupo/{id_grupo}",
            "cuadro_maestro_proyecto": "/api/cuadro-maestro/proyecto",
            "cuadro_maestro_proyecto_con_fechas": "/api/cuadro-maestro/proyecto/fechas (POST)",
            "exportar_cuadro_maestro_proyecto_con_fechas": "/api/cuadro-maestro/proyecto/fechas/exportar",
            "exportar_cuadro_maestro_proyecto": "/api/cuadro-maestro/proyecto/exportar",
            "clasificador_issn": "/api/clasificador-issn/{issn}",
            "grupos": "/api/grupos",
            "proyectos": "/api/proyectos",
            "actualizar_grupo": "/api/grupos/{id_grupo} (PATCH)"
        }
    }

@app.get("/health")
async def health_check():
    """Endpoint para verificar el estado de la API y conexión a BD"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

# ==================== ENDPOINTS DEL CLASIFICADOR ISSN ====================

@app.get("/api/clasificador-issn/{issn}")
async def obtener_info_issn(issn: str):
    """
    Obtiene toda la información de una revista a partir de su ISSN
    
    - **issn**: Número ISSN de la revista (formato: 0123-4567 o 01234567)
    
    Retorna: nombre, tipo (Nacional/Internacional), clasificación, vigencia
    """
    try:
        # Validar formato básico del ISSN
        issn_limpio = issn.replace('-', '').replace(' ', '').strip()
        if len(issn_limpio) != 8:
            raise HTTPException(
                status_code=400, 
                detail=f"ISSN inválido: debe tener 8 caracteres. Recibido: {issn}"
            )
        
        # Obtener información usando el módulo existente
        info = clasificador_issn.obtener_info_por_issn(issn)
        
        if not info:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró información para el ISSN: {issn}"
            )
        
        return {
            "status": "success",
            "data": info
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al consultar el ISSN: {str(e)}"
        )


@app.get("/api/clasificador-issn/{issn}/clasificacion")
async def obtener_clasificacion_issn(issn: str):
    """
    Obtiene SOLO la clasificación de una revista a partir de su ISSN
    
    - **issn**: Número ISSN de la revista
    
    Retorna: clasificación (A1, A2, B, C, etc.)
    """
    try:
        clasificacion = clasificador_issn.obtener_clasificacion_por_issn(issn)
        
        if not clasificacion:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró clasificación para el ISSN: {issn}"
            )
        
        return {
            "status": "success",
            "issn": issn,
            "clasificacion": clasificacion
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al consultar la clasificación: {str(e)}"
        )


@app.get("/api/clasificador-issn/{issn}/nombre")
async def obtener_nombre_issn(issn: str):
    """
    Obtiene SOLO el nombre de una revista a partir de su ISSN
    
    - **issn**: Número ISSN de la revista
    """
    try:
        nombre = clasificador_issn.obtener_nombre_por_issn(issn)
        
        if not nombre:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró nombre para el ISSN: {issn}"
            )
        
        return {
            "status": "success",
            "issn": issn,
            "nombre": nombre
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al consultar el nombre: {str(e)}"
        )


@app.post("/api/clasificador-issn/clasificar-articulo")
async def clasificar_articulo(
    issn: str = Body(..., description="ISSN de la revista"),
    nombre_revista: Optional[str] = Body(None, description="Nombre de la revista (búsqueda secundaria)")
):
    """
    Clasifica un artículo por ISSN y opcionalmente por nombre
    
    - **issn**: ISSN de la revista donde se publicó el artículo
    - **nombre_revista**: (opcional) Nombre de la revista para búsqueda aproximada
    """
    try:
        resultado = clasificador_issn.clasificar_articulo(issn, nombre_revista)
        
        return {
            "status": "success",
            "data": resultado
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al clasificar el artículo: {str(e)}"
        )


# ==================== ENDPOINTS DEL CUADRO MAESTRO ====================

@app.post("/api/cuadro-maestro/proyecto")
async def obtener_cuadro_maestro_por_proyecto(
    id_proyecto: int = Body(..., embed=True, description="ID del proyecto curricular")
):
    """
    Obtiene el cuadro maestro para un proyecto curricular específico con todos sus grupos
    
    - **id_proyecto**: ID del proyecto curricular
    
    Retorna:
    - id_proyecto
    - nombre_proyecto
    - total_grupos
    - grupos: lista de grupos con sus indicadores
    - totales: sumatorias del proyecto
    """
    try:
        from modules import cuadro_maestro as cm_mod
        datos = cm_mod.obtener_cuadro_maestro_por_proyecto(id_proyecto)
        
        if not datos:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró el proyecto con ID: {id_proyecto}"
            )
        
        return {
            "status": "success",
            "data": datos
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener el cuadro maestro del proyecto: {str(e)}"
        )

@app.post("/api/cuadro-maestro/proyecto/exportar")
async def exportar_cuadro_maestro_proyecto_excel(
    id_proyecto: int = Body(..., description="ID del proyecto curricular"),
    ruta: str = Body(..., description="Ruta de la carpeta donde se guardará"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión")
):
    """
    Exporta el cuadro maestro de un proyecto específico a un archivo Excel
    Incluye todos los grupos del proyecto con sus indicadores
    
    - **id_proyecto**: ID del proyecto curricular
    - **ruta**: Carpeta de destino
    - **nombre_excel**: Nombre del archivo sin extensión
    """
    try:
        from modules import cuadro_maestro as cm_mod
        
        # Limpiar y preparar el nombre del archivo
        if not nombre_excel.endswith('.xlsx'):
            nombre_excel += '.xlsx'
        
        # Construir la ruta completa
        ruta_destino = os.path.join(ruta, nombre_excel)
        
        # Asegurar que el directorio existe
        os.makedirs(ruta, exist_ok=True)
        
        # Exportar
        exito = cm_mod.exportar_cuadro_maestro_proyecto_a_excel(id_proyecto, ruta_destino)
        
        if exito:
            return {
                "status": "success",
                "message": "Cuadro maestro del proyecto exportado exitosamente",
                "ruta_archivo": ruta_destino,
                "nombre_archivo": nombre_excel
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Error al exportar el cuadro maestro del proyecto a Excel"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al exportar: {str(e)}"
        )
    

@app.get("/api/cuadro-maestro")
async def obtener_cuadro_maestro():
    """
    Obtiene el cuadro maestro completo con todos los grupos de investigación
    
    Retorna para cada grupo:
    - nombre_grupo
    - cod_minciencias
    - clasificacion
    - artículos nacionales e internacionales
    - libros y capítulos
    - software
    - total de productos
    """
    try:
        cm = cuadro_maestro.CuadroMaestro()
        datos = cm.obtener_cuadro_maestro()
        
        if not datos:
            return {
                "status": "success",
                "data": [],
                "message": "No se encontraron datos de grupos de investigación"
            }
        
        return {
            "status": "success",
            "total_grupos": len(datos),
            "data": datos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener el cuadro maestro: {str(e)}"
        )


@app.get("/api/cuadro-maestro/grupo/{id_grupo}")
async def obtener_cuadro_maestro_por_grupo(id_grupo: int):
    """
    Obtiene el cuadro maestro para un grupo específico
    
    - **id_grupo**: ID del grupo de investigación
    """
    try:
        cm = cuadro_maestro.CuadroMaestro()
        datos = cm.obtener_cuadro_maestro_grupo(id_grupo)
        
        if not datos:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró el grupo con ID: {id_grupo}"
            )
        
        return {
            "status": "success",
            "data": datos
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener el cuadro maestro del grupo: {str(e)}"
        )


@app.post("/api/cuadro-maestro/exportar/excel")
async def exportar_cuadro_maestro_excel(
        ruta: str = Body(..., description="Ruta de la carpeta donde se guardará"),
        nombre_excel: str = Body(..., description="Nombre del archivo sin extensión")
    ):
    """
     Exporta el cuadro maestro a una ubicación y nombre definidos por el front-end
    """
    try:
        # Limpiar y preparar el nombre del archivo
        if not nombre_excel.endswith('.xlsx'):
            nombre_excel += '.xlsx'
            
        # Construir la ruta completa
        ruta_destino = os.path.join(ruta, nombre_excel)
        
        # Asegurar que el directorio existe (si la ruta no existe, la crea)
        os.makedirs(ruta, exist_ok=True)
        
        # Lógica de exportación
        cm = cuadro_maestro.CuadroMaestro()
        exito = cm.exportar_a_excel(ruta_destino)
        
        if exito:
            return {
                "status": "success",
                "message": "Archivo exportado correctamente",
                "ruta_final": ruta_destino
            }
        else:
            raise HTTPException(status_code=500, detail="Error al generar el Excel")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al exportar: {str(e)}")
    
    
@app.get("/api/proyectos-con-grupos")
async def obtener_proyectos_con_grupos():
    """
    Obtiene la lista de proyectos curriculares con el total de grupos asociados a cada uno
    
    Retorna para cada proyecto:
    - id_proyecto
    - nombre_proyecto
    - total_grupos
    """
    try:
        from modules import cuadro_maestro as cm_mod
        proyectos = cm_mod.obtener_proyectos_con_total_grupos()
        
        if not proyectos:
            return {
                "status": "success",
                "data": [],
                "message": "No se encontraron proyectos"
            }
        
        return {
            "status": "success",
            "total": len(proyectos),
            "data": proyectos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener proyectos con grupos: {str(e)}"
        )


# ==================== ENDPOINTS DE PRODUCTIVIDAD ====================

@app.post("/api/productividad/consultar")
async def consultar_productividad(
    # Filtros de grupo/proyecto
    nombre_grupo: Optional[str] = Body(None, description="Nombre del grupo de investigación"),
    proyecto: Optional[str] = Body(None, description="Nombre del proyecto curricular"),
    
    # Filtros de producto
    tipo_producto: Optional[str] = Body(
        None, 
        description="Tipo de producto (ARTICULOS, LIBROS, CAPITULOS_LIBROS, SOFTWARE, PROTOTIPOS, TRABAJOS_DIRIGIDOS, EVENTOS_CIENTIFICOS)"
    ),
    nombre_producto: Optional[str] = Body(None, description="Palabra clave en el nombre/título del producto"),
    
    # Filtros de fecha
    anio: Optional[int] = Body(None, description="Año específico"),
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango"),
    
    # Filtros específicos de artículos
    clasificacion: Optional[str] = Body(None, description="Clasificación de la revista (A1, A2, B, C, RINI, RNNI)"),
    issn: Optional[str] = Body(None, description="ISSN de la revista (para artículos)")
):
    """
    Consulta productos de investigación con múltiples filtros
    
    **Filtros disponibles:**
    - Por grupo: `nombre_grupo`
    - Por proyecto: `proyecto`
    - Por producto: `tipo_producto`, `nombre_producto`
    - Por año: `anio`, `anio_inicio`, `anio_fin`
    - Por artículo: `clasificacion`, `issn`
    """
    try:
        # Construir diccionario de filtros
        filtros = {}

        if proyecto:
                    filtros['proyecto'] = proyecto
        if nombre_grupo:
            filtros['nombre_grupo'] = nombre_grupo
        if tipo_producto:
            filtros['tipo_producto'] = tipo_producto
        if nombre_producto:
            filtros['nombre_producto'] = nombre_producto
        if anio:
            filtros['anio'] = anio
        if anio_inicio:
            filtros['anio_inicio'] = anio_inicio
        if anio_fin:
            filtros['anio_fin'] = anio_fin
        if clasificacion:
            filtros['clasificacion'] = clasificacion
        if issn:
            filtros['issn'] = issn
        
        # Realizar la consulta
        resultados = productividad.consultar_productividad(filtros)
        
        if not resultados:
            return {
                "status": "success",
                "data": None,
                "message": "No se encontraron resultados con los filtros aplicados"
            }
        
        return {
            "status": "success",
            "data": resultados
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al consultar productividad: {str(e)}"
        )

@app.post("/api/productividad/exportar")
async def exportar_productividad_excel(
    filtros: Dict[str, Any],  # Recibe los mismos filtros que en consultar_productividad
    ruta: str = Body(..., description="Ruta de la carpeta destino"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión")
):
    """
    Exporta los resultados de productividad a un archivo Excel
    En el body de la petición, enviar los mismos filtros que se usarían en /api/productividad/consultar, además de la ruta y nombre del archivo para guardar el Excel generado.
    """
    try:
        # Realizar la consulta con los filtros
        resultados = productividad.consultar_productividad(filtros)
        
        if not resultados or not resultados.get('datos'):
            raise HTTPException(
                status_code=404,
                detail="No hay datos para exportar con los filtros proporcionados"
            )
        
         # Preparar el nombre y ruta del archivo
        if not nombre_excel.endswith('.xlsx'):
            nombre_excel += '.xlsx'

        ruta_destino = os.path.join(ruta, nombre_excel)

        # Asegurar que existe el directorio
        os.makedirs(ruta, exist_ok=True)
        
        # Exportar
        prod = productividad.Productividad()
        exito = prod.exportar_a_excel(resultados, ruta_destino)
        
        if exito:
            return {
                "status": "success",
                "message": "Productividad exportada exitosamente",
                "ruta_archivo": ruta_destino,
                "nombre_archivo": nombre_excel
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Error al exportar los resultados a Excel"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al exportar: {str(e)}"
        )


@app.post("/api/productividad/grafico-pastel")
async def obtener_grafico_pastel_por_tipo(
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango")
):
    """
    Obtiene los datos para el gráfico de pastel: total de productos por tipo de producto
    
    Retorna:
    - tipos_producto: lista con tipo, total, color e icono
    - total_general: suma total de productos
    """
    try:
        from modules import productividad as prod_mod
        
        datos = prod_mod.obtener_datos_grafico_pastel_por_tipo_producto(anio_inicio, anio_fin)
        
        if not datos:
            return {
                "status": "success",
                "data": {
                    "tipos_producto": [],
                    "total_general": 0
                },
                "message": "No se encontraron datos"
            }
        
        return {
            "status": "success",
            "data": datos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener datos del gráfico de pastel: {str(e)}"
        )


@app.post("/api/productividad/grafico-barras")
async def obtener_grafico_barras_por_proyectos(
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango")
):
    """
    Obtiene los datos para el gráfico de barras agrupado:
    por cada proyecto curricular, muestra barras para cada tipo de producto
    
    Retorna:
    - proyectos: lista de nombres de proyectos
    - tipos_producto: lista de tipos de producto
    - datos: array con los valores por proyecto y tipo
    """
    try:
        from modules import productividad as prod_mod
        
        datos = prod_mod.obtener_datos_grafico_barras_por_proyectos_y_tipo(anio_inicio, anio_fin)
        
        if not datos:
            return {
                "status": "success",
                "data": {
                    "proyectos": [],
                    "tipos_producto": [],
                    "datos": []
                },
                "message": "No se encontraron datos"
            }
        
        return {
            "status": "success",
            "data": datos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener datos del gráfico de barras: {str(e)}"
        )

# ==================== ENDPOINTS DE DATOS AUXILIARES ====================

@app.get("/api/grupos")
async def obtener_lista_grupos():
    """
    Obtiene la lista completa de grupos de investigación
    Útil para poblar dropdowns en el frontend
    """
    try:
        prod = productividad.Productividad()
        grupos = prod.consultar_grupos()
        
        return {
            "status": "success",
            "total": len(grupos),
            "data": grupos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener la lista de grupos: {str(e)}"
        )


@app.get("/api/proyectos")
async def obtener_lista_proyectos():
    """
    Obtiene la lista completa de proyectos curriculares
    Útil para poblar dropdowns en el frontend
    """
    try:
        from modules import proyecto as proyecto_mod
        proyectos = proyecto_mod.obtener_proyectos()
        
        return {
            "status": "success",
            "total": len(proyectos),
            "data": proyectos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener la lista de proyectos: {str(e)}"
        )


@app.get("/api/proyectos/{id_proyecto}")
async def obtener_proyecto_por_id(id_proyecto: int):
    """
    Obtiene un proyecto curricular por ID
    """
    try:
        from modules import proyecto as proyecto_mod
        datos = proyecto_mod.obtener_proyecto_por_id(id_proyecto)

        if not datos:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontro el proyecto curricular con ID: {id_proyecto}"
            )

        return {
            "status": "success",
            "data": datos
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener el proyecto curricular: {str(e)}"
        )


@app.post("/api/proyectos")
async def crear_proyecto_curricular(
    nombre_proyecto: str = Body(..., embed=True, description="Nombre del proyecto curricular")
):
    """
    Crea un proyecto curricular
    """
    try:
        from modules import proyecto as proyecto_mod
        resultado = proyecto_mod.crear_proyecto(nombre_proyecto)

        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail=resultado.get('error', 'Error al crear el proyecto curricular')
            )

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al crear el proyecto curricular: {str(e)}"
        )


@app.patch("/api/proyectos/{id_proyecto}")
async def actualizar_proyecto_curricular(
    id_proyecto: int,
    nombre_proyecto: Optional[str] = Body(None, embed=True, description="Nombre del proyecto curricular")
):
    """
    Actualiza parcialmente un proyecto curricular
    """
    try:
        from modules import proyecto as proyecto_mod
        datos_actualizar = {}

        if nombre_proyecto is not None:
            datos_actualizar['nombre_proyecto'] = nombre_proyecto

        resultado = proyecto_mod.actualizar_proyecto(id_proyecto, datos_actualizar)

        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail=resultado.get('error', 'Error al actualizar el proyecto curricular')
            )

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al actualizar el proyecto curricular: {str(e)}"
        )


@app.delete("/api/proyectos/{id_proyecto}")
async def eliminar_proyecto_curricular(id_proyecto: int):
    """
    Elimina un proyecto curricular si no tiene grupos asociados
    """
    try:
        from modules import proyecto as proyecto_mod
        resultado = proyecto_mod.eliminar_proyecto(id_proyecto)

        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get('error', 'Error al eliminar el proyecto curricular'),
                    "asociaciones": resultado.get('asociaciones')
                }
            )

        return {
            "status": "success",
            "message": resultado['message'],
            "id_proyecto": resultado['id_proyecto'],
            "nombre_proyecto": resultado['nombre_proyecto']
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al eliminar el proyecto curricular: {str(e)}"
        )


UPLOADS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", "proyectos")
os.makedirs(UPLOADS_DIR, exist_ok=True)

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}

@app.post("/api/proyectos/{id_proyecto}/imagen")
async def subir_imagen_proyecto(id_proyecto: int, archivo: UploadFile = File(...)):
    ext = os.path.splitext(archivo.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Tipo de archivo no permitido. Use: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    from modules import proyecto as proyecto_mod
    proyecto = proyecto_mod.obtener_proyecto_por_id(id_proyecto)
    if not proyecto:
        raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")

    nombre_archivo = f"{id_proyecto}{ext}"
    ruta_completa = os.path.join(UPLOADS_DIR, nombre_archivo)

    contenido = await archivo.read()
    with open(ruta_completa, "wb") as f:
        f.write(contenido)

    resultado = proyecto_mod.subir_imagen(id_proyecto, nombre_archivo)
    if not resultado['success']:
        os.remove(ruta_completa)
        raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al guardar la imagen'))

    return {
        "status": "success",
        "message": "Imagen subida correctamente",
        "imagen": nombre_archivo
    }


@app.get("/api/proyectos/{id_proyecto}/imagen")
async def obtener_imagen_proyecto(id_proyecto: int):
    from modules import proyecto as proyecto_mod
    proyecto = proyecto_mod.obtener_proyecto_por_id(id_proyecto)
    if not proyecto:
        raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")

    imagen = proyecto.get('imagen')
    if not imagen:
        raise HTTPException(status_code=404, detail="El proyecto no tiene imagen")

    ruta_completa = os.path.join(UPLOADS_DIR, imagen)
    if not os.path.exists(ruta_completa):
        raise HTTPException(status_code=404, detail="Archivo de imagen no encontrado")

    ext = os.path.join(imagen)[1:].lower()
    mime_types = {
        "png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg",
        "gif": "image/gif", "webp": "image/webp"
    }

    return FileResponse(ruta_completa, media_type=mime_types.get(ext, "image/png"))


@app.delete("/api/proyectos/{id_proyecto}/imagen")
async def eliminar_imagen_proyecto(id_proyecto: int):
    from modules import proyecto as proyecto_mod
    proyecto = proyecto_mod.obtener_proyecto_por_id(id_proyecto)
    if not proyecto:
        raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")

    imagen = proyecto.get('imagen')
    if imagen:
        ruta_completa = os.path.join(UPLOADS_DIR, imagen)
        if os.path.exists(ruta_completa):
            os.remove(ruta_completa)

    resultado = proyecto_mod.eliminar_imagen(id_proyecto)
    if not resultado['success']:
        raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al eliminar la imagen'))

    return {"status": "success", "message": "Imagen eliminada correctamente"}


# ENDPOINTS DE INVESTIGADORES

@app.get("/api/investigadores")
async def obtener_investigadores():
    try:
        from modules import investigador as investigador_mod
        investigadores = investigador_mod.obtener_investigadores()
        return {"status": "success", "data": investigadores}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener investigadores: {str(e)}")


@app.get("/api/investigadores/{id_investigador}")
async def obtener_investigador_por_id(id_investigador: str):
    try:
        from modules import investigador as investigador_mod
        investigador = investigador_mod.obtener_investigador_por_id(id_investigador)
        if not investigador:
            raise HTTPException(status_code=404, detail=f"No se encontro el investigador con ID: {id_investigador}")
        return {"status": "success", "data": investigador}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el investigador: {str(e)}")


@app.post("/api/investigadores")
async def crear_investigador(
    nombre: str = Body(..., embed=True, description="Nombre del investigador"),
    link_cvlac: Optional[str] = Body(None, embed=True, description="Link a CVLAC")
):
    try:
        from modules import investigador as investigador_mod
        resultado = investigador_mod.crear_investigador(nombre, link_cvlac)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al crear el investigador'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el investigador: {str(e)}")


@app.patch("/api/investigadores/{id_investigador}")
async def actualizar_investigador(
    id_investigador: str,
    nombre: Optional[str] = Body(None, embed=True, description="Nombre del investigador"),
    link_cvlac: Optional[str] = Body(None, embed=True, description="Link a CVLAC")
):
    try:
        from modules import investigador as investigador_mod
        datos_actualizar = {}
        if nombre is not None:
            datos_actualizar['nombre'] = nombre
        if link_cvlac is not None:
            datos_actualizar['link_cvlac'] = link_cvlac

        resultado = investigador_mod.actualizar_investigador(id_investigador, datos_actualizar)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar el investigador'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el investigador: {str(e)}")


@app.delete("/api/investigadores/{id_investigador}")
async def eliminar_investigador(id_investigador: str):
    try:
        from modules import investigador as investigador_mod
        resultado = investigador_mod.eliminar_investigador(id_investigador)

        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get('error', 'Error al eliminar el investigador'),
                    "asociaciones": resultado.get('asociaciones')
                }
            )

        return {
            "status": "success",
            "message": resultado['message'],
            "id_investigador": resultado['id_investigador'],
            "nombre": resultado['nombre']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el investigador: {str(e)}")


# ENDPOINTS DE ESTUDIANTES

@app.get("/api/estudiantes")
async def obtener_estudiantes():
    try:
        from modules import estudiante as estudiante_mod
        estudiantes = estudiante_mod.obtener_estudiantes()
        return {"status": "success", "data": estudiantes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener estudiantes: {str(e)}")


@app.get("/api/estudiantes/{id_estudiante}")
async def obtener_estudiante_por_id(id_estudiante: str):
    try:
        from modules import estudiante as estudiante_mod
        estudiante = estudiante_mod.obtener_estudiante_por_id(id_estudiante)
        if not estudiante:
            raise HTTPException(status_code=404, detail=f"No se encontro el estudiante con ID: {id_estudiante}")
        return {"status": "success", "data": estudiante}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el estudiante: {str(e)}")


@app.post("/api/estudiantes")
async def crear_estudiante(
    nombre_estudiante: str = Body(..., embed=True, description="Nombre del estudiante")
):
    try:
        from modules import estudiante as estudiante_mod
        resultado = estudiante_mod.crear_estudiante(nombre_estudiante)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al crear el estudiante'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el estudiante: {str(e)}")


@app.patch("/api/estudiantes/{id_estudiante}")
async def actualizar_estudiante(
    id_estudiante: str,
    nombre_estudiante: Optional[str] = Body(None, embed=True, description="Nombre del estudiante")
):
    try:
        from modules import estudiante as estudiante_mod
        datos_actualizar = {}
        if nombre_estudiante is not None:
            datos_actualizar['nombre_estudiante'] = nombre_estudiante

        resultado = estudiante_mod.actualizar_estudiante(id_estudiante, datos_actualizar)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar el estudiante'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el estudiante: {str(e)}")


@app.delete("/api/estudiantes/{id_estudiante}")
async def eliminar_estudiante(id_estudiante: str):
    try:
        from modules import estudiante as estudiante_mod
        resultado = estudiante_mod.eliminar_estudiante(id_estudiante)

        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get('error', 'Error al eliminar el estudiante'),
                    "asociaciones": resultado.get('asociaciones')
                }
            )

        return {
            "status": "success",
            "message": resultado['message'],
            "id_estudiante": resultado['id_estudiante'],
            "nombre_estudiante": resultado['nombre_estudiante']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el estudiante: {str(e)}")


# ENDPOINTS DE SEMILLEROS

@app.get("/api/semilleros")
async def obtener_semilleros():
    try:
        from modules import semillero as semillero_mod
        semilleros = semillero_mod.obtener_semilleros()
        return {"status": "success", "data": semilleros}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener semilleros: {str(e)}")


@app.get("/api/semilleros/{id_semillero}")
async def obtener_semillero_por_id(id_semillero: str):
    try:
        from modules import semillero as semillero_mod
        semillero = semillero_mod.obtener_semillero_por_id(id_semillero)
        if not semillero:
            raise HTTPException(status_code=404, detail=f"No se encontro el semillero con ID: {id_semillero}")
        return {"status": "success", "data": semillero}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el semillero: {str(e)}")


@app.post("/api/semilleros")
async def crear_semillero(
    nombre_semillero: str = Body(..., embed=True, description="Nombre del semillero"),
    grupo_id: Optional[int] = Body(None, embed=True, description="ID del grupo de investigacion asociado")
):
    try:
        from modules import semillero as semillero_mod
        resultado = semillero_mod.crear_semillero(nombre_semillero, grupo_id)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al crear el semillero'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el semillero: {str(e)}")


@app.patch("/api/semilleros/{id_semillero}")
async def actualizar_semillero(
    id_semillero: str,
    nombre_semillero: Optional[str] = Body(None, embed=True, description="Nombre del semillero"),
    grupo_id: Optional[int] = Body(None, embed=True, description="ID del grupo de investigacion")
):
    try:
        from modules import semillero as semillero_mod
        datos_actualizar = {}
        if nombre_semillero is not None:
            datos_actualizar['nombre_semillero'] = nombre_semillero
        if grupo_id is not None:
            datos_actualizar['grupo_id'] = grupo_id

        resultado = semillero_mod.actualizar_semillero(id_semillero, datos_actualizar)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar el semillero'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el semillero: {str(e)}")


@app.delete("/api/semilleros/{id_semillero}")
async def eliminar_semillero(id_semillero: str):
    try:
        from modules import semillero as semillero_mod
        resultado = semillero_mod.eliminar_semillero(id_semillero)

        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get('error', 'Error al eliminar el semillero'),
                    "asociaciones": resultado.get('asociaciones')
                }
            )

        return {
            "status": "success",
            "message": resultado['message'],
            "id_semillero": resultado['id_semillero'],
            "nombre_semillero": resultado['nombre_semillero']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el semillero: {str(e)}")


# ENDPOINTS DE PROYECTOS DE INVESTIGACION

@app.get("/api/proyectos-investigacion")
async def obtener_proyectos_investigacion():
    try:
        from modules import proyecto_investigacion as pi_mod
        proyectos = pi_mod.obtener_proyectos_investigacion()
        return {"status": "success", "data": proyectos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener proyectos de investigacion: {str(e)}")


@app.get("/api/proyectos-investigacion/{id_proyecto}")
async def obtener_proyecto_investigacion_por_id(id_proyecto: str):
    try:
        from modules import proyecto_investigacion as pi_mod
        proyecto = pi_mod.obtener_proyecto_por_id(id_proyecto)
        if not proyecto:
            raise HTTPException(status_code=404, detail=f"No se encontro el proyecto con ID: {id_proyecto}")

        semilleros = pi_mod.obtener_semilleros(id_proyecto)
        coinvestigadores = pi_mod.obtener_coinvestigadores(id_proyecto)
        estudiantes = pi_mod.obtener_estudiantes(id_proyecto)
        grupos = pi_mod.obtener_grupos(id_proyecto)
        informes = pi_mod.obtener_informes_parciales(id_proyecto)

        from modules import productos_proyectos_investigacion as prod_mod
        productos_esperados = prod_mod.obtener_productos_esperados(id_proyecto)
        productos_entregados = prod_mod.obtener_productos_entregados(id_proyecto)

        from modules import novedades_proyectos_investigacion as nov_mod
        novedades = nov_mod.obtener_novedades_por_proyecto(id_proyecto)

        proyecto['semilleros'] = semilleros
        proyecto['coinvestigadores'] = coinvestigadores
        proyecto['estudiantes'] = estudiantes
        proyecto['grupos'] = grupos
        proyecto['informes_parciales'] = informes
        proyecto['productos_esperados'] = productos_esperados
        proyecto['productos_entregados'] = productos_entregados
        proyecto['novedades'] = novedades

        return {"status": "success", "data": proyecto}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el proyecto: {str(e)}")


@app.post("/api/proyectos-investigacion")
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
):
    try:
        from modules import proyecto_investigacion as pi_mod
        datos = {
            'nombre_proyecto': nombre_proyecto,
            'estado': estado,
            'codigo': codigo,
            'fecha_inicio': fecha_inicio,
            'fecha_finalizacion': fecha_finalizacion,
            'convocatoria': convocatoria,
            'fecha_aprob_cierre_comite': fecha_aprob_cierre_comite,
            'num_acta_cierre': num_acta_cierre,
            'investigador_principal_id': investigador_principal_id,
        }
        resultado = pi_mod.crear_proyecto_investigacion(datos)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al crear el proyecto'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el proyecto de investigacion: {str(e)}")


@app.patch("/api/proyectos-investigacion/{id_proyecto}")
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
):
    try:
        from modules import proyecto_investigacion as pi_mod
        datos_actualizar = {}
        if nombre_proyecto is not None: datos_actualizar['nombre_proyecto'] = nombre_proyecto
        if estado is not None: datos_actualizar['estado'] = estado
        if codigo is not None: datos_actualizar['codigo'] = codigo
        if fecha_inicio is not None: datos_actualizar['fecha_inicio'] = fecha_inicio
        if fecha_finalizacion is not None: datos_actualizar['fecha_finalizacion'] = fecha_finalizacion
        if convocatoria is not None: datos_actualizar['convocatoria'] = convocatoria
        if fecha_aprob_cierre_comite is not None: datos_actualizar['fecha_aprob_cierre_comite'] = fecha_aprob_cierre_comite
        if num_acta_cierre is not None: datos_actualizar['num_acta_cierre'] = num_acta_cierre
        if investigador_principal_id is not None: datos_actualizar['investigador_principal_id'] = investigador_principal_id

        resultado = pi_mod.actualizar_proyecto_investigacion(id_proyecto, datos_actualizar)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar el proyecto'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el proyecto de investigacion: {str(e)}")


@app.post("/api/proyectos-investigacion/extraer-pdf")
async def extraer_proyecto_desde_pdf(archivo: UploadFile = File(...)):
    """
    Pre-carga de datos del proyecto desde un PDF (no guarda en BD).
    Retorna nombre_proyecto, codigo, fechas y listas de nombres de
    investigadores/grupos para pre-llenar el formulario.
    """
    try:
        if not archivo.filename or not archivo.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Debe subir un archivo PDF (.pdf)")
        pdf_bytes = await archivo.read()
        if not pdf_bytes or len(pdf_bytes) < 100:
            raise HTTPException(status_code=400, detail="El archivo PDF está vacío o no se pudo leer")

        from modules.extractor_pdf_proyecto import extraer_proyecto_desde_pdf as extraer_pdf
        datos = extraer_pdf(pdf_bytes)

        # Normalizar fechas vacías a None para el front
        return {
            "status": "success",
            "data": {
                "nombre_proyecto": datos.get("nombre_proyecto") or None,
                "codigo": datos.get("codigo") or None,
                "fecha_inicio": datos.get("fecha_inicio") or None,
                "fecha_finalizacion": datos.get("fecha_finalizacion") or None,
                "convocatoria": datos.get("convocatoria") or None,
                "investigador_principal_nombre": datos.get("investigador_principal_nombre") or None,
                "coinvestigadores_nombres": datos.get("coinvestigadores_nombres") or [],
                "estudiantes_nombres": datos.get("estudiantes_nombres") or [],
                "grupos_nombres": datos.get("grupos_nombres") or [],
                "semilleros_nombres": datos.get("semilleros_nombres") or [],
                "productos_esperados": datos.get("productos_esperados") or [],
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al procesar el PDF: {str(e)}")


@app.delete("/api/proyectos-investigacion/{id_proyecto}")
async def eliminar_proyecto_investigacion(id_proyecto: str):
    try:
        from modules import proyecto_investigacion as pi_mod
        resultado = pi_mod.eliminar_proyecto_investigacion(id_proyecto)

        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail={
                    "message": resultado.get('error', 'Error al eliminar el proyecto'),
                    "asociaciones": resultado.get('asociaciones')
                }
            )

        return {
            "status": "success",
            "message": resultado['message'],
            "id_proyecto_investigacion": resultado['id_proyecto_investigacion'],
            "nombre_proyecto": resultado['nombre_proyecto']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el proyecto de investigacion: {str(e)}")


# ENDPOINTS DE ASOCIACIONES

@app.get("/api/proyectos-investigacion/{id_proyecto}/semilleros")
async def obtener_semilleros_proyecto(id_proyecto: str):
    try:
        from modules import proyecto_investigacion as pi_mod
        semilleros = pi_mod.obtener_semilleros(id_proyecto)
        return {"status": "success", "data": semilleros}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener semilleros: {str(e)}")


@app.put("/api/proyectos-investigacion/{id_proyecto}/semilleros")
async def asociar_semilleros_proyecto(
    id_proyecto: str,
    semillero_ids: List[str] = Body(..., embed=True, description="Lista de IDs de semilleros")
):
    try:
        from modules import proyecto_investigacion as pi_mod
        resultado = pi_mod.asociar_semilleros(id_proyecto, semillero_ids)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al asociar semilleros'))

        return {
            "status": "success",
            "message": resultado['message'],
            "total": resultado['total']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar semilleros: {str(e)}")


@app.get("/api/proyectos-investigacion/{id_proyecto}/coinvestigadores")
async def obtener_coinvestigadores_proyecto(id_proyecto: str):
    try:
        from modules import proyecto_investigacion as pi_mod
        coinvestigadores = pi_mod.obtener_coinvestigadores(id_proyecto)
        return {"status": "success", "data": coinvestigadores}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener coinvestigadores: {str(e)}")


@app.put("/api/proyectos-investigacion/{id_proyecto}/coinvestigadores")
async def asociar_coinvestigadores_proyecto(
    id_proyecto: str,
    investigador_ids: List[str] = Body(..., embed=True, description="Lista de IDs de investigadores")
):
    try:
        from modules import proyecto_investigacion as pi_mod
        resultado = pi_mod.asociar_coinvestigadores(id_proyecto, investigador_ids)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al asociar coinvestigadores'))

        return {
            "status": "success",
            "message": resultado['message'],
            "total": resultado['total']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar coinvestigadores: {str(e)}")


@app.get("/api/proyectos-investigacion/{id_proyecto}/estudiantes")
async def obtener_estudiantes_proyecto(id_proyecto: str):
    try:
        from modules import proyecto_investigacion as pi_mod
        estudiantes = pi_mod.obtener_estudiantes(id_proyecto)
        return {"status": "success", "data": estudiantes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener estudiantes: {str(e)}")


@app.put("/api/proyectos-investigacion/{id_proyecto}/estudiantes")
async def asociar_estudiantes_proyecto(
    id_proyecto: str,
    estudiante_ids: List[str] = Body(..., embed=True, description="Lista de IDs de estudiantes")
):
    try:
        from modules import proyecto_investigacion as pi_mod
        resultado = pi_mod.asociar_estudiantes(id_proyecto, estudiante_ids)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al asociar estudiantes'))

        return {
            "status": "success",
            "message": resultado['message'],
            "total": resultado['total']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar estudiantes: {str(e)}")


@app.get("/api/proyectos-investigacion/{id_proyecto}/grupos")
async def obtener_grupos_proyecto(id_proyecto: str):
    try:
        from modules import proyecto_investigacion as pi_mod
        grupos = pi_mod.obtener_grupos(id_proyecto)
        return {"status": "success", "data": grupos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener grupos: {str(e)}")


@app.put("/api/proyectos-investigacion/{id_proyecto}/grupos")
async def asociar_grupos_proyecto(
    id_proyecto: str,
    grupo_ids: List[int] = Body(..., embed=True, description="Lista de IDs de grupos")
):
    try:
        from modules import proyecto_investigacion as pi_mod
        resultado = pi_mod.asociar_grupos(id_proyecto, grupo_ids)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al asociar grupos'))

        return {
            "status": "success",
            "message": resultado['message'],
            "total": resultado['total']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al asociar grupos: {str(e)}")


# ENDPOINTS DE INFORMES PARCIALES

@app.get("/api/proyectos-investigacion/{id_proyecto}/informes")
async def obtener_informes_proyecto(id_proyecto: str):
    try:
        from modules import proyecto_investigacion as pi_mod
        informes = pi_mod.obtener_informes_parciales(id_proyecto)
        return {"status": "success", "data": informes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener informes: {str(e)}")


@app.patch("/api/informes/{id_informe}")
async def actualizar_informe_parcial(
    id_informe: str,
    nombre_informe: Optional[str] = Body(None, embed=True),
    fecha_solicitud: Optional[str] = Body(None, embed=True),
    estado: Optional[str] = Body(None, embed=True)
):
    try:
        from modules import proyecto_investigacion as pi_mod
        datos_actualizar = {}
        if nombre_informe is not None:
            datos_actualizar['nombre_informe'] = nombre_informe
        if fecha_solicitud is not None:
            datos_actualizar['fecha_solicitud'] = fecha_solicitud
        if estado is not None:
            if estado not in ('PRESENTADO', 'NO SE HA PRESENTADO'):
                raise HTTPException(status_code=400, detail='Estado no valido. Use: PRESENTADO o NO SE HA PRESENTADO')
            datos_actualizar['estado'] = estado

        resultado = pi_mod.actualizar_informe_parcial(id_informe, datos_actualizar)

        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar el informe'))

        return {
            "status": "success",
            "message": resultado['message'],
            "data": resultado['data']
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el informe: {str(e)}")


# ENDPOINTS DE TIPOS DE PRODUCTOS

@app.get("/api/tipos-productos")
async def obtener_tipos_productos():
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        tipos = prod_mod.obtener_tipos_productos()
        return {"status": "success", "data": tipos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener tipos de productos: {str(e)}")


@app.get("/api/tipos-productos/{id_tipo}")
async def obtener_tipo_producto_por_id(id_tipo: str):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        tipo = prod_mod.obtener_tipo_producto_por_id(id_tipo)
        if not tipo:
            raise HTTPException(status_code=404, detail=f"No se encontro el tipo de producto con ID: {id_tipo}")
        return {"status": "success", "data": tipo}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el tipo de producto: {str(e)}")


@app.post("/api/tipos-productos")
async def crear_tipo_producto(
    nombre_tipo_producto: str = Body(..., embed=True, description="Nombre del tipo de producto")
):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        resultado = prod_mod.crear_tipo_producto(nombre_tipo_producto)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al crear el tipo de producto'))
        return {"status": "success", "message": resultado['message'], "data": resultado['data']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el tipo de producto: {str(e)}")


@app.patch("/api/tipos-productos/{id_tipo}")
async def actualizar_tipo_producto(
    id_tipo: str,
    nombre_tipo_producto: Optional[str] = Body(None, embed=True, description="Nombre del tipo de producto")
):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        if nombre_tipo_producto is None:
            raise HTTPException(status_code=400, detail="El nombre del tipo de producto es obligatorio")
        resultado = prod_mod.actualizar_tipo_producto(id_tipo, nombre_tipo_producto)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar el tipo de producto'))
        return {"status": "success", "message": resultado['message'], "data": resultado['data']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el tipo de producto: {str(e)}")


@app.delete("/api/tipos-productos/{id_tipo}")
async def eliminar_tipo_producto(id_tipo: str):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        resultado = prod_mod.eliminar_tipo_producto(id_tipo)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail={"message": resultado.get('error', 'Error al eliminar'), "asociaciones": resultado.get('asociaciones')})
        return {"status": "success", "message": resultado['message'], "id_tipo_producto": resultado['id_tipo_producto']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el tipo de producto: {str(e)}")


# ENDPOINTS DE PRODUCTOS ESPERADOS

@app.get("/api/proyectos-investigacion/{id_proyecto}/productos-esperados")
async def obtener_productos_esperados(id_proyecto: str):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        productos = prod_mod.obtener_productos_esperados(id_proyecto)
        return {"status": "success", "data": productos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener productos esperados: {str(e)}")


@app.put("/api/proyectos-investigacion/{id_proyecto}/productos-esperados")
async def guardar_productos_esperados(
    id_proyecto: str,
    productos: List[Dict[str, Any]] = Body(..., embed=True, description="Lista de productos esperados")
):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        resultado = prod_mod.guardar_productos_esperados(id_proyecto, productos)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al guardar productos esperados'))
        return {"status": "success", "message": resultado['message'], "total": resultado['total']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al guardar productos esperados: {str(e)}")


# ENDPOINTS DE PRODUCTOS ENTREGADOS

@app.get("/api/proyectos-investigacion/{id_proyecto}/productos-entregados")
async def obtener_productos_entregados(id_proyecto: str):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        productos = prod_mod.obtener_productos_entregados(id_proyecto)
        return {"status": "success", "data": productos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener productos entregados: {str(e)}")


@app.put("/api/proyectos-investigacion/{id_proyecto}/productos-entregados")
async def guardar_productos_entregados(
    id_proyecto: str,
    productos: List[Dict[str, Any]] = Body(..., embed=True, description="Lista de productos entregados")
):
    try:
        from modules import productos_proyectos_investigacion as prod_mod
        resultado = prod_mod.guardar_productos_entregados(id_proyecto, productos)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al guardar productos entregados'))
        return {"status": "success", "message": resultado['message'], "total": resultado['total']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al guardar productos entregados: {str(e)}")


# ENDPOINTS DE TIPOS DE NOVEDAD

@app.get("/api/tipos-novedad")
async def obtener_tipos_novedad():
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        tipos = nov_mod.obtener_tipos_novedad()
        return {"status": "success", "data": tipos}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener tipos de novedad: {str(e)}")


@app.get("/api/tipos-novedad/{id_tipo}")
async def obtener_tipo_novedad_por_id(id_tipo: str):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        tipo = nov_mod.obtener_tipo_novedad_por_id(id_tipo)
        if not tipo:
            raise HTTPException(status_code=404, detail=f"No se encontro el tipo de novedad con ID: {id_tipo}")
        return {"status": "success", "data": tipo}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener el tipo de novedad: {str(e)}")


@app.post("/api/tipos-novedad")
async def crear_tipo_novedad(
    nombre_tipo_novedad: str = Body(..., embed=True, description="Nombre del tipo de novedad")
):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        resultado = nov_mod.crear_tipo_novedad(nombre_tipo_novedad)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al crear el tipo de novedad'))
        return {"status": "success", "message": resultado['message'], "data": resultado['data']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear el tipo de novedad: {str(e)}")


@app.patch("/api/tipos-novedad/{id_tipo}")
async def actualizar_tipo_novedad(
    id_tipo: str,
    nombre_tipo_novedad: Optional[str] = Body(None, embed=True, description="Nombre del tipo de novedad")
):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        if nombre_tipo_novedad is None:
            raise HTTPException(status_code=400, detail="El nombre del tipo de novedad es obligatorio")
        resultado = nov_mod.actualizar_tipo_novedad(id_tipo, nombre_tipo_novedad)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar'))
        return {"status": "success", "message": resultado['message'], "data": resultado['data']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar el tipo de novedad: {str(e)}")


@app.delete("/api/tipos-novedad/{id_tipo}")
async def eliminar_tipo_novedad(id_tipo: str):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        resultado = nov_mod.eliminar_tipo_novedad(id_tipo)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail={"message": resultado.get('error'), "asociaciones": resultado.get('asociaciones')})
        return {"status": "success", "message": resultado['message'], "id_tipo_novedad": resultado['id_tipo_novedad']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al eliminar el tipo de novedad: {str(e)}")


# ENDPOINTS DE NOVEDADES

@app.get("/api/proyectos-investigacion/{id_proyecto}/novedades")
async def obtener_novedades_proyecto(id_proyecto: str):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        novedades = nov_mod.obtener_novedades_por_proyecto(id_proyecto)
        return {"status": "success", "data": novedades}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener novedades: {str(e)}")


@app.get("/api/novedades/{id_novedad}")
async def obtener_novedad_por_id(id_novedad: str):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        novedad = nov_mod.obtener_novedad_por_id(id_novedad)
        if not novedad:
            raise HTTPException(status_code=404, detail=f"No se encontro la novedad con ID: {id_novedad}")
        return {"status": "success", "data": novedad}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al obtener la novedad: {str(e)}")


@app.post("/api/novedades")
async def crear_novedad(
    proyecto_investigacion_id: str = Body(..., embed=True),
    tipo_novedad_id: str = Body(..., embed=True),
    motivo: Optional[str] = Body(None, embed=True),
    descripcion: Optional[str] = Body(None, embed=True),
    fecha_aprob_consejo: Optional[str] = Body(None, embed=True),
    num_acta_consejo: Optional[str] = Body(None, embed=True),
    fecha_aprob_comite: Optional[str] = Body(None, embed=True),
    num_acta_comite: Optional[str] = Body(None, embed=True)
):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        datos = {
            'proyecto_investigacion_id': proyecto_investigacion_id,
            'tipo_novedad_id': tipo_novedad_id,
            'motivo': motivo,
            'descripcion': descripcion,
            'fecha_aprob_consejo': fecha_aprob_consejo,
            'num_acta_consejo': num_acta_consejo,
            'fecha_aprob_comite': fecha_aprob_comite,
            'num_acta_comite': num_acta_comite
        }
        resultado = nov_mod.crear_novedad(datos)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al crear la novedad'))
        return {"status": "success", "message": resultado['message'], "data": resultado['data']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al crear la novedad: {str(e)}")


@app.patch("/api/novedades/{id_novedad}")
async def actualizar_novedad(
    id_novedad: str,
    motivo: Optional[str] = Body(None, embed=True),
    descripcion: Optional[str] = Body(None, embed=True),
    tipo_novedad_id: Optional[str] = Body(None, embed=True),
    fecha_aprob_consejo: Optional[str] = Body(None, embed=True),
    num_acta_consejo: Optional[str] = Body(None, embed=True),
    fecha_aprob_comite: Optional[str] = Body(None, embed=True),
    num_acta_comite: Optional[str] = Body(None, embed=True)
):
    try:
        from modules import novedades_proyectos_investigacion as nov_mod
        datos_actualizar = {}
        if motivo is not None:
            datos_actualizar['motivo'] = motivo
        if descripcion is not None:
            datos_actualizar['descripcion'] = descripcion
        if tipo_novedad_id is not None:
            datos_actualizar['tipo_novedad_id'] = tipo_novedad_id
        if fecha_aprob_consejo is not None:
            datos_actualizar['fecha_aprob_consejo'] = fecha_aprob_consejo
        if num_acta_consejo is not None:
            datos_actualizar['num_acta_consejo'] = num_acta_consejo
        if fecha_aprob_comite is not None:
            datos_actualizar['fecha_aprob_comite'] = fecha_aprob_comite
        if num_acta_comite is not None:
            datos_actualizar['num_acta_comite'] = num_acta_comite

        resultado = nov_mod.actualizar_novedad(id_novedad, datos_actualizar)
        if not resultado['success']:
            raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al actualizar la novedad'))
        return {"status": "success", "message": resultado['message'], "data": resultado['data']}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al actualizar la novedad: {str(e)}")


# @app.delete("/api/novedades/{id_novedad}")
# async def eliminar_novedad(id_novedad: str):
#     try:
#         from modules import novedades_proyectos_investigacion as nov_mod
#         resultado = nov_mod.eliminar_novedad(id_novedad)
#         if not resultado['success']:
#             raise HTTPException(status_code=400, detail=resultado.get('error', 'Error al eliminar la novedad'))
#         return {"status": "success", "message": resultado['message'], "id_novedad": resultado['id_novedad']}
#     except HTTPException:
#         raise
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Error al eliminar la novedad: {str(e)}")


@app.get("/api/tipos-producto")
async def obtener_tipos_producto():
    """
    Obtiene la lista de tipos de producto disponibles
    Útil para poblar dropdowns en el frontend
    """
    try:
        prod = productividad.Productividad()
        tablas = prod.obtener_tablas_productos()
        
        tipos = [
            {
                "valor": tabla['nombre_tabla'],
                "label": tabla['nombre_producto']
            }
            for tabla in tablas
        ]
        
        return {
            "status": "success",
            "data": tipos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener tipos de producto: {str(e)}"
        )


@app.get("/api/clasificaciones")
async def obtener_clasificaciones():
    """
    Obtiene la lista de clasificaciones posibles para artículos
    """
    clasificaciones = ["A1", "A2", "B", "C", "RINI", "RNNI"]
    
    return {
        "status": "success",
        "data": clasificaciones
    }

@app.get("/api/grupos/todos")
async def obtener_todos_los_grupos():
    """
    Obtiene toda la información de todos los grupos de investigación
    
    Retorna para cada grupo:
    - id_grupo
    - id_proyecto
    - proyecto_curricular
    - cod_minciencias
    - nombre_grupo
    - sigla
    - director
    - clasificacion
    - lineas_investigacion
    - num_proyectos_recursos_especie
    - correo
    - areas_conocimiento
    - link_gruplac
    - link_pagina_web
    - estado
    """
    try:
        from modules import grupos as grupos_mod
        datos = grupos_mod.obtener_todos_los_grupos()
        
        if not datos:
            return {
                "status": "success",
                "data": [],
                "message": "No se encontraron grupos de investigación"
            }
        
        return {
            "status": "success",
            "total": len(datos),
            "data": datos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener los grupos: {str(e)}"
        )


@app.post("/api/grupos/id")
async def obtener_grupo_por_id(
    id_grupo: int = Body(..., embed=True, description="ID del grupo de investigación")
):
    """
    Obtiene toda la información de un grupo específico por su ID
    """
    try:
        from modules import grupos as grupos_mod
        datos = grupos_mod.obtener_grupo_por_id(id_grupo)
        
        if not datos:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró el grupo con ID: {id_grupo}"
            )
        
        return {
            "status": "success",
            "data": datos
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener el grupo: {str(e)}"
        )


@app.post("/api/grupos/proyecto")
async def obtener_grupos_por_proyecto(
    id_proyecto: int = Body(..., embed=True, description="ID del proyecto curricular")
):
    """
    Obtiene todos los grupos que pertenecen a un proyecto curricular específico,
    incluyendo:
    - Los que tienen este proyecto como principal (id_proyecto)
    - Los que tienen este proyecto como adicional (PROYECTOS_GRUPO)
    """
    try:
        from modules import grupos as grupos_mod
        datos = grupos_mod.obtener_grupos_por_proyecto_completo(id_proyecto)
        
        if not datos:
            return {
                "status": "success",
                "data": [],
                "message": f"No se encontraron grupos para el proyecto con ID: {id_proyecto}"
            }
        
        return {
            "status": "success",
            "total": len(datos),
            "data": datos
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener grupos por proyecto: {str(e)}"
        )

@app.post("/api/grupos/productos")
async def obtener_productos_por_grupo(
    id_grupo: int = Body(..., embed=True, description="ID del grupo de investigación")
):
    """
    Obtiene la cantidad de cada tipo de producto para un grupo específico
    
    Retorna:
    - articulos_nacionales
    - articulos_internacionales
    - eventos_cientificos
    - capitulos_libros
    - libros
    - prototipos
    - software
    - trabajos_dirigidos
    - total_productos
    """
    try:
        from modules import grupos as grupos_mod
        datos = grupos_mod.obtener_productos_por_grupo(id_grupo)
        
        if not datos:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontraron productos para el grupo con ID: {id_grupo}"
            )
        
        return {
            "status": "success",
            "data": datos
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener productos del grupo: {str(e)}"
        )

@app.post("/api/cuadro-maestro/proyecto/fechas")
async def obtener_cuadro_maestro_por_proyecto_con_fechas(
    id_proyecto: int = Body(..., embed=True, description="ID del proyecto curricular"),
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango")
):
    """
    Obtiene el cuadro maestro para un proyecto curricular específico con todos sus grupos
    Permite filtrar por rango de años
    """
    try:
        from modules import cuadro_maestro as cm_mod
        datos = cm_mod.obtener_cuadro_maestro_por_proyecto_con_fechas(id_proyecto, anio_inicio, anio_fin)
        
        if not datos:
            raise HTTPException(
                status_code=404,
                detail=f"No se encontró el proyecto con ID: {id_proyecto}"
            )
        
        return {
            "status": "success",
            "data": datos
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error en endpoint: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error al obtener el cuadro maestro del proyecto con fechas: {str(e)}"
        )

@app.post("/api/cuadro-maestro/proyecto/fechas/exportar")
async def exportar_cuadro_maestro_proyecto_con_fechas_excel(
    id_proyecto: int = Body(..., description="ID del proyecto curricular"),
    ruta: str = Body(..., description="Ruta de la carpeta donde se guardará"),
    nombre_excel: str = Body(..., description="Nombre del archivo sin extensión"),
    anio_inicio: Optional[int] = Body(None, description="Año de inicio del rango"),
    anio_fin: Optional[int] = Body(None, description="Año de fin del rango")
):
    """
    Exporta el cuadro maestro de un proyecto específico a un archivo Excel
    Permite filtrar por rango de años
    
    - **id_proyecto**: ID del proyecto curricular
    - **ruta**: Carpeta de destino
    - **nombre_excel**: Nombre del archivo sin extensión
    - **anio_inicio**: Año de inicio (opcional)
    - **anio_fin**: Año de fin (opcional)
    """
    try:
        from modules import cuadro_maestro as cm_mod
        
        # Limpiar y preparar el nombre del archivo
        if not nombre_excel.endswith('.xlsx'):
            nombre_excel += '.xlsx'
        
        # Construir la ruta completa
        ruta_destino = os.path.join(ruta, nombre_excel)
        
        # Asegurar que el directorio existe
        os.makedirs(ruta, exist_ok=True)
        
        # Exportar con filtros de fecha
        exito = cm_mod.exportar_cuadro_maestro_proyecto_con_fechas_a_excel(
            id_proyecto, ruta_destino, anio_inicio, anio_fin
        )
        
        if exito:
            return {
                "status": "success",
                "message": "Cuadro maestro del proyecto exportado exitosamente",
                "ruta_archivo": ruta_destino,
                "nombre_archivo": nombre_excel,
                "filtros": {
                    "anio_inicio": anio_inicio,
                    "anio_fin": anio_fin
                }
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Error al exportar el cuadro maestro del proyecto a Excel"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al exportar: {str(e)}"
        )

# ==================== ENDPOINTS PARA ACTUALIZACIÓN DE GRUPOS ====================

@app.patch("/api/grupos/{id_grupo}")
async def actualizar_grupo_parcial(
    id_grupo: int,
    id_proyecto: Optional[int] = Body(None, description="ID del proyecto curricular"),
    cod_minciencias: Optional[str] = Body(None, description="Código MinCiencias del grupo"),
    nombre_grupo: Optional[str] = Body(None, description="Nombre del grupo de investigación"),
    sigla: Optional[str] = Body(None, description="Sigla del grupo"),
    director: Optional[str] = Body(None, description="Director del grupo"),
    clasificacion: Optional[str] = Body(None, description="Clasificación en MinCiencias (A1, A2, B, C)"),
    lineas_investigacion: Optional[str] = Body(None, description="Líneas de investigación"),
    num_proyectos_recursos_especie: Optional[int] = Body(None, description="Número de proyectos con recursos en especie"),
    correo: Optional[str] = Body(None, description="Correo electrónico del grupo"),
    areas_conocimiento: Optional[str] = Body(None, description="Áreas de conocimiento"),
    link_gruplac: Optional[str] = Body(None, description="Enlace al GrupLAC"),
    link_pagina_web: Optional[str] = Body(None, description="Enlace a la página web del grupo"),
    proyectos_adicionales: Optional[List[int]] = Body(None, description="Lista de IDs de proyectos curriculares adicionales")
):
    """
    Actualiza parcialmente los datos de un grupo de investigación (PATCH)
    
    Solo se actualizan los campos que se proporcionan en la solicitud.
    
    - **id_grupo**: ID del grupo a actualizar (en la URL)
    - **id_proyecto**: ID del proyecto curricular
    - **cod_minciencias**: Código MinCiencias del grupo
    - **nombre_grupo**: Nombre del grupo de investigación
    - **sigla**: Sigla del grupo
    - **director**: Director del grupo
    - **clasificacion**: Clasificación en MinCiencias (A1, A2, B, C)
    - **lineas_investigacion**: Líneas de investigación
    - **num_proyectos_recursos_especie**: Número de proyectos con recursos en especie
    - **correo**: Correo electrónico del grupo
    - **areas_conocimiento**: Áreas de conocimiento
    - **link_gruplac**: Enlace al GrupLAC
    - **link_pagina_web**: Enlace a la página web del grupo
    - **proyectos_adicionales**: Lista de IDs de proyectos curriculares adicionales
    """
    try:
        from modules import grupos as update_mod
        
        # Construir diccionario con solo los campos que no son None
        datos_actualizar = {}
        
        if id_proyecto is not None:
            datos_actualizar['id_proyecto'] = id_proyecto
        if cod_minciencias is not None:
            datos_actualizar['cod_minciencias'] = cod_minciencias
        if nombre_grupo is not None:
            datos_actualizar['nombre_grupo'] = nombre_grupo
        if sigla is not None:
            datos_actualizar['sigla'] = sigla
        if director is not None:
            datos_actualizar['director'] = director
        if clasificacion is not None:
            datos_actualizar['clasificacion'] = clasificacion
        if lineas_investigacion is not None:
            datos_actualizar['lineas_investigacion'] = lineas_investigacion
        if num_proyectos_recursos_especie is not None:
            datos_actualizar['num_proyectos_recursos_especie'] = num_proyectos_recursos_especie
        if correo is not None:
            datos_actualizar['correo'] = correo
        if areas_conocimiento is not None:
            datos_actualizar['areas_conocimiento'] = areas_conocimiento
        if link_gruplac is not None:
            datos_actualizar['link_gruplac'] = link_gruplac
        if link_pagina_web is not None:
            datos_actualizar['link_pagina_web'] = link_pagina_web
        if proyectos_adicionales is not None:
            datos_actualizar['proyectos_adicionales'] = proyectos_adicionales
        
        resultado = update_mod.actualizar_grupo(id_grupo, datos_actualizar)
        
        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail=resultado.get('error', 'Error al actualizar el grupo')
            )
        
        return {
            "status": "success",
            "message": resultado['message'],
            "campos_actualizados": resultado['campos_actualizados'],
            "data": resultado['data']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al actualizar el grupo: {str(e)}"
        )

@app.delete("/api/grupos/{id_grupo}")
async def eliminar_grupo(id_grupo: int):
    """
    Elimina un grupo de investigación y todos sus productos asociados
    
    - **id_grupo**: ID del grupo a eliminar (en la URL)
    """
    try:
        from modules import grupos as grupos_mod
        resultado = grupos_mod.eliminar_grupo(id_grupo)
        
        if not resultado['success']:
            raise HTTPException(
                status_code=400,
                detail=resultado.get('error', 'Error al eliminar el grupo')
            )
        
        return {
            "status": "success",
            "message": resultado['message'],
            "id_grupo": resultado['id_grupo'],
            "nombre_grupo": resultado['nombre_grupo']
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al eliminar el grupo: {str(e)}"
        )

@app.post("/api/productividad/actualizar-productos")
async def actualizar_productos_desde_urls(
    request: Request
):
    """
    Actualiza los productos desde URLs de GrupLAC
    """
    try:
        body = await request.json()
        urls = body.get('urls', [])
        
        if not urls:
            raise HTTPException(status_code=400, detail="Se requiere al menos una URL")
        
        from modules.extractor import actualizar_productos as extractor_actualizar
        
        resultados = await extractor_actualizar(urls)
        
        return {
            "status": "success",
            "data": resultados,
            "total_procesados": len(resultados)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al actualizar productos: {str(e)}"
        )

# ==================== EJECUCIÓN DE LA API ====================

if __name__ == "__main__":
    import uvicorn
    
    print("=" * 60)
    print("Iniciando API del Proyecto de Investigación")
    print("=" * 60)
    print(f"Documentación Swagger UI: http://localhost:8001/docs")
    print(f"Documentación ReDoc: http://localhost:8001/redoc")
    print(f"Health check: http://localhost:8001/health")
    print("=" * 60)
    print("\nPresiona Ctrl+C para detener el servidor\n")
    
    uvicorn.run(
        app,
        host="127.0.0.1",
        port=8001,
        # reload=True  # Modo desarrollo: recarga automática al detectar cambios
    )
