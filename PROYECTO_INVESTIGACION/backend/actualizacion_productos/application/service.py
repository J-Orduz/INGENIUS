from backend.actualizacion_productos.domain.ports import ActualizadorProductos

class ActualizacionProductosService:
    """Caso de uso: delega la extracción a un adaptador de GrupLAC."""
    def __init__(self, actualizador: ActualizadorProductos): self.actualizador = actualizador
    async def desde_urls(self, urls): return await self.actualizador.actualizar(urls)
