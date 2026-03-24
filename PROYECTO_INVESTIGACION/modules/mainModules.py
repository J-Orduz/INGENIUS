import sys
import os
import cuadro_maestro
import clasificador_issn

def pruebaCuadroMaestro():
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

def pruebaClasificadorISSN(issn_prueba):
    
    print(f"Buscando información para ISSN: {issn_prueba}")
    print("-" * 50)
    
    info = clasificador_issn.obtener_info_por_issn(issn_prueba)
    
    if info:
        print(f"Revista: {info['nombre']}")
        print(f"Tipo: {info['tipo']}")
        print(f"Clasificación: {info['clasificacion']}")
        if info['anio_vigencia']:
            print(f"Año de vigencia: {info['anio_vigencia']}")
        if info['fecha_vigencia']:
            print(f"Vigencia: {info['fecha_vigencia']}")
    else:
        print("No se encontró información para este ISSN")

def main():
    #Prueba del cuadro maestro
    pruebaCuadroMaestro()

    #Prueba del clasificador issn
    issn = "2323-0134"
    pruebaClasificadorISSN(issn) #Obtiene toda la informaxión de la revista
    print("\nSolo vigencia: "+clasificador_issn.obtener_clasificacion_por_issn(issn))
    print("Solo nombre: "+clasificador_issn.obtener_nombre_por_issn(issn))


if __name__ == "__main__":
    main()