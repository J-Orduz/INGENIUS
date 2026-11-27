from typing import Any, Dict, List, Optional
from backend.catalogos.infrastructure.adapters import guardar_tipos
from backend.proyectos_investigacion.infrastructure.adapters import (
    guardar_informes,
    guardar_proyectos,
)

class MySQLProyectoInvestigacionRepository:
    # CRUD
    def listar(self):
        return guardar_proyectos.obtener_todos()

    def obtener(self, id_proyecto: str):
        return guardar_proyectos.obtener_por_id(id_proyecto)

    def crear(self, datos: Dict[str, Any]):
        return guardar_proyectos.crear(datos)

    def actualizar(self, id_proyecto: str, datos: Dict[str, Any]):
        return guardar_proyectos.actualizar(id_proyecto, datos)

    def eliminar(self, id_proyecto: str):
        return guardar_proyectos.eliminar(id_proyecto)

    # asociaciones
    def semilleros(self, id_proyecto: str):
        return guardar_proyectos.obtener_semilleros(id_proyecto)

    def asociar_semilleros(self, id_proyecto: str, ids: List[str]):
        return guardar_proyectos.asociar_semilleros(id_proyecto, ids)

    def coinvestigadores(self, id_proyecto: str):
        return guardar_proyectos.obtener_coinvestigadores(id_proyecto)

    def asociar_coinvestigadores(self, id_proyecto: str, ids: List[str]):
        return guardar_proyectos.asociar_coinvestigadores(id_proyecto, ids)

    def estudiantes(self, id_proyecto: str):
        return guardar_proyectos.obtener_estudiantes(id_proyecto)

    def asociar_estudiantes(self, id_proyecto: str, ids: List[str]):
        return guardar_proyectos.asociar_estudiantes(id_proyecto, ids)

    def grupos(self, id_proyecto: str):
        return guardar_proyectos.obtener_grupos(id_proyecto)

    def asociar_grupos(self, id_proyecto: str, ids: List[int]):
        return guardar_proyectos.asociar_grupos(id_proyecto, ids)

    # ODS
    def catalogo_ods(self):
        return guardar_proyectos.listar_catalogo_ods()

    def ods(self, id_proyecto: str):
        return guardar_proyectos.obtener_ods(id_proyecto)

    def asociar_ods(self, id_proyecto: str, nombres: List[str]):
        return guardar_proyectos.asociar_ods(id_proyecto, nombres)

    # líneas de investigación
    def catalogo_lineas(self):
        return guardar_proyectos.listar_catalogo_lineas()

    def lineas(self, id_proyecto: str):
        return guardar_proyectos.obtener_lineas(id_proyecto)

    def asociar_lineas(self, id_proyecto: str, nombres: List[str]):
        return guardar_proyectos.asociar_lineas(id_proyecto, nombres)

    # financiadores
    def catalogo_financiadores(self):
        return guardar_proyectos.listar_catalogo_financiadores()

    def crear_financiador(self, nombre: str):
        return guardar_proyectos.crear_financiador(nombre)

    def financiadores(self, id_proyecto: str):
        return guardar_proyectos.obtener_financiadores(id_proyecto)

    def asociar_financiadores(self, id_proyecto: str, financiadores: List[Dict[str, Any]]):
        return guardar_proyectos.asociar_financiadores(id_proyecto, financiadores)

    # impactos (sección 13)
    def catalogo_tipos_impacto(self):
        return guardar_proyectos.listar_catalogo_impactos()

    def impactos(self, id_proyecto: str):
        return guardar_proyectos.obtener_impactos(id_proyecto)

    def asociar_impactos(self, id_proyecto: str, impactos: List[Dict[str, Any]]):
        return guardar_proyectos.asociar_impactos(id_proyecto, impactos)

    # proyectos curriculares vinculados
    def proyectos_curriculares(self, id_proyecto: str):
        return guardar_proyectos.obtener_proyectos_curriculares(id_proyecto)

    def asociar_proyectos_curriculares(self, id_proyecto: str, ids: List[int]):
        return guardar_proyectos.asociar_proyectos_curriculares(id_proyecto, ids)

    # informes parciales
    def informes_por_proyecto(self, id_proyecto: str):
        return guardar_informes.obtener_por_proyecto(id_proyecto)

    def actualizar_informe(self, id_informe: str, datos: Dict[str, Any]):
        return guardar_informes.actualizar(id_informe, datos)

    def sincronizar_informes(self, id_proyecto: str, inicio: str, fin: str):
        return guardar_informes.sincronizar_por_fechas(id_proyecto, inicio, fin)

    # productos del proyecto
    def productos_esperados(self, id_proyecto: str):
        return guardar_tipos.obtener_productos_esperados(id_proyecto)

    def guardar_productos_esperados(self, id_proyecto: str, productos: List[Dict[str, Any]]):
        return guardar_tipos.guardar_productos_esperados(id_proyecto, productos)

    def productos_entregados(self, id_proyecto: str):
        return guardar_tipos.obtener_productos_entregados(id_proyecto)

    def guardar_productos_entregados(self, id_proyecto: str, productos: List[Dict[str, Any]]):
        return guardar_tipos.guardar_productos_entregados(id_proyecto, productos)
