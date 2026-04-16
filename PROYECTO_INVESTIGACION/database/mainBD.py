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

# Para usar directamente (pruebas)
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ruta_excel = sys.argv[1]
        url_index = sys.argv[2] if len(sys.argv) > 2 else 1
        procesar_excel_completo(ruta_excel, url_index)