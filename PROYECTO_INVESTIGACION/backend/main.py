"""Punto de entrada del backend: un router por slice (vertical slicing).
El adaptador legacy (ubicado en shared) solo conserva la raíz (/) y /health; todo lo demás vive en su slice."""

import threading

from fastapi.middleware.cors import CORSMiddleware

from backend.actualizacion_productos.infrastructure.api.router import router as actualizacion_productos_router
from backend.alertas.infrastructure.api.router import router as alertas_router
from backend.auth.infrastructure.api.guards import auth_middleware
from backend.auth.infrastructure.api.router import router as auth_router
from backend.catalogos.infrastructure.api.router import router as catalogos_router
from backend.clasificacion_issn.infrastructure.api.router import router as clasificacion_issn_router
from backend.configuracion.infrastructure.api.router import router as configuracion_router
from backend.cuadro_maestro.infrastructure.api.router import router as cuadro_maestro_router
from backend.grupos_investigacion.infrastructure.api.router import router as grupos_router
from backend.novedades.infrastructure.api.router import router as novedades_router
from backend.personas.infrastructure.api.router import router as personas_router
from backend.estadisticas_proyectos.infrastructure.api.router import router as estadisticas_proyectos_router
from backend.productividad.infrastructure.api.router import router as productividad_router
from backend.proyectos_curriculares.infrastructure.api.router import router as proyectos_curriculares_router
from backend.proyectos_investigacion.infrastructure.api.router import router as proyectos_investigacion_router
from backend.revistas.infrastructure.api.router import router as revistas_router
from backend.semilleros.infrastructure.api.router import router as semilleros_router
from backend.verificaciones.infrastructure.api.router import router as verificaciones_router
from backend.shared.infrastructure.api.legacy_app import app # app: Servidor web principal (FastAPI) que contiene toda la configuración de la API

# Toma esa aplicación que ya esta configurada y le "conecta" un nuevo módulo de funciones usando:
app.include_router(actualizacion_productos_router)
app.include_router(alertas_router)
app.include_router(auth_router)  # /api/auth/* y /api/usuarios/*
app.include_router(catalogos_router)
app.include_router(clasificacion_issn_router)
app.include_router(configuracion_router)  # /api/config/* (paleta e imágenes)
app.include_router(cuadro_maestro_router)
app.include_router(grupos_router)
app.include_router(novedades_router)
app.include_router(personas_router)
app.include_router(productividad_router)
app.include_router(proyectos_curriculares_router)
app.include_router(estadisticas_proyectos_router)
app.include_router(proyectos_investigacion_router)
app.include_router(revistas_router)
app.include_router(semilleros_router)
app.include_router(verificaciones_router)

# Guard global de autenticación (JWT) + RBAC sobre RUTAS_PROTEGIDAS:
# exportaciones Excel, mutaciones del apartado Actualiza y gestión de usuarios.
app.middleware("http")(auth_middleware)

# CORS registrado DESPUÉS del guard: en Starlette cada add_middleware inserta
# al inicio de la pila, así que el último en registrarse queda por fuera. El
# guard responde 401/403 directamente (sin delegar) y esas respuestas deben
# llevar Access-Control-Allow-Origin; si el CORS quedara por dentro, el
# navegador las bloquearía como error de red en vez de leer el estado.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _verificar_alertas_inicio() -> None:
    """Corre el verificador de alertas en segundo plano al arrancar el servidor."""
    try:
        from backend.bootstrap.controlador import get_alerta_service
        resultado = get_alerta_service().verificar_y_enviar()
        enviadas = resultado.get("enviadas", 0)
        if enviadas:
            print(f"Verificación de alertas al inicio: {enviadas} correo(s) enviado(s).")
    except Exception as error:
        print(f"Advertencia: verificación inicial de alertas falló: {error}")


@app.on_event("startup")
def arrancar_verificacion_alertas() -> None:
    # Hilo aparte para no bloquear ni tumbar el arranque si falla BD/API de Brevo.
    threading.Thread(target=_verificar_alertas_inicio, daemon=True).start()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8001)
