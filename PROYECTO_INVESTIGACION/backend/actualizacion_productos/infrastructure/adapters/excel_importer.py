"""Adaptador que implementa ImportadorExcelGrupo con los guardar_* existentes.
Vive en infrastructure, por eso puede importar pandas/MySQL. La application
solo conoce el puerto.
"""

from backend.actualizacion_productos.infrastructure.adapters import (
    guardar_articulo,
    guardar_cap_libro,
    guardar_eventos_cientificos,
    guardar_grupo,
    guardar_libro,
    guardar_prototipo,
    guardar_software,
    guardar_trabajo_dirigido,
)

class ExcelGrupoImporter:
    def procesar_completo(self, ruta_excel: str, url_index: int, info_grupo: dict) -> None:
        print("\n=== Procesando todos los datos del grupo ===")
        guardar_grupo.procesar(ruta_excel, url_index, info_grupo)
        guardar_articulo.procesar(ruta_excel, url_index)
        guardar_cap_libro.procesar(ruta_excel, url_index)
        guardar_eventos_cientificos.procesar(ruta_excel, url_index)
        guardar_libro.procesar(ruta_excel, url_index)
        guardar_prototipo.procesar(ruta_excel, url_index)
        guardar_software.procesar(ruta_excel, url_index)
        guardar_trabajo_dirigido.procesar(ruta_excel, url_index)
        print("=== Procesamiento completado ===\n")

    def procesar_con_estadisticas(
        self, ruta_excel: str, url_index: int, info_grupo: dict, grupo_existia: bool
    ) -> dict:
        res_grupo = guardar_grupo.procesar(ruta_excel, url_index, info_grupo) or {}
        creado = res_grupo.get("creado")
        estadisticas = {
            "id_grupo": res_grupo.get("id_grupo"),
            "grupo_creado": creado is True,
            "existia": creado is False,
            "nuevos_productos": {
                "articulos": guardar_articulo.procesar_con_estadisticas(ruta_excel, url_index) or 0,
                "capitulos": guardar_cap_libro.procesar_con_estadisticas(ruta_excel, url_index) or 0,
                "eventos_cientificos": guardar_eventos_cientificos.procesar_con_estadisticas(ruta_excel, url_index) or 0,
                "libros": guardar_libro.procesar_con_estadisticas(ruta_excel, url_index) or 0,
                "prototipos": guardar_prototipo.procesar_con_estadisticas(ruta_excel, url_index) or 0,
                "software": guardar_software.procesar_con_estadisticas(ruta_excel, url_index) or 0,
                "trabajos_dirigidos": guardar_trabajo_dirigido.procesar_con_estadisticas(ruta_excel, url_index) or 0,
            },
            "total_nuevos": 0,
        }
        estadisticas["total_nuevos"] = sum(estadisticas["nuevos_productos"].values())
        if creado is None:
            estadisticas["error_bd"] = res_grupo.get("error") or "No se pudo guardar el grupo en la base de datos"
        return estadisticas
