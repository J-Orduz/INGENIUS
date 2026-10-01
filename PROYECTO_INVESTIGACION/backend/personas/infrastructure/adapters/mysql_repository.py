"""Adaptadores de persistencia."""

from typing import Any, Dict

class MySQLInvestigadorRepository:
    def listar(self):
        from backend.personas.infrastructure.adapters import guardar_investigador
        return guardar_investigador.obtener_todos()

    def obtener(self, id_investigador: str):
        from backend.personas.infrastructure.adapters import guardar_investigador
        return guardar_investigador.obtener_por_id(id_investigador)

    def crear(
        self,
        nombre: str,
        link_cvlac=None,
        link_google_scholar=None,
        link_orcid=None,
    ) -> Dict[str, Any]:
        from backend.personas.infrastructure.adapters import guardar_investigador
        return guardar_investigador.crear(nombre, link_cvlac, link_google_scholar, link_orcid)

    def actualizar(self, id_investigador: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        from backend.personas.infrastructure.adapters import guardar_investigador
        return guardar_investigador.actualizar(id_investigador, datos)

    def eliminar(self, id_investigador: str) -> Dict[str, Any]:
        from backend.personas.infrastructure.adapters import guardar_investigador
        return guardar_investigador.eliminar(id_investigador)


class MySQLEstudianteRepository:
    def listar(self):
        from backend.personas.infrastructure.adapters import guardar_estudiante
        return guardar_estudiante.obtener_todos()

    def obtener(self, id_estudiante: str):
        from backend.personas.infrastructure.adapters import guardar_estudiante
        return guardar_estudiante.obtener_por_id(id_estudiante)

    def crear(self, nombre_estudiante: str) -> Dict[str, Any]:
        from backend.personas.infrastructure.adapters import guardar_estudiante
        return guardar_estudiante.crear(nombre_estudiante)

    def actualizar(self, id_estudiante: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        # database.guardar_estudiante.actualizar(id, nombre) recibe el nombre plano.
        from backend.personas.infrastructure.adapters import guardar_estudiante
        nombre = datos.get("nombre_estudiante", datos) if isinstance(datos, dict) else datos
        return guardar_estudiante.actualizar(id_estudiante, nombre)

    def eliminar(self, id_estudiante: str) -> Dict[str, Any]:
        from backend.personas.infrastructure.adapters import guardar_estudiante
        return guardar_estudiante.eliminar(id_estudiante)
