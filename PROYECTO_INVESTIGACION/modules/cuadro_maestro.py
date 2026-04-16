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
    
    def obtener_cuadro_maestro_por_proyecto(self, id_proyecto: int):
        """
        Obtiene el cuadro maestro para todos los grupos de un proyecto curricular específico
        Retorna una lista de diccionarios con los datos de cada grupo del proyecto
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            # Primero obtener el nombre del proyecto
            query_proyecto = """
                SELECT nombre_proyecto
                FROM PROYECTOS_CURRICULARES
                WHERE id_proyecto = %s
            """
            self.cursor.execute(query_proyecto, (id_proyecto,))
            proyecto_info = self.cursor.fetchone()
            
            if not proyecto_info:
                print(f"No se encontró el proyecto con ID: {id_proyecto}")
                return None
            
            # Consulta para obtener los datos de cada grupo del proyecto
            query = """
                SELECT 
                    g.id_grupo,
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
                WHERE g.id_proyecto = %s
                ORDER BY g.nombre_grupo
            """
            
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            
            if not resultados:
                return {
                    'id_proyecto': id_proyecto,
                    'nombre_proyecto': proyecto_info['nombre_proyecto'],
                    'total_grupos': 0,
                    'grupos': []
                }
            
            # Procesar los resultados para cada grupo
            grupos = []
            totales = {
                'articulos_nacionales': 0,
                'articulos_internacionales': 0,
                'libros_capitulos': 0,
                'software': 0,
                'total_productos': 0
            }
            
            for row in resultados:
                libros_capitulos = row['libros'] + row['capitulos']
                total_productos = (row['articulos_nacionales'] + 
                                row['articulos_internacionales'] + 
                                libros_capitulos + 
                                row['software'])
                
                grupo_data = {
                    'id_grupo': row['id_grupo'],
                    'nombre_grupo': row['nombre_grupo'],
                    'cod_minciencias': row['cod_minciencias'] or '',
                    'clasificacion': row['clasificacion'],
                    'num_proyectos_recursos_internos': 0,  # Pendiente
                    'articulos_nacionales': row['articulos_nacionales'],
                    'articulos_internacionales': row['articulos_internacionales'],
                    'libros_capitulos': libros_capitulos,
                    'software': row['software'],
                    'total_productos': total_productos
                }
                grupos.append(grupo_data)
                
                # Acumular totales
                totales['articulos_nacionales'] += row['articulos_nacionales']
                totales['articulos_internacionales'] += row['articulos_internacionales']
                totales['libros_capitulos'] += libros_capitulos
                totales['software'] += row['software']
                totales['total_productos'] += total_productos
            
            return {
                'id_proyecto': id_proyecto,
                'nombre_proyecto': proyecto_info['nombre_proyecto'],
                'total_grupos': len(grupos),
                'grupos': grupos,
                'totales': totales
            }
            
        except Exception as e:
            print(f"Error obteniendo cuadro maestro por proyecto {id_proyecto}: {e}")
            return None
        finally:
            self.cerrar_conexion()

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
    

    def exportar_cuadro_maestro_proyecto_a_excel(self, id_proyecto: int, ruta_destino: str):
        """
        Exporta el cuadro maestro de un proyecto específico a un archivo Excel
        Incluye todos los grupos del proyecto con sus indicadores
        """
        try:
            datos = self.obtener_cuadro_maestro_por_proyecto(id_proyecto)
            
            if not datos or datos['total_grupos'] == 0:
                print(f"No hay datos para exportar del proyecto {id_proyecto}")
                return False
            
            # Crear DataFrame con los datos de los grupos
            df_grupos = pd.DataFrame(datos['grupos'])

            # ELIMINAR la columna 'id_grupo' si existe
            if 'id_grupo' in df_grupos.columns:
                df_grupos = df_grupos.drop(columns=['id_grupo'])
            
            # Renombrar columnas para mejor presentación
            df_grupos = df_grupos.rename(columns={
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
            
            # Exportar a Excel con múltiples hojas
            with pd.ExcelWriter(ruta_destino, engine='openpyxl') as writer:
                # Hoja de resumen del proyecto
                df_resumen = pd.DataFrame([{
                    'PROYECTO': datos['nombre_proyecto'],
                    'TOTAL GRUPOS': datos['total_grupos'],
                    'TOTAL ARTÍCULOS NACIONALES': datos['totales']['articulos_nacionales'],
                    'TOTAL ARTÍCULOS INTERNACIONALES': datos['totales']['articulos_internacionales'],
                    'TOTAL LIBROS Y CAPÍTULOS': datos['totales']['libros_capitulos'],
                    'TOTAL SOFTWARE Y PATENTES': datos['totales']['software'],
                    'TOTAL PRODUCTOS': datos['totales']['total_productos']
                }])
                df_resumen.to_excel(writer, sheet_name='Resumen', index=False)
                
                # Hoja de grupos
                df_grupos.to_excel(writer, sheet_name='Grupos', index=False)
                
            
            print(f"Cuadro maestro del proyecto exportado exitosamente a: {ruta_destino}")
            return True
            
        except Exception as e:
            print(f"Error exportando cuadro maestro del proyecto a Excel: {e}")
            return False
    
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

    def obtener_proyectos_con_total_grupos(self):
        """
        Obtiene todos los proyectos curriculares con el total de grupos asociados a cada uno
        Retorna una lista de diccionarios con id_proyecto, nombre_proyecto y total_grupos
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return []
            
            query = """
                SELECT 
                    p.id_proyecto,
                    p.nombre_proyecto,
                    COUNT(g.id_grupo) AS total_grupos
                FROM PROYECTOS_CURRICULARES p
                LEFT JOIN GRUPOINVESTIGACION g ON g.id_proyecto = p.id_proyecto
                GROUP BY p.id_proyecto, p.nombre_proyecto
                ORDER BY p.nombre_proyecto
            """
            
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            
            proyectos = []
            for row in resultados:
                proyectos.append({
                    'id_proyecto': row['id_proyecto'],
                    'nombre_proyecto': row['nombre_proyecto'],
                    'total_grupos': row['total_grupos']
                })
            
            return proyectos
            
        except Exception as e:
            print(f"Error obteniendo proyectos con total de grupos: {e}")
            return []
        finally:
            self.cerrar_conexion()


# Función principal para ser llamada desde la interfaz
def obtener_cuadro_maestro_por_proyecto(id_proyecto: int):
    """Función global para obtener el cuadro maestro de un proyecto con todos sus grupos"""
    cm = CuadroMaestro()
    return cm.obtener_cuadro_maestro_por_proyecto(id_proyecto)

def exportar_cuadro_maestro_proyecto_a_excel(id_proyecto: int, ruta_destino: str):
    """Función global para exportar el cuadro maestro de un proyecto a Excel"""
    cm = CuadroMaestro()
    return cm.exportar_cuadro_maestro_proyecto_a_excel(id_proyecto, ruta_destino)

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

def obtener_proyectos_con_total_grupos():
    """Función global para obtener proyectos con su total de grupos"""
    cm = CuadroMaestro()
    return cm.obtener_proyectos_con_total_grupos()