"""Casos de uso de personas. Validan en dominio, persisten vía puertos. Son el flujo del Caso de Uso y trabajan con las herramientas (adapters) 
y datos (DTOs) que les da la infraestructura con la Inyección de Dependencias"""

from typing import Any, Dict, Optional
from backend.personas.domain.entities import _validar_nombre
from backend.personas.domain.ports import EstudianteRepository, InvestigadorRepository
from backend.shared.domain.errors import ValidationError

def _validar_link(link: Optional[str]) -> Optional[str]:
    if link is None or str(link).strip() == "":
        return None
    limpio = str(link).strip()
    return limpio if len(limpio) <= 200 else None


class InvestigadorService:
    def __init__(self, repository: InvestigadorRepository):
        self.repository = repository

    def listar(self):
        return self.repository.listar()

    def obtener(self, id_investigador: str):
        return self.repository.obtener(id_investigador)

    def crear(
        self,
        nombre: str,
        link_cvlac: Optional[str] = None,
        link_google_scholar: Optional[str] = None,
        link_orcid: Optional[str] = None,
    ) -> Dict[str, Any]:
        try:
            limpio = _validar_nombre(nombre, "investigador", 300)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.crear(
            limpio,
            _validar_link(link_cvlac),
            _validar_link(link_google_scholar),
            _validar_link(link_orcid),
        )

    def actualizar(self, id_investigador: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        if not datos:
            return {"success": False, "error": "No se proporcionaron campos para actualizar"}
        actualizados: Dict[str, Any] = {}
        if "nombre" in datos:
            try:
                actualizados["nombre"] = _validar_nombre(datos.get("nombre"), "investigador", 300)
            except ValidationError as error:
                return {"success": False, "error": str(error)}
        if "link_cvlac" in datos:
            actualizados["link_cvlac"] = _validar_link(datos.get("link_cvlac"))
        if "link_google_scholar" in datos:
            actualizados["link_google_scholar"] = _validar_link(datos.get("link_google_scholar"))
        if "link_orcid" in datos:
            actualizados["link_orcid"] = _validar_link(datos.get("link_orcid"))
        if not actualizados:
            return {"success": False, "error": "No se proporcionaron campos validos para actualizar"}
        return self.repository.actualizar(id_investigador, actualizados)

    def eliminar(self, id_investigador: str) -> Dict[str, Any]:
        return self.repository.eliminar(id_investigador)


class EstudianteService:
    def __init__(self, repository: EstudianteRepository):
        self.repository = repository

    def listar(self):
        return self.repository.listar()

    def obtener(self, id_estudiante: str):
        return self.repository.obtener(id_estudiante)

    def crear(self, nombre_estudiante: str) -> Dict[str, Any]:
        try:
            limpio = _validar_nombre(nombre_estudiante, "estudiante", 300)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.crear(limpio)

    def actualizar(self, id_estudiante: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        if not datos or "nombre_estudiante" not in datos:
            return {"success": False, "error": "No se proporcionaron campos validos para actualizar"}
        try:
            limpio = _validar_nombre(datos.get("nombre_estudiante"), "estudiante", 300)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.actualizar(id_estudiante, limpio)

    def eliminar(self, id_estudiante: str) -> Dict[str, Any]:
        return self.repository.eliminar(id_estudiante)
