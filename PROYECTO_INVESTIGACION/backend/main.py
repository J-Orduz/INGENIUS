"""Punto de entrada del backend: un router por slice (vertical slicing).
El adaptador legacy (ubicado en shared) solo conserva la raíz (/) y /health; todo lo demás vive en su slice."""

from backend.actualizacion_productos.infrastructure.api.router import router as actualizacion_productos_router
from backend.catalogos.infrastructure.api.router import router as catalogos_router
from backend.clasificacion_issn.infrastructure.api.router import router as clasificacion_issn_router
from backend.cuadro_maestro.infrastructure.api.router import router as cuadro_maestro_router
from backend.grupos_investigacion.infrastructure.api.router import router as grupos_router
from backend.novedades.infrastructure.api.router import router as novedades_router
from backend.personas.infrastructure.api.router import router as personas_router
from backend.productividad.infrastructure.api.router import router as productividad_router
from backend.proyectos_curriculares.infrastructure.api.router import router as proyectos_curriculares_router
from backend.proyectos_investigacion.infrastructure.api.router import router as proyectos_investigacion_router
from backend.revistas.infrastructure.api.router import router as revistas_router
from backend.semilleros.infrastructure.api.router import router as semilleros_router
from backend.verificaciones.infrastructure.api.router import router as verificaciones_router
from backend.shared.infrastructure.api.legacy_app import app # app: Servidor web principal (FastAPI) que contiene toda la configuración de la API

# Toma esa aplicación que ya esta configurada y le "conecta" un nuevo módulo de funciones usando:
app.include_router(actualizacion_productos_router)
app.include_router(catalogos_router)
app.include_router(clasificacion_issn_router)
app.include_router(cuadro_maestro_router)
app.include_router(grupos_router)
app.include_router(novedades_router)
app.include_router(personas_router)
app.include_router(productividad_router)
app.include_router(proyectos_curriculares_router)
app.include_router(proyectos_investigacion_router)
app.include_router(revistas_router)
app.include_router(semilleros_router)
app.include_router(verificaciones_router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
