import sys
import os
import cuadro_maestro
import clasificador_issn
import productividad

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


def pruebaProductividad():
    print("=== Módulo de Productividad ===\n")
    
    # Ejemplo 1: Consultar todos los grupos
    # print("1. Grupos de investigación:")
    # grupos = productividad.obtener_grupos()
    # for g in grupos[:5]:
    #     print(f"   - {g['nombre_grupo']}")
    #     print(f"   proyecto: {g['proyecto']}")
    #     print(f"   director: {g['director']}")
    #     print(f"   cod_minciencias: {g['cod_minciencias']}")
    #     print(f"   sigla: {g['sigla']}")
    #     print(f"   clasificacion: {g['clasificacion']}")
    
    # Ejemplo 2: Consultar productos por filtros
    print("\n2. Consulta de productos filtrados:")
    
    #campos para el filtrado: poryecto, nombre_proyecto, grupo, nombre_grupo, tipo_producto, anio, anio_inicio, anio_fin, nombre_producto
    filtros = {
        #'proyecto': 'ingenieria de sistemas',
        'issn': '19003102',
        #'nombre_grupo': 'DISENO, MODELAMIENTO Y SIMULACION',
        #'anio': 2005,
        #'anio_inicio': 2020,
        #'anio_fin': 2025
        #'tipo_producto': 'ARTICULOS',
        #'clasificacion': 'RINI'
        #'nombre_producto': 'humano'
        
    }
    
    # Ya funciona el filtro de issn solo, falta probar con otros filtros y combinaciones

    resultados = productividad.consultar_productividad(filtros)
    
    if resultados and resultados['tipo'] == 'grupos_con_productos':
        print(f"   Total grupos: {resultados['total_grupos']}")
        print(f"   Total productos: {resultados['total_productos']}")
        print("\n   Resumen por grupo:")
        for grupo in resultados['datos'][:10]:  # Mostrar solo primeros 5
            print(f"     - {grupo['nombre_grupo']}:")
            for key, value in grupo.items():
                if key not in ['nombre_grupo', 'cod_minciencias', 'proyecto']:
                    print(f"        * {key}: {value}")


    if resultados and resultados['tipo'] == 'agrupado_por_tipo':
        print(f"   Grupo: {resultados['grupo']}")
        print(f"   Total productos: {resultados['total_productos']}")
        print("\n   Resumen por tipo:")
        for item in resultados['datos']:
            print(f"     - {item['tipo_producto']}: {item['cantidad']}")
    elif resultados and resultados['tipo'] == 'lista_productos':
        print(f"   Se encontraron {resultados['total']} productos")
        for r in resultados['datos'][:10]:
            print(f"     - {r['tipo_producto']}: {r['nombre_producto']} ({r['anio']})")
    else:
        print("   No se encontraron resultados")
    
    # Ejemplo 3: Exportar a Excel
    if resultados and resultados['datos']:
        ruta_salida = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Productividad_Prueba.xlsx")
        productividad.exportar_resultados(resultados, ruta_salida)


def main():
    #Prueba del cuadro maestro
    #pruebaCuadroMaestro()

    #Prueba del clasificador issn
    # issn = "2323-0134"
    # pruebaClasificadorISSN(issn) #Obtiene toda la informaxión de la revista
    # print("\nSolo vigencia: "+clasificador_issn.obtener_clasificacion_por_issn(issn))
    # print("Solo nombre: "+clasificador_issn.obtener_nombre_por_issn(issn))

    #Prueba de la productividad
    pruebaProductividad()


if __name__ == "__main__":
    main()