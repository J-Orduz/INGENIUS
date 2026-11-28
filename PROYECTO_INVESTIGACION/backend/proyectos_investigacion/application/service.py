"""Orquestación del agregado proyecto de investigación."""

from typing import Any, Dict, List, Optional
from backend.novedades.domain.ports import NovedadRepository
from backend.proyectos_investigacion.domain import entities
from backend.proyectos_investigacion.domain.ports import (
    AlertaSincronizador,
    ExtractorProyectoPDF,
    InformeParcialRepository,
    ProductoProyectoRepository,
    ProyectoInvestigacionRepository,
)
from backend.shared.domain.errors import ValidationError

class ProyectoInvestigacionService:
    def __init__(
        self,
        repository: ProyectoInvestigacionRepository,
        informes: InformeParcialRepository,
        productos: ProductoProyectoRepository,
        novedades: NovedadRepository,
        extractor_pdf: ExtractorProyectoPDF,
        alertas: Optional[AlertaSincronizador] = None,
    ):
        self.repository = repository
        self.informes = informes
        self.productos = productos
        self.novedades = novedades
        self.extractor_pdf = extractor_pdf
        self.alertas = alertas

    def _sincronizar_alertas(self, id_proyecto: str, fecha_finalizacion: Any) -> None:
        """Crea/ajusta las alertas del proyecto según su fecha de finalización e informes."""
        if not self.alertas:
            return
        try:
            informes = self.informes.informes_por_proyecto(id_proyecto) or []
            self.alertas.sincronizar_proyecto(id_proyecto, fecha_finalizacion, informes)
        except Exception as error:
            print(f"Advertencia sincronizando alertas del proyecto {id_proyecto}: {error}")

    # CRUD
    def listar(self):
        return self.repository.listar()

    def obtener(self, id_proyecto: str):
        return self.repository.obtener(id_proyecto)

    def obtener_detalle(self, id_proyecto: str) -> Optional[Dict[str, Any]]:
        proyecto = self.repository.obtener(id_proyecto)
        if not proyecto:
            return None
        proyecto["semilleros"] = self.repository.semilleros(id_proyecto)
        proyecto["coinvestigadores"] = self.repository.coinvestigadores(id_proyecto)
        proyecto["estudiantes"] = self.repository.estudiantes(id_proyecto)
        proyecto["grupos"] = self.repository.grupos(id_proyecto)
        proyecto["ods"] = self.repository.ods(id_proyecto)
        proyecto["lineas_investigacion"] = self.repository.lineas(id_proyecto)
        proyecto["financiadores"] = self.repository.financiadores(id_proyecto)
        proyecto["impactos"] = self.repository.impactos(id_proyecto)
        proyecto["proyectos_curriculares"] = self.repository.proyectos_curriculares(id_proyecto)
        proyecto["informes_parciales"] = self.informes.informes_por_proyecto(id_proyecto)
        proyecto["productos_esperados"] = self.productos.productos_esperados(id_proyecto)
        proyecto["productos_entregados"] = self.productos.productos_entregados(id_proyecto)
        proyecto["novedades"] = self.novedades.listar_por_proyecto(id_proyecto)
        return proyecto

    def crear(self, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            limpios = entities.validar_creacion(datos)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        resultado = self.repository.crear(limpios)
        if resultado.get("success"):
            datos_resp = resultado.get("data") or {}
            id_proyecto = datos_resp.get("id_proyecto_investigacion")
            if not id_proyecto:
                try:
                    for p in self.repository.listar():
                        if str(p.get("codigo", "")).lower() == str(limpios["codigo"]).lower():
                            id_proyecto = p.get("id_proyecto_investigacion")
                            break
                except Exception:
                    id_proyecto = None
            if id_proyecto:
                datos_resp["id_proyecto_investigacion"] = id_proyecto
                resultado["data"] = datos_resp
                try:
                    sync = self.informes.sincronizar_informes(
                        id_proyecto, limpios["fecha_inicio"], limpios["fecha_finalizacion"]
                    )
                    if not sync.get("success"):
                        print(f"Advertencia sincronizando informes del proyecto {id_proyecto}: {sync.get('error')}")
                except Exception as error:
                    print(f"Advertencia sincronizando informes del proyecto {id_proyecto}: {error}")
                # Genera las alertas de finalización e informes parciales.
                self._sincronizar_alertas(id_proyecto, limpios["fecha_finalizacion"])
        return resultado

    def actualizar(self, id_proyecto: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            limpios = entities.validar_actualizacion(datos)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        resultado = self.repository.actualizar(id_proyecto, limpios)
        if resultado.get("success") and ("fecha_inicio" in limpios or "fecha_finalizacion" in limpios):
            proyecto = self.repository.obtener(id_proyecto)
            if proyecto:
                self.informes.sincronizar_informes(
                    id_proyecto, str(proyecto["fecha_inicio"]), str(proyecto["fecha_finalizacion"])
                )
                # Re-sincroniza las alertas según la nueva fecha de finalización e informes.
                self._sincronizar_alertas(id_proyecto, proyecto["fecha_finalizacion"])
        return resultado

    def eliminar(self, id_proyecto: str) -> Dict[str, Any]:
        return self.repository.eliminar(id_proyecto)

    # asociaciones
    def semilleros(self, id_proyecto: str):
        return self.repository.semilleros(id_proyecto)

    def asociar_semilleros(self, id_proyecto: str, ids: List[str]) -> Dict[str, Any]:
        return self.repository.asociar_semilleros(id_proyecto, ids)

    def coinvestigadores(self, id_proyecto: str):
        return self.repository.coinvestigadores(id_proyecto)

    def asociar_coinvestigadores(self, id_proyecto: str, ids: List[str]) -> Dict[str, Any]:
        return self.repository.asociar_coinvestigadores(id_proyecto, ids)

    def estudiantes(self, id_proyecto: str):
        return self.repository.estudiantes(id_proyecto)

    def asociar_estudiantes(self, id_proyecto: str, ids: List[str]) -> Dict[str, Any]:
        return self.repository.asociar_estudiantes(id_proyecto, ids)

    def grupos(self, id_proyecto: str):
        return self.repository.grupos(id_proyecto)

    def asociar_grupos(self, id_proyecto: str, ids: List[int]) -> Dict[str, Any]:
        return self.repository.asociar_grupos(id_proyecto, ids)

    # ODS
    def catalogo_ods(self):
        return self.repository.catalogo_ods()

    def ods(self, id_proyecto: str):
        return self.repository.ods(id_proyecto)

    def asociar_ods(self, id_proyecto: str, nombres: List[str]) -> Dict[str, Any]:
        try:
            limpios = entities.validar_nombres_asociados(nombres, "ODS")
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.asociar_ods(id_proyecto, limpios)

    # líneas de investigación
    def catalogo_lineas(self):
        return self.repository.catalogo_lineas()

    def lineas(self, id_proyecto: str):
        return self.repository.lineas(id_proyecto)

    def asociar_lineas(self, id_proyecto: str, nombres: List[str]) -> Dict[str, Any]:
        try:
            limpios = entities.validar_nombres_asociados(nombres, "línea de investigación")
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.asociar_lineas(id_proyecto, limpios)

    # financiadores
    def catalogo_financiadores(self):
        return self.repository.catalogo_financiadores()

    def crear_financiador(self, nombre: str) -> Dict[str, Any]:
        try:
            limpio = entities.validar_nombres_asociados([nombre], "financiador")[0]
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.crear_financiador(limpio)

    def financiadores(self, id_proyecto: str):
        return self.repository.financiadores(id_proyecto)

    def asociar_financiadores(
        self, id_proyecto: str, financiadores: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        try:
            limpios = entities.validar_financiadores(financiadores)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.asociar_financiadores(id_proyecto, limpios)

    def catalogo_tipos_impacto(self):
        return self.repository.catalogo_tipos_impacto()

    def impactos(self, id_proyecto: str):
        return self.repository.impactos(id_proyecto)

    def asociar_impactos(self, id_proyecto: str, impactos: List[Dict[str, Any]]) -> Dict[str, Any]:
        try:
            limpios = entities.validar_impactos(impactos)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.asociar_impactos(id_proyecto, limpios)

    # proyectos curriculares vinculados
    def proyectos_curriculares(self, id_proyecto: str):
        return self.repository.proyectos_curriculares(id_proyecto)

    def asociar_proyectos_curriculares(self, id_proyecto: str, ids: List[int]) -> Dict[str, Any]:
        try:
            limpios = entities.validar_proyectos_curriculares(ids)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.repository.asociar_proyectos_curriculares(id_proyecto, limpios)

    # informes
    def informes_por_proyecto(self, id_proyecto: str):
        return self.informes.informes_por_proyecto(id_proyecto)

    def actualizar_informe(self, id_informe: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            limpios = entities.validar_informe(datos)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.informes.actualizar_informe(id_informe, limpios)

    # productos
    def productos_esperados(self, id_proyecto: str):
        return self.productos.productos_esperados(id_proyecto)

    def guardar_productos_esperados(
        self, id_proyecto: str, productos: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        try:
            entities.validar_productos_esperados(productos)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.productos.guardar_productos_esperados(id_proyecto, productos)

    def productos_entregados(self, id_proyecto: str):
        return self.productos.productos_entregados(id_proyecto)

    def guardar_productos_entregados(
        self, id_proyecto: str, productos: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        try:
            entities.validar_productos_entregados(productos)
        except ValidationError as error:
            return {"success": False, "error": str(error)}
        return self.productos.guardar_productos_entregados(id_proyecto, productos)

    # PDF (pre-carga, no guarda)
    def extraer_desde_pdf(self, pdf_bytes: bytes) -> Dict[str, Any]:
        datos = self.extractor_pdf.extraer(pdf_bytes)
        return {
            "nombre_proyecto": datos.get("nombre_proyecto") or None,
            "codigo": datos.get("codigo") or None,
            "fecha_inicio": datos.get("fecha_inicio") or None,
            "fecha_finalizacion": datos.get("fecha_finalizacion") or None,
            "convocatoria": datos.get("convocatoria") or None,
            "investigador_principal_nombre": datos.get("investigador_principal_nombre") or None,
            "coinvestigadores_nombres": datos.get("coinvestigadores_nombres") or [],
            "estudiantes_nombres": datos.get("estudiantes_nombres") or [],
            "grupos_nombres": datos.get("grupos_nombres") or [],
            "semilleros_nombres": datos.get("semilleros_nombres") or [],
            "productos_esperados": datos.get("productos_esperados") or [],
            "valor_total": datos.get("valor_total"),
            "resumen": datos.get("resumen") or None,
            "problema_investigacion": datos.get("problema_investigacion") or None,
            "pregunta_problema": datos.get("pregunta_problema") or None,
            "objetivo_general": datos.get("objetivo_general") or None,
            "tipo_proyecto": datos.get("tipo_proyecto") or None,
            "subtipo_proyecto": datos.get("subtipo_proyecto") or None,
            "ods_nombres": datos.get("ods_nombres") or [],
            "lineas_investigacion_nombres": datos.get("lineas_investigacion_nombres") or [],
            "financiadores": datos.get("financiadores") or [],
            "impactos": datos.get("impactos") or [],
        }
