import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.infrastructure.database.mysql_connection import get_connection


class GuardarPrototipo:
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
        texto = re.sub(r'[^\w\s\-.,;:()/]', '', texto)
        return texto.strip()
    
    def normalizar_texto(self, texto):
        """Normaliza el texto para comparaciones (quita acentos, mayúsculas)"""
        if pd.isna(texto) or texto is None:
            return ""
        texto = str(texto)
        texto = unidecode(texto)
        texto = texto.lower().strip()
        return texto
    
    def obtener_id_grupo(self, nombre_grupo):
        """Obtiene el ID del grupo por su nombre"""
        try:
            # Calcular el 70% del nombre
            longitud = len(nombre_grupo)
            longitud_70 = int(longitud * 0.7)
            nombre_parcial = nombre_grupo[:longitud_70]

            query = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE nombre_grupo LIKE CONCAT(%s, '%')"
            self.cursor.execute(query, (nombre_parcial,))
            resultado = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            if resultado:
                return resultado['id_grupo']
            else:
                print(f"   No se encontro el grupo: {nombre_grupo}")
                return None
        except Exception as e:
            print(f"  Error obteniendo ID del grupo: {e}")
            return None
    
    def extraer_anio(self, texto):
        """Extrae el año de un texto"""
        texto = str(texto)
        
        # Patrón 1: Año después de coma y espacio (", 2016")
        match = re.search(r',\s*(19|20)\d{2}', texto)
        if match:
            return match.group(0).strip(', ')
        
        # Patrón 2: Año como 4 dígitos con coma al final ("2016,")
        match = re.search(r'\b(19|20)\d{2},', texto)
        if match:
            return match.group(0).strip(',')
        
        # Patrón 3: Año como 4 dígitos
        match = re.search(r'\b(19|20)\d{2}\b', texto)
        if match:
            return match.group(0)
        
        return None
    
    def extraer_disponibilidad(self, texto):
        """Extrae la disponibilidad del prototipo"""
        texto = str(texto)
        
        # Buscar Disponibilidad: hasta la coma o hasta el final
        match = re.search(r'Disponibilidad:\s*([^,]+)(?:,|$)', texto, re.I)
        if match:
            disponibilidad = match.group(1).strip()
            return self.limpiar_texto(disponibilidad)
        
        return ''
    
    def extraer_nombre_prototipo(self, texto):
        """Extrae el nombre del prototipo del texto"""
        texto = str(texto)
        
        # Limpiar el título eliminando el prefijo numérico y el tipo
        nombre_limpio = texto
        
        # Eliminar número inicial (ej: "1.- ")
        nombre_limpio = re.sub(r'^\d+\.-\s*', '', nombre_limpio)
        
        # Eliminar el tipo de prototipo (ej: "Industrial : " o "Industrial:")
        nombre_limpio = re.sub(r'^[A-Za-z\s]+:\s*', '', nombre_limpio, flags=re.I)
        
        return self.limpiar_texto(nombre_limpio)
    
    def guardar(self, datos_prototipo, nombre_grupo):
        """Guarda un prototipo en la tabla PROTOTIPOS"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_prototipo.get('nombre_prototipo'):
                print(f"     Prototipo sin nombre, omitiendo")
                return False
            
            # Verificar que tenemos año válido
            anio = datos_prototipo.get('anio')
            if not anio:
                print(f"    Prototipo sin año, omitiendo: {datos_prototipo.get('nombre_prototipo', '')[:50]}...")
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Limpiar los campos para guardar y comparar
            nombre_normalizado = (self.limpiar_texto(datos_prototipo.get('nombre_prototipo', ''))).lower()[:200]
            autores_normalizado  = (self.limpiar_texto(datos_prototipo.get('autores', ''))).lower()[:150]
            
            # Verificar si el prototipo ya existe (para no duplicar)
            query_check = """
                SELECT id_prototipo FROM PROTOTIPOS 
                WHERE id_grupo = %s AND LOWER(TRIM(nombre_prototipo)) = %s AND anio = %s AND LOWER(TRIM(autores)) = %s
            """
            self.cursor.execute(query_check, (
                id_grupo,
                nombre_normalizado,
                anio,
                autores_normalizado
            ))
            existente = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if existente:
                print(f"     Prototipo ya existe (ID: {existente['id_prototipo']})")
                return False
            
            # Insertar nuevo prototipo
            query = """
                INSERT INTO PROTOTIPOS 
                (id_grupo, nombre_prototipo, tipo_produccion, anio, disponibilidad, autores)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            
            valores = (
                id_grupo,
                self.limpiar_texto(datos_prototipo.get('nombre_prototipo', ''))[:200],
                2,  # tipo_produccion por defecto para prototipos
                anio,
                self.limpiar_texto(datos_prototipo.get('disponibilidad', ''))[:50],
                self.limpiar_texto(datos_prototipo.get('autores', ''))[:150]
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            while self.cursor.nextset():
                pass
            
            print(f"     Prototipo guardado: {datos_prototipo.get('nombre_prototipo', '')[:50]}...")
            return True
            
        except Exception as e:
            print(f"     Error al guardar prototipo: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los prototipos"""
        try:
            print(f"\n[PROCESANDO] Prototipos de: {os.path.basename(ruta_archivo)}")
            
            # Verificar que el archivo existe
            if not os.path.exists(ruta_archivo):
                print(f"  ERROR: El archivo no existe: {ruta_archivo}")
                return
            
            # Extraer nombre del grupo del nombre del archivo
            nombre_archivo = os.path.basename(ruta_archivo)
            try:
                nombre_grupo = nombre_archivo.split('. ', 1)[1].replace('.xlsx', '')
            except:
                nombre_grupo = nombre_archivo.replace('.xlsx', '')
            
            print(f"  Grupo: {nombre_grupo}")
            
            # Cargar el libro de Excel
            excel_data = pd.ExcelFile(ruta_archivo)
            
            # Buscar hoja de prototipos
            hoja_prototipos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'prototipos' in hoja_normalizada:
                    hoja_prototipos = hoja
                    break
            
            if not hoja_prototipos:
                print("  No se encontro hoja de prototipos")
                return
            
            print(f"  Hoja encontrada: '{hoja_prototipos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_prototipos, header=None)
            self.procesar_prototipos(df, nombre_grupo)
                    
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_prototipos(self, df, nombre_grupo):
        """Procesa la hoja de prototipos"""
        try:
            print(f"    Procesando prototipos...")
            i = 0
            total_nuevos = 0
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and 'prototipos' in self.normalizar_texto(texto):
                        i += 1
                        continue
                    
                    # Detectar si tiene CHULO
                    tiene_chulo = 'CHULO' in texto
                    
                    # Si tiene CHULO, saltarlo y continuar con la siguiente línea
                    if tiene_chulo:
                        i += 1
                        continue
                    
                    # Buscar el patrón de prototipo (empieza con número)
                    if texto and len(texto) > 0 and texto[0].isdigit():
                        
                        # Formato correcto de prototipos según el Excel:
                        # Fila i: [número].- Tipo : Nombre del prototipo
                        # Fila i+1: País, año (ej: "Colombia, 2016,")
                        # Fila i+2: Disponibilidad, institución (ej: "Disponibilidad: No restringido, Institucion financiadora: ...")
                        # Fila i+3: Autores (ej: "Autores: JULIAN ALFONSO TRISTANCHO ORTIZ")
                        # Fila i+4: Posible CHULO
                        
                        if i + 3 < len(df):
                            # Extraer nombre del prototipo (índice i)
                            nombre_prototipo = self.extraer_nombre_prototipo(texto)
                            
                            # País y año (índice i+1)
                            pub_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                            anio = self.extraer_anio(pub_texto)
                            
                            # Disponibilidad (índice i+2)
                            disponibilidad_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                            disponibilidad = self.extraer_disponibilidad(disponibilidad_texto)
                            
                            # Autores (índice i+3)
                            autores_texto = str(df.iloc[i + 3, 0]) if pd.notna(df.iloc[i + 3, 0]) else ""
                            if 'Autores:' in autores_texto:
                                autores = autores_texto.split('Autores:')[-1].strip()
                            else:
                                autores = autores_texto
                            
                            prototipo = {
                                'nombre_prototipo': nombre_prototipo,
                                'anio': anio,
                                'disponibilidad': disponibilidad,
                                'autores': autores
                            }
                            
                            if self.guardar(prototipo, nombre_grupo):
                                total_nuevos += 1
                            
                            # Avanzar 4 filas (nombre, país/año, disponibilidad, autores)
                            i += 4
                            
                            # Verificar si hay un CHULO después de los autores
                            if i < len(df):
                                chulo_texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                                if 'CHULO' in chulo_texto:
                                    i += 1
                        else:
                            print(f"        No hay suficientes filas para procesar (necesita i+3, tiene {len(df)} filas)")
                            break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando prototipo en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total prototipos guardados: {total_nuevos}")
            return total_nuevos
            
        except Exception as e:
            print(f"Error procesando prototipos: {e}")

    def procesar_con_estadisticas(self, ruta_archivo, url_index):
        """Procesa y retorna cuántos prototipos NUEVOS se agregaron"""
        total_nuevos = 0
        
        try:
            if not self.conectar_bd():
                print("  Error: No se pudo conectar a la base de datos")
                return 0
            
            print(f"\n[PROCESANDO] Prototipos de: {os.path.basename(ruta_archivo)}")
            
            # Verificar que el archivo existe
            if not os.path.exists(ruta_archivo):
                print(f"  ERROR: El archivo no existe: {ruta_archivo}")
                return 0
            
            # Extraer nombre del grupo del nombre del archivo
            nombre_archivo = os.path.basename(ruta_archivo)
            try:
                nombre_grupo = nombre_archivo.split('. ', 1)[1].replace('.xlsx', '')
            except:
                nombre_grupo = nombre_archivo.replace('.xlsx', '')
            
            print(f"  Grupo: {nombre_grupo}")
            
            # Cargar el libro de Excel
            excel_data = pd.ExcelFile(ruta_archivo)
            
            # Buscar hoja de prototipos
            hoja_prototipos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'prototipos' in hoja_normalizada:
                    hoja_prototipos = hoja
                    break
            
            if not hoja_prototipos:
                print("  No se encontro hoja de prototipos")
                return 0
            
            print(f"  Hoja encontrada: '{hoja_prototipos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_prototipos, header=None)
            total_nuevos = self.procesar_prototipos(df, nombre_grupo)
            
            while self.cursor and self.cursor.nextset():
                pass
                
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
        finally:
            self.cerrar_conexion()
        
        return total_nuevos

# Función principal para ser llamada desde mainBD.py
def procesar(ruta_archivo_excel, url_index):
    """Función principal que será llamada desde mainBD.py"""
    guardar = GuardarPrototipo()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_prototipo: {e}")
    finally:
        guardar.cerrar_conexion()

def procesar_con_estadisticas(ruta_archivo_excel, url_index):
    """Procesa y retorna cuántos prototipos NUEVOS se agregaron"""
    guardar = GuardarPrototipo()
    total_nuevos = guardar.procesar_con_estadisticas(ruta_archivo_excel, url_index)
    return total_nuevos
