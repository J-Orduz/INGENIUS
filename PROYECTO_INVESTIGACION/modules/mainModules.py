import sys
import os
import cuadro_maestro

def main():
    print("=== Generando Cuadro Maestro ===\n")
    
    # Probar obtención de datos
    datos = cuadro_maestro.obtener_cuadro_maestro()
    
    if datos:
        print(f"Se encontraron {len(datos)} grupos de investigación\n")
        
        # Mostrar resumen
        print("Resumen del Cuadro Maestro:")
        print("-" * 100)
        print(f"{'Grupo':<40} {'Clasificación':<15} {'Art. Nac.':<10} {'Art. Int.':<10} {'Libros/Cap.':<12} {'Software':<10} {'Total':<10}")
        print("-" * 100)
        
        for grupo in datos:
            print(f"{grupo['nombre_grupo'][:38]:<40} "
                  f"{grupo['clasificacion']:<15} "
                  f"{grupo['articulos_nacionales']:<10} "
                  f"{grupo['articulos_internacionales']:<10} "
                  f"{grupo['libros_capitulos']:<12} "
                  f"{grupo['software']:<10} "
                  f"{grupo['total_productos']:<10}")
        
        # Exportar a Excel - Usar exportar_cuadro_maestro
        ruta_salida = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Cuadro_Maestro.xlsx")
        cuadro_maestro.exportar_cuadro_maestro(ruta_salida)
        print(f"\n✅ Cuadro Maestro exportado a: {ruta_salida}")
    else:
        print("No se encontraron datos")

if __name__ == "__main__":
    main()