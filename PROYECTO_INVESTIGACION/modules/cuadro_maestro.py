import sys
import os
import pandas as pd

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class CuadroMaestro:
    def __init__(self):
        self.connection = None
        self.cursor = None
        
    def conectar_bd(self):
        """Establece la conexión con la base de datos"""
        self.connection = get_connection()
        if self.connection:
            self.cursor = self.connection.cursor(dictionary=True)
            return True
        return False
    
    def cerrar_conexion(self):
        """Cierra la conexión con la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
    
    def obtener_cuadro_maestro(self):
        """
        Obtiene los datos del cuadro maestro para todos los grupos
        Retorna una lista de diccionarios con los datos
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return []
            
            # Consulta principal que obtiene todos los datos agregados por grupo
            query = """
                SELECT 
                    g.nombre_grupo,
                    g.cod_minciencias,
                    g.clasificacion,
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM ARTICULOS a 
                        WHERE a.id_grupo = g.id_grupo 
                        AND a.tipo_revista = 1
                    ), 0) AS articulos_nacionales,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM ARTICULOS a 
                        WHERE a.id_grupo = g.id_grupo 
                        AND a.tipo_revista = 2
                    ), 0) AS articulos_internacionales,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM LIBROS l 
                        WHERE l.id_grupo = g.id_grupo
                    ), 0) AS libros,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM CAPITULOS_LIBROS cl 
                        WHERE cl.id_grupo = g.id_grupo 
                    ), 0) AS capitulos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM SOFTWARE s 
                        WHERE s.id_grupo = g.id_grupo 
                    ), 0) AS software
                    
                FROM GRUPOINVESTIGACION g
                ORDER BY g.nombre_grupo
            """
            
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            
            # Procesar los resultados para calcular totales
            cuadro_maestro = []
            for row in resultados:
                # Calcular total de libros + capítulos
                libros_capitulos = row['libros'] + row['capitulos']
                
                # Calcular total de productos
                total_productos = (row['articulos_nacionales'] + 
                                  row['articulos_internacionales'] + 
                                  libros_capitulos + 
                                  row['software'])
                
                cuadro_maestro.append({
                    'nombre_grupo': row['nombre_grupo'],
                    'cod_minciencias': row['cod_minciencias'] or '',
                    'clasificacion': row['clasificacion'],
                    'num_proyectos_recursos_internos': 0,  # Pendiente
                    'articulos_nacionales': row['articulos_nacionales'],
                    'articulos_internacionales': row['articulos_internacionales'],
                    'libros_capitulos': libros_capitulos,
                    'software': row['software'],
                    'total_productos': total_productos
                })
            
            return cuadro_maestro
            
        except Exception as e:
            print(f"Error obteniendo cuadro maestro: {e}")
            return []
        finally:
            self.cerrar_conexion()
    
    def obtener_cuadro_maestro_grupo(self, id_grupo):
        """Obtiene los datos del cuadro maestro para un grupo específico """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            query = """
                SELECT 
                    g.nombre_grupo,
                    g.cod_minciencias,
                    g.clasificacion,
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM ARTICULOS a 
                        WHERE a.id_grupo = g.id_grupo 
                        AND a.tipo_revista = 1
                    ), 0) AS articulos_nacionales,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM ARTICULOS a 
                        WHERE a.id_grupo = g.id_grupo 
                        AND a.tipo_revista = 2
                    ), 0) AS articulos_internacionales,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM LIBROS l 
                        WHERE l.id_grupo = g.id_grupo 
                    ), 0) AS libros,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM CAPITULOS_LIBROS cl 
                        WHERE cl.id_grupo = g.id_grupo 
                    ), 0) AS capitulos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM SOFTWARE s 
                        WHERE s.id_grupo = g.id_grupo 
                    ), 0) AS software
                    
                FROM GRUPOINVESTIGACION g
                WHERE g.id_grupo = %s
            """
            
            self.cursor.execute(query, (id_grupo,))
            row = self.cursor.fetchone()
            
            if row:
                libros_capitulos = row['libros'] + row['capitulos']
                total_productos = (row['articulos_nacionales'] + 
                                  row['articulos_internacionales'] + 
                                  libros_capitulos + 
                                  row['software'])
                
                return {
                    'nombre_grupo': row['nombre_grupo'],
                    'cod_minciencias': row['cod_minciencias'] or '',
                    'clasificacion': row['clasificacion'],
                    'num_proyectos_recursos_internos': 0,
                    'articulos_nacionales': row['articulos_nacionales'],
                    'articulos_internacionales': row['articulos_internacionales'],
                    'libros_capitulos': libros_capitulos,
                    'software': row['software'],
                    'total_productos': total_productos
                }
            else:
                return None
                
        except Exception as e:
            print(f"Error obteniendo cuadro maestro para grupo {id_grupo}: {e}")
            return None
        finally:
            self.cerrar_conexion()
    
    def obtener_cuadro_maestro_dataframe(self):
        """
        Obtiene los datos del cuadro maestro como DataFrame de pandas
        Útil para exportar a Excel o CSV
        """
        datos = self.obtener_cuadro_maestro()
        if datos:
            df = pd.DataFrame(datos)
            # Renombrar columnas para mejor presentación
            df = df.rename(columns={
                'nombre_grupo': 'NOMBRE DEL GRUPO DE INVESTIGACIÓN',
                'cod_minciencias': 'CÓDIGO DEL GRUPO (MINCIENCIAS)',
                'clasificacion': 'CLASIFICACIÓN EN MINCIENCIAS',
                'num_proyectos_recursos_internos': 'NÚMERO DE PROYECTOS CON RECURSOS INTERNOS',
                'articulos_nacionales': 'NÚMERO DE ARTICULOS EN REVISTAS INDEXADAS NACIONALES',
                'articulos_internacionales': 'NÚMERO DE ARTICULOS EN REVISTAS INDEXADAS INTERNACIONALES',
                'libros_capitulos': 'NÚMERO DE LIBROS O CAPITULOS DE LIBROS DE INVESTIGACION',
                'software': 'NÚMERO DE PATENTES, DISEÑOS INDUSTRIALES O REGISTROS DE SOFTWARE',
                'total_productos': 'NÚMERO DE PRODUCTOS DE INVESTIGACIÓN TOTALES'
            })
            return df
        return pd.DataFrame()
    
    def exportar_a_excel(self, ruta_destino):
        """
        Exporta el cuadro maestro a un archivo Excel
        """
        try:
            df = self.obtener_cuadro_maestro_dataframe()
            if not df.empty:
                df.to_excel(ruta_destino, index=False, sheet_name='Cuadro Maestro')
                print(f"Cuadro maestro exportado exitosamente a: {ruta_destino}")
                return True
            else:
                print("No hay datos para exportar")
                return False
        except Exception as e:
            print(f"Error exportando a Excel: {e}")
            return False


# Función principal para ser llamada desde la interfaz o desde pruebas
def obtener_cuadro_maestro():
    """
    Función de alto nivel para obtener el cuadro maestro
    Retorna una lista de diccionarios
    """
    cm = CuadroMaestro()
    return cm.obtener_cuadro_maestro()


def obtener_cuadro_maestro_dataframe():
    """
    Función de alto nivel para obtener el cuadro maestro como DataFrame
    """
    cm = CuadroMaestro()
    return cm.obtener_cuadro_maestro_dataframe()


def exportar_cuadro_maestro(ruta_destino):
    """
    Función de alto nivel para exportar el cuadro maestro a Excel
    """
    cm = CuadroMaestro()
    return cm.exportar_a_excel(ruta_destino)


# Para pruebas independientes
if __name__ == "__main__":
    print("=== Generando Cuadro Maestro ===\n")
    
    # Probar obtención de datos
    cm = CuadroMaestro()
    datos = cm.obtener_cuadro_maestro()
    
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
        
        # Exportar a Excel
        ruta_salida = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                   "Excel_Generados", "Cuadro_Maestro.xlsx")
        cm.exportar_a_excel(ruta_salida)
    else:
        print("No se encontraron datos")