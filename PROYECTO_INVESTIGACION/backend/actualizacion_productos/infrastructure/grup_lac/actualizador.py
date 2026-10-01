"""Adaptador que implementa el puerto ActualizadorProductos con pyppeteer + Excel."""

from typing import Sequence
from backend.actualizacion_productos.infrastructure.grup_lac import extractor
from backend.actualizacion_productos.infrastructure.adapters.excel_importer import ExcelGrupoImporter

class GrupLacActualizador:
    def __init__(self, importador=None):
        self.importador = importador or ExcelGrupoImporter()

    async def actualizar(self, urls: Sequence[str]):
        return await extractor.actualizar_productos(list(urls), importador=self.importador)
