"""Compatibilidad: el router histórico usaba esta clase. Ahora delega al adaptador DI."""

from backend.actualizacion_productos.infrastructure.grup_lac.actualizador import GrupLacActualizador

class PyppeteerGrupLACActualizador(GrupLacActualizador):
    pass
