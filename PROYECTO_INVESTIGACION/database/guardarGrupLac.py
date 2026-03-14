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
    
    def normalizar_texto(self, texto):
        """Normaliza el texto para comparaciones (quita acentos, mayúsculas)"""
        if pd.isna(texto) or texto is None:
            return ""
        texto = str(texto)
        texto = unidecode(texto)
        texto = texto.lower().strip()
        return texto
    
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
            print(f"    - Líneas: {datos_grupo.get('lineas_investigacion', 'SIN LINEAS')[:50]}...")
            return self.id_grupo_actual
            
        except Exception as e:
            print(f"Error al guardar grupo: {e}")
            self.connection.rollback()
            return None
    
    def procesar_archivo_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae SOLO la información básica del grupo"""
        try:
            print(f"\nProcesando archivo: {os.path.basename(ruta_archivo)}")
            
            # Verificar que el archivo existe
            if not os.path.exists(ruta_archivo):
                print(f"  ERROR: El archivo no existe: {ruta_archivo}")
                return
            
            # Cargar el libro de Excel
            excel_data = pd.ExcelFile(ruta_archivo)
            print(f"  Hojas encontradas: {excel_data.sheet_names}")
            
            # Extraer nombre del grupo del nombre del archivo
            nombre_archivo = os.path.basename(ruta_archivo)
            # Formato esperado: "1. Nombre Grupo.xlsx"
            try:
                grupo = nombre_archivo.split('. ', 1)[1].replace('.xlsx', '')
            except:
                grupo = nombre_archivo.replace('.xlsx', '')
            
            print(f"  Nombre del grupo extraído: {grupo}")
            
            # Datos del grupo a llenar (solo campos esenciales)
            datos_grupo = {
                'nombre_grupo': grupo,
                'sigla': '',
                'director': '',
                'clasificacion': '',
                'lineas_investigacion': ''
            }
            
            # Procesar cada hoja del Excel para buscar información relevante
            for hoja in excel_data.sheet_names:
                try:
                    hoja_normalizada = self.normalizar_texto(hoja)
                    print(f"  Procesando hoja: '{hoja}' (normalizada: '{hoja_normalizada}')")
                    
                    df = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)
                    print(f"    Filas en hoja: {len(df)}")
                    
                    # Mostrar las primeras filas para depuración
                    for i in range(min(3, len(df))):
                        valor = df.iloc[i, 0] if pd.notna(df.iloc[i, 0]) else 'VACÍA'
                        print(f"      Fila {i}: {str(valor)[:80]}...")
                    
                    # Identificar el tipo de datos por el título de la hoja (más flexible)
                    if ('datos' in hoja_normalizada and 'basicos' in hoja_normalizada) or 'datos basicos' in hoja_normalizada:
                        print(f"    → Procesando como DATOS BÁSICOS")
                        self.procesar_datos_basicos(df, datos_grupo)
                    
                    elif ('lineas' in hoja_normalizada and 'investigacion' in hoja_normalizada) or 'lineas de investigacion' in hoja_normalizada:
                        print(f"    → Procesando como LÍNEAS DE INVESTIGACIÓN")
                        self.procesar_lineas_investigacion(df, datos_grupo)
                    
                    else:
                        print(f"    → Hoja ignorada (no es Datos básicos ni Líneas)")
                        
                except Exception as e:
                    print(f"  Error procesando hoja {hoja}: {e}")
                    continue
            
            # Mostrar qué datos se recopilaron
            print(f"  Datos recopilados FINALES:")
            print(f"    - Director: '{datos_grupo.get('director', 'No encontrado')}'")
            print(f"    - Clasificación: '{datos_grupo.get('clasificacion', 'No encontrado')}'")
            print(f"    - Sigla: '{datos_grupo.get('sigla', 'No encontrado')}'")
            print(f"    - Líneas: '{datos_grupo.get('lineas_investigacion', 'No encontrado')[:50]}...'")
            
            # Guardar el grupo con la información recopilada
            self.guardar_grupo_simple(datos_grupo)
                
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_datos_basicos(self, df, datos_grupo):
        """Procesa la hoja de datos básicos para extraer director, clasificación y sigla"""
        try:
            print(f"    Buscando datos en hoja de {len(df)} filas...")
            
            for index, row in df.iterrows():
                texto = str(row[0]) if pd.notna(row[0]) else ""
                texto = texto.strip()
                
                if not texto:
                    continue
                
                texto_normalizado = self.normalizar_texto(texto)
                
                # Buscar director (Líder)
                if 'lider' in texto_normalizado:
                    print(f"      → Encontrado 'Líder' en fila {index}: '{texto[:50]}...'")
                    if index + 1 < len(df):
                        valor_director = df.iloc[index + 1, 0]
                        if pd.notna(valor_director):
                            datos_grupo['director'] = self.limpiar_texto(valor_director)
                            print(f"        ✓ Director guardado: '{datos_grupo['director']}'")
                
                # Buscar clasificación
                elif 'clasificacion' in texto_normalizado or 'clasificación' in texto_normalizado:
                    print(f"      → Encontrado 'Clasificación' en fila {index}: '{texto[:50]}...'")
                    if index + 1 < len(df):
                        valor_clasificacion = df.iloc[index + 1, 0]
                        if pd.notna(valor_clasificacion):
                            clasificacion = self.limpiar_texto(valor_clasificacion)
                            datos_grupo['clasificacion'] = clasificacion
                            print(f"        ✓ Clasificación guardada: '{clasificacion}'")
                
                # Buscar sigla
                elif 'sigla' in texto_normalizado or 'acronimo' in texto_normalizado or 'acrónimo' in texto_normalizado:
                    print(f"      → Encontrado 'Sigla/Acrónimo' en fila {index}: '{texto[:50]}...'")
                    if index + 1 < len(df):
                        valor_sigla = df.iloc[index + 1, 0]
                        if pd.notna(valor_sigla):
                            datos_grupo['sigla'] = self.limpiar_texto(valor_sigla)[:25]
                            print(f"        ✓ Sigla guardada: '{datos_grupo['sigla']}'")
                
                # Si no hemos encontrado sigla, buscar en las primeras filas
                if not datos_grupo.get('sigla') and index < 5:
                    # A veces la sigla está en paréntesis después del nombre
                    if '(' in texto and ')' in texto and len(texto) < 50:
                        import re
                        match = re.search(r'\(([^)]+)\)', texto)
                        if match:
                            posible_sigla = match.group(1)
                            if len(posible_sigla) < 15:  # Probablemente es una sigla
                                datos_grupo['sigla'] = self.limpiar_texto(posible_sigla)[:25]
                                print(f"        ✓ Posible sigla encontrada en paréntesis: '{datos_grupo['sigla']}'")
                                
        except Exception as e:
            print(f"Error procesando datos básicos: {e}")
    
    def procesar_lineas_investigacion(self, df, datos_grupo):
        """Procesa la hoja de líneas de investigación"""
        try:
            print(f"    Buscando líneas de investigación...")
            lineas = []
            inicio_procesamiento = False
            
            for index, row in df.iterrows():
                texto = str(row[0]) if pd.notna(row[0]) else ""
                texto = texto.strip()
                
                if not texto:
                    continue
                
                texto_normalizado = self.normalizar_texto(texto)
                
                # Empezar a procesar después del título
                if 'lineas de investigacion declaradas' in texto_normalizado:
                    print(f"      → Título encontrado, comenzando a procesar líneas...")
                    inicio_procesamiento = True
                    continue
                
                if inicio_procesamiento and texto and texto not in ['CHULO', '']:
                    # Ignorar textos que parezcan títulos o encabezados
                    if len(texto) > 3 and not texto.startswith('http'):
                        linea_limpia = self.limpiar_texto(texto)
                        # Eliminar números al inicio si los hay (ej: "1.- ")
                        linea_limpia = re.sub(r'^\d+\.-\s*', '', linea_limpia)
                        if linea_limpia and len(linea_limpia) > 2:
                            lineas.append(linea_limpia)
                            print(f"        Línea encontrada: '{linea_limpia[:50]}...'")
            
            if lineas:
                datos_grupo['lineas_investigacion'] = '; '.join(lineas)[:100]
                print(f"      Total líneas encontradas: {len(lineas)}")
            else:
                # Si no encontramos líneas con el método anterior, intentar recolectar todo lo que no sea título
                print(f"      No se encontraron líneas con el método principal, intentando método alternativo...")
                for index, row in df.iterrows():
                    texto = str(row[0]) if pd.notna(row[0]) else ""
                    texto = texto.strip()
                    texto_normalizado = self.normalizar_texto(texto)
                    
                    if (texto and 
                        'lineas de investigacion' not in texto_normalizado and 
                        'chulo' not in texto_normalizado and 
                        len(texto) > 5):
                        linea_limpia = self.limpiar_texto(texto)
                        linea_limpia = re.sub(r'^\d+\.-\s*', '', linea_limpia)
                        lineas.append(linea_limpia)
                
                if lineas:
                    datos_grupo['lineas_investigacion'] = '; '.join(lineas)[:100]
                    print(f"      Líneas encontradas (método alternativo): {len(lineas)}")
                else:
                    datos_grupo['lineas_investigacion'] = "SIN LINEAS REGISTRADAS"
                    print(f"      No se encontraron líneas de investigación")
            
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