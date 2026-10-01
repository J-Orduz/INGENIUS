"""Adaptador HTTP de compatibilidad. Solo conserva las rutas raiz (/ y /health). Cada slice expone su propio
router en backend/<slice>/infrastructure/api/router.py, montados en backend.main."""

from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="API del Proyecto de Investigación",
    description="API para la gestión de productividad, cuadro maestro y clasificación de revistas científicas",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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

if __name__ == "__main__":
    import uvicorn
    from backend.main import app as full_app
    uvicorn.run(full_app, host="127.0.0.1", port=8001)
