"""Casos de uso de catálogos. Validan en dominio, persisten vía puertos."""

from typing import Any, Dict
from backend.catalogos.domain.entities import NombreCatalogo
from backend.shared.domain.errors import ValidationError

class _BaseCatalogoService:
    _campo = "nombre"
    _maximo = 200

    def __init__(self, repository):
        self.repository = repository

    def listar(self):
        return self.repository.listar()

    def obtener(self, id_tipo):
        return self.repository.obtener(id_tipo)

    def crear(self, nombre: str) -> Dict[str, Any]:
        try:
            limpio = NombreCatalogo(nombre, self._campo, self._maximo).value
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.crear(limpio)

    def actualizar(self, id_tipo, nombre: str) -> Dict[str, Any]:
        try:
            limpio = NombreCatalogo(nombre, self._campo, self._maximo).value
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.actualizar(id_tipo, limpio)

    def eliminar(self, id_tipo) -> Dict[str, Any]:
        return self.repository.eliminar(id_tipo)


class CatalogoProductosService(_BaseCatalogoService):
    _campo = "nombre del tipo de producto"
    _maximo = 200


class CatalogoNovedadesService(_BaseCatalogoService):
    _campo = "nombre del tipo de novedad"
    _maximo = 300
