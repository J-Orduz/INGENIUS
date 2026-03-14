import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection

class GuardarGrupLac:
    def __init__(self):
        self.connection = None
        self.cursor = None
        self.id_grupo_actual = None
        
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
    
    def limpiar_texto(self, texto):
        """Limpia y normaliza el texto para la BD"""
        if pd.isna(texto) or texto is None:
            return ""
        texto = str(texto)
        texto = unidecode(texto)
        texto = re.sub(r'[^\w\s\-.,;:()]', '', texto)
        return texto.strip()
    
    def guardar_grupo_simple(self, datos_grupo):
        """
        Guarda SOLO los campos esenciales del grupo:
        - nombre_grupo
        - director
        - clasificacion
        - lineas_investigacion
        Los demás campos se dejan con valores por defecto
        """
        try:
            # Verificar que tenemos al menos el nombre del grupo
            if not datos_grupo.get('nombre_grupo'):
                print("  Error: No se puede guardar grupo sin nombre")
                return None
            
            # Verificar si el grupo ya existe (para no duplicar)
            query_check = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE nombre_grupo = %s"
            self.cursor.execute(query_check, (datos_grupo['nombre_grupo'],))
            existente = self.cursor.fetchone()
            
            if existente:
                print(f"  El grupo '{datos_grupo['nombre_grupo']}' ya existe con ID: {existente['id_grupo']}")
                self.id_grupo_actual = existente['id_grupo']
                return self.id_grupo_actual
            
            # Si no existe, insertar nuevo grupo SOLO con los campos disponibles
            query = """
                INSERT INTO GRUPOINVESTIGACION 
                (id_proyecto, cod_minciencias, nombre_grupo, sigla, director, 
                 clasificacion, lineas_investigacion, num_proyectos_recursos_internos, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Valores por defecto para campos obligatorios pero no disponibles
            valores = (
                1,  # id_proyecto por defecto (asegúrate de que exista un proyecto con ID=1)
                datos_grupo.get('cod_minciencias', 'SIN_CODIGO'),
                self.limpiar_texto(datos_grupo.get('nombre_grupo', '')),
                self.limpiar_texto(datos_grupo.get('sigla', datos_grupo.get('nombre_grupo', '')[:20])),  # Usar nombre como sigla si no hay
                self.limpiar_texto(datos_grupo.get('director', 'SIN DIRECTOR')),
                self.limpiar_texto(datos_grupo.get('clasificacion', 'No reconocido')),
                self.limpiar_texto(datos_grupo.get('lineas_investigacion', 'SIN LINEAS')),
                0,  # num_proyectos_recursos_internos por defecto
                1   # estado activo
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            self.id_grupo_actual = self.cursor.lastrowid
            print(f"  Grupo guardado correctamente con ID: {self.id_grupo_actual}")
            print(f"    - Nombre: {datos_grupo.get('nombre_grupo', '')}")
            print(f"    - Director: {datos_grupo.get('director', 'SIN DIRECTOR')}")
            print(f"    - Clasificación: {datos_grupo.get('clasificacion', 'No reconocido')}")
            return self.id_grupo_actual
            
        except Exception as e:
            print(f"Error al guardar grupo: {e}")
            self.connection.rollback()
            return None
    
    def procesar_archivo_excel(self, ruta_archivo, url_index):
        """
        Procesa un archivo Excel y extrae SOLO la información básica del grupo
        """
        try:
            print(f"\nProcesando archivo: {os.path.basename(ruta_archivo)}")
            
            # Cargar el libro de Excel
            excel_data = pd.ExcelFile(ruta_archivo)
            
            # Extraer nombre del grupo del nombre del archivo
            nombre_archivo = os.path.basename(ruta_archivo)
            # Formato esperado: "1. Nombre Grupo.xlsx"
            try:
                grupo = nombre_archivo.split('. ', 1)[1].replace('.xlsx', '')
            except:
                grupo = nombre_archivo.replace('.xlsx', '')
            
            # Datos del grupo a llenar (solo campos esenciales)
            datos_grupo = {
                'nombre_grupo': grupo,
                'director': '',
                'clasificacion': '',
                'lineas_investigacion': ''
            }
            
            # Procesar cada hoja del Excel para buscar información relevante
            for hoja in excel_data.sheet_names:
                try:
                    df = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)
                    
                    # Identificar el tipo de datos por el título de la hoja
                    if 'Datos básicos' in hoja:
                        self.procesar_datos_basicos(df, datos_grupo)
                    elif 'Líneas de investigación' in hoja:
                        self.procesar_lineas_investigacion(df, datos_grupo)
                except Exception as e:
                    print(f"  Error procesando hoja {hoja}: {e}")
                    continue
            
            # Guardar el grupo con la información recopilada
            print(f"  Datos recopilados:")
            print(f"    - Director: {datos_grupo.get('director', 'No encontrado')}")
            print(f"    - Clasificación: {datos_grupo.get('clasificacion', 'No encontrado')}")
            print(f"    - Líneas: {datos_grupo.get('lineas_investigacion', 'No encontrado')[:50]}...")
            
            self.guardar_grupo_simple(datos_grupo)
                
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
    
    def procesar_datos_basicos(self, df, datos_grupo):
        """Procesa la hoja de datos básicos para extraer director y clasificación"""
        try:
            for index, row in df.iterrows():
                texto = str(row[0]) if pd.notna(row[0]) else ""
                
                # Buscar director (Líder)
                if 'Líder' in texto and index + 1 < len(df):
                    valor_director = df.iloc[index + 1, 0]
                    if pd.notna(valor_director):
                        datos_grupo['director'] = self.limpiar_texto(valor_director)
                
                # Buscar clasificación
                elif 'Clasificación' in texto and index + 1 < len(df):
                    valor_clasificacion = df.iloc[index + 1, 0]
                    if pd.notna(valor_clasificacion):
                        clasificacion = self.limpiar_texto(valor_clasificacion)
                        # Si es muy larga, probablemente no es la clasificación
                        if len(clasificacion) < 10:
                            datos_grupo['clasificacion'] = clasificacion
                        else:
                            datos_grupo['clasificacion'] = "No reconocido"
                        
        except Exception as e:
            print(f"Error procesando datos básicos: {e}")
    
    def procesar_lineas_investigacion(self, df, datos_grupo):
        """Procesa la hoja de líneas de investigación"""
        try:
            lineas = []
            for index, row in df.iterrows():
                texto = str(row[0]) if pd.notna(row[0]) else ""
                if texto and texto not in ['Líneas de investigación declaradas por el grupo', 'CHULO']:
                    if len(texto) > 3:  # Ignorar textos muy cortos
                        lineas.append(self.limpiar_texto(texto))
            
            if lineas:
                datos_grupo['lineas_investigacion'] = '; '.join(lineas)[:100]  # Limitar a 100 caracteres
            else:
                datos_grupo['lineas_investigacion'] = "SIN LINEAS REGISTRADAS"
            
        except Exception as e:
            print(f"Error procesando líneas de investigación: {e}")
            datos_grupo['lineas_investigacion'] = "SIN LINEAS REGISTRADAS"


# Función principal para ser llamada desde extractor.py
def guardar_datos_grupLac(ruta_archivo_excel, url_index):
    """
    Función principal que será llamada desde extractor.py
    Guarda SOLO la información básica del grupo en la BD
    """
    guardar = GuardarGrupLac()
    
    try:
        print(f"  Conectando a base de datos...")
        if guardar.conectar_bd():
            print(f"  Conexión exitosa, procesando datos...")
            guardar.procesar_archivo_excel(ruta_archivo_excel, url_index)
            print(f"  Proceso completado para {os.path.basename(ruta_archivo_excel)}")
        else:
            print("  Error: No se pudo conectar a la base de datos")
            print("  Verifica que MySQL esté corriendo y la contraseña sea correcta")
    except Exception as e:
        print(f"  Error en guardar_datos_grupLac: {e}")
    finally:
        guardar.cerrar_conexion()
        print(f"  Conexión cerrada")


# Para pruebas independientes
if __name__ == "__main__":
    # Probar conexión
    from connection import test_connection
    test_connection()