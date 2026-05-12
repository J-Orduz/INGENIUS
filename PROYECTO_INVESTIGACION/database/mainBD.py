import os
import sys
from database import (
    guardar_grupo,
    guardar_articulo,
    guardar_cap_libro,
    guardar_eventos_cientificos,
    guardar_libro,
    guardar_prototipo,
    guardar_software,
    guardar_trabajo_dirigido
)

def procesar_excel_completo(ruta_archivo_excel, url_index, info_adicional_grupo=None):
    """Función principal que orquesta el guardado de todos los datos"""
    print(f"\n=== Procesando todos los datos del grupo ===")

    if info_adicional_grupo is None:
        info_adicional_grupo = {}
    
    # Primero el grupo (necesario para obtener el ID que usarán los demás)
    guardar_grupo.procesar(ruta_archivo_excel, url_index, info_adicional_grupo)
    
    # Luego todos los productos
    guardar_articulo.procesar(ruta_archivo_excel, url_index)
    guardar_cap_libro.procesar(ruta_archivo_excel, url_index)
    guardar_eventos_cientificos.procesar(ruta_archivo_excel, url_index)
    guardar_libro.procesar(ruta_archivo_excel, url_index)
    guardar_prototipo.procesar(ruta_archivo_excel, url_index)
    guardar_software.procesar(ruta_archivo_excel, url_index)
    guardar_trabajo_dirigido.procesar(ruta_archivo_excel, url_index)
    
    print(f"=== Procesamiento completado ===\n")

def procesar_excel_completo_con_estadisticas(ruta_archivo_excel, url_index, info_adicional_grupo=None, grupo_existia=False):
    """
    Procesa un Excel y devuelve estadísticas de cuántos productos se agregaron
    """
    if info_adicional_grupo is None:
        info_adicional_grupo = {}
    
    # Guardar grupo
    guardar_grupo.procesar(ruta_archivo_excel, url_index, info_adicional_grupo)
    
    # Inicializar estadísticas
    estadisticas = {
        'grupo_creado': not grupo_existia,
        'nuevos_productos': {
            'articulos': 0,
            'libros': 0,
            'capitulos': 0,
            'software': 0,
            'prototipos': 0,
            'trabajos_dirigidos': 0,
            'eventos_cientificos': 0
        },
        'total_nuevos': 0
    }
    
    # Cada función retorna el número de productos NUEVOS
    # Usar get con valor por defecto 0 por si acaso retorna None
    articulos_nuevos = guardar_articulo.procesar_con_estadisticas(ruta_archivo_excel, url_index) or 0
    capitulos_nuevos = guardar_cap_libro.procesar_con_estadisticas(ruta_archivo_excel, url_index) or 0
    eventos_nuevos = guardar_eventos_cientificos.procesar_con_estadisticas(ruta_archivo_excel, url_index) or 0
    libros_nuevos = guardar_libro.procesar_con_estadisticas(ruta_archivo_excel, url_index) or 0
    prototipos_nuevos = guardar_prototipo.procesar_con_estadisticas(ruta_archivo_excel, url_index) or 0
    software_nuevos = guardar_software.procesar_con_estadisticas(ruta_archivo_excel, url_index) or 0
    trabajos_nuevos = guardar_trabajo_dirigido.procesar_con_estadisticas(ruta_archivo_excel, url_index) or 0

    estadisticas['nuevos_productos']['articulos'] = articulos_nuevos
    estadisticas['nuevos_productos']['capitulos'] = capitulos_nuevos
    estadisticas['nuevos_productos']['eventos_cientificos'] = eventos_nuevos
    estadisticas['nuevos_productos']['libros'] = libros_nuevos
    estadisticas['nuevos_productos']['prototipos'] = prototipos_nuevos
    estadisticas['nuevos_productos']['software'] = software_nuevos
    estadisticas['nuevos_productos']['trabajos_dirigidos'] = trabajos_nuevos
    
    # Calcular total
    estadisticas['total_nuevos'] = sum(estadisticas['nuevos_productos'].values())
    
    return estadisticas