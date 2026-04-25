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
    
    # Contar productos antes de guardar
    from database.connection import get_connection
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Guardar grupo
    guardar_grupo.procesar(ruta_archivo_excel, url_index, info_adicional_grupo)
    
    estadisticas = {
        'grupo_creado': not grupo_existia,
        'nuevos_productos': {},
        'total_nuevos': 0
    }
    
    # Guardar productos (cada función ya maneja duplicados internamente)
    guardar_articulo.procesar(ruta_archivo_excel, url_index)
    guardar_cap_libro.procesar(ruta_archivo_excel, url_index)
    guardar_eventos_cientificos.procesar(ruta_archivo_excel, url_index)
    guardar_libro.procesar(ruta_archivo_excel, url_index)
    guardar_prototipo.procesar(ruta_archivo_excel, url_index)
    guardar_software.procesar(ruta_archivo_excel, url_index)
    guardar_trabajo_dirigido.procesar(ruta_archivo_excel, url_index)
    
    cursor.close()
    conn.close()
    
    return estadisticas