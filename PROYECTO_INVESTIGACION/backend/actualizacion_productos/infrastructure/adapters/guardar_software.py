import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.infrastructure.database.mysql_connection import get_connection


class GuardarSoftware:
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
        
        # Patrón 1: Año después de coma y espacio (", 2005")
        match = re.search(r',\s*(19|20)\d{2}', texto)
        if match:
            return match.group(0).strip(', ')
        
        # Patrón 2: Año como 4 dígitos con coma al final ("2005,")
        match = re.search(r'\b(19|20)\d{2},', texto)
        if match:
            return match.group(0).strip(',')
        
        # Patrón 3: Año como 4 dígitos
        match = re.search(r'\b(19|20)\d{2}\b', texto)
        if match:
            return match.group(0)
        
        return None
    
    def extraer_nombre_software(self, texto):
        """Extrae el nombre del software del texto"""
        texto = str(texto)
        
        # Limpiar el título eliminando el prefijo numérico y el tipo
        nombre_limpio = texto
        
        # Eliminar número inicial (ej: "1.- ")
        nombre_limpio = re.sub(r'^\d+\.-\s*', '', nombre_limpio)
        
        # Eliminar el tipo de software (ej: "Multimedia : " o "Multimedia:")
        nombre_limpio = re.sub(r'^[A-Za-z\s]+:\s*', '', nombre_limpio, flags=re.I)
        
        return self.limpiar_texto(nombre_limpio)
    
    def extraer_disponibilidad(self, texto):
        """Extrae la disponibilidad del software"""
        texto = str(texto)
        
        # Buscar Disponibilidad: hasta la coma o hasta el final
        match = re.search(r'Disponibilidad:\s*([^,]+)(?:,|$)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def extraer_sitio_web(self, texto):
        """Extrae el sitio web del software"""
        texto = str(texto)
        
        # Buscar Sitio web: hasta la coma o hasta el final
        match = re.search(r'Sitio web:\s*([^,]+)(?:,|$)', texto, re.I)
        if match:
            sitio = match.group(1).strip()
            return self.limpiar_texto(sitio)
        
        return ''
    
    def extraer_nombre_comercial(self, texto):
        """Extrae el nombre comercial del software"""
        texto = str(texto)
        
        # Buscar Nombre comercial: hasta la coma o hasta el final
        match = re.search(r'Nombre comercial:\s*([^,]+)(?:,|$)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def extraer_nombre_proyecto(self, texto):
        """Extrae el nombre del proyecto del software"""
        texto = str(texto)
        
        # Buscar Nombre del proyecto: hasta la coma o hasta el final
        match = re.search(r'Nombre del proyecto:\s*([^,]+)(?:,|$)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def extraer_institucion(self, texto):
        """Extrae la institución financiadora del software"""
        texto = str(texto)
        
        # Buscar Institucion financiadora: hasta el final
        match = re.search(r'Institucion financiadora:\s*(.+)$', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def guardar(self, datos_software, nombre_grupo):
        """Guarda un software en la tabla SOFTWARE"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_software.get('nombre_software'):
                print(f"     Software sin nombre, omitiendo")
                return False
            
            # Verificar que tenemos año válido
            anio = datos_software.get('anio')
            if not anio:
                print(f"     Software sin año, omitiendo: {datos_software.get('nombre_software', '')[:50]}...")
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Limpiar los campos para guardar y comparar
            nombre_normalizado = (self.limpiar_texto(datos_software.get('nombre_software', ''))).lower()[:250]
            autores_normalizado = (self.limpiar_texto(datos_software.get('autores', ''))).lower()[:150]
            nombre_comercial_normalizado = (self.limpiar_texto(datos_software.get('nombre_comercial', ''))).lower()[:150]
            
            # Verificar si el software ya existe (para no duplicar)
            query_check = """
                SELECT id_software FROM SOFTWARE 
                WHERE id_grupo = %s AND LOWER(TRIM(nombre_software)) = %s AND anio = %s AND LOWER(TRIM(autores)) = %s AND LOWER(TRIM(nombre_comercial)) = %s
            """
            self.cursor.execute(query_check, (
                id_grupo,
                nombre_normalizado,
                anio,
                autores_normalizado,
                nombre_comercial_normalizado
            ))
            existente = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if existente:
                print(f"     Software ya existe (ID: {existente['id_software']})")
                return False
            
            # Insertar nuevo software
            query = """
                INSERT INTO SOFTWARE 
                (id_grupo, tipo_produccion, nombre_software, anio, disponibilidad, 
                sitio_web, nombre_comercial, nombre_proyecto, institucion, autores, verificacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            valores = (
                id_grupo,
                2,  # tipo_produccion por defecto para software
                self.limpiar_texto(datos_software.get('nombre_software', ''))[:250],
                anio,
                self.limpiar_texto(datos_software.get('disponibilidad', ''))[:70],
                self.limpiar_texto(datos_software.get('sitio_web', ''))[:150],
                self.limpiar_texto(datos_software.get('nombre_comercial', ''))[:150],
                self.limpiar_texto(datos_software.get('nombre_proyecto', ''))[:150],
                self.limpiar_texto(datos_software.get('institucion', ''))[:100],
                self.limpiar_texto(datos_software.get('autores', ''))[:150],
                datos_software.get('verificacion', 0),  # Usar la verificación detectada
                1   # estado activo
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            while self.cursor.nextset():
                pass
            
            verificacion_str = "Verificado" if datos_software.get('verificacion', 0) else ""
            print(f"     Software guardado: {datos_software.get('nombre_software', '')[:50]}... {verificacion_str}")
            return True
            
        except Exception as e:
            print(f"     Error al guardar software: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los softwares"""
        try:
            print(f"\n[PROCESANDO] Software de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de software
            hoja_software = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'software' in hoja_normalizada or 'softwares' in hoja_normalizada:
                    hoja_software = hoja
                    break
            
            if not hoja_software:
                print("  No se encontro hoja de software")
                return
            
            print(f"  Hoja encontrada: '{hoja_software}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_software, header=None)
            self.procesar_software(df, nombre_grupo)
                    
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_software(self, df, nombre_grupo):
        """Procesa la hoja de software"""
        try:
            print(f"    Procesando software...")
            i = 0
            total_nuevos= 0
            chulo_pendiente = False  # Variable para recordar si hay un CHULO pendiente para el próximo software
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and ('software' in self.normalizar_texto(texto) or 
                                'softwares' in self.normalizar_texto(texto)):
                        print(f"      Saltando titulo en fila {i}")
                        i += 1
                        continue
                    
                    # Detectar si hay CHULO (puede estar antes del software)
                    if 'CHULO' in texto:
                        print(f"      CHULO detectado en fila {i} - sera asociado al proximo software")
                        chulo_pendiente = True
                        i += 1
                        continue
                    
                    # Buscar el patrón de software (empieza con número)
                    if texto and len(texto) > 0 and texto[0].isdigit():
                        print(f"      Procesando software en fila {i}")
                        
                        # Formato de software según el Excel:
                        # Fila i: [número].- Tipo : Nombre del software
                        # Fila i+1: País, año (ej: "Colombia, 2005,")
                        # Fila i+2: Disponibilidad, Sitio web (ej: "Disponibilidad: Restricta, Sitio web:")
                        # Fila i+3: Nombre comercial, Nombre del proyecto (ej: "Nombre comercial: , Nombre del proyecto:")
                        # Fila i+4: Institución financiadora (ej: "Institucion financiadora: UNIVERSIDAD...")
                        # Fila i+5: Autores (ej: "Autores: ORLANDO VILLANUEVA MARTINEZ")
                        
                        if i + 5 < len(df):
                            # Extraer nombre del software (índice i)
                            nombre_software = self.extraer_nombre_software(texto)
                            
                            # País y año (índice i+1)
                            pub_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                            anio = self.extraer_anio(pub_texto)
                            
                            # Disponibilidad y sitio web (índice i+2)
                            disp_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                            disponibilidad = self.extraer_disponibilidad(disp_texto)
                            sitio_web = self.extraer_sitio_web(disp_texto)
                            
                            # Nombre comercial y nombre del proyecto (índice i+3)
                            comercial_texto = str(df.iloc[i + 3, 0]) if pd.notna(df.iloc[i + 3, 0]) else ""
                            nombre_comercial = self.extraer_nombre_comercial(comercial_texto)
                            nombre_proyecto = self.extraer_nombre_proyecto(comercial_texto)
                            
                            # Institución (índice i+4)
                            institucion_texto = str(df.iloc[i + 4, 0]) if pd.notna(df.iloc[i + 4, 0]) else ""
                            institucion = self.extraer_institucion(institucion_texto)
                            
                            # Autores (índice i+5)
                            autores_texto = str(df.iloc[i + 5, 0]) if pd.notna(df.iloc[i + 5, 0]) else ""
                            if 'Autores:' in autores_texto:
                                autores = autores_texto.split('Autores:')[-1].strip()
                            else:
                                autores = autores_texto
                            
                            # Usar el CHULO pendiente para este software
                            verificacion = 1 if chulo_pendiente else 0
                            if verificacion:
                                print(f"        Aplicando CHULO pendiente a este software")
                                chulo_pendiente = False  # Resetear después de usarlo
                            
                            software = {
                                'nombre_software': nombre_software,
                                'anio': anio,
                                'disponibilidad': disponibilidad,
                                'sitio_web': sitio_web,
                                'nombre_comercial': nombre_comercial,
                                'nombre_proyecto': nombre_proyecto,
                                'institucion': institucion,
                                'autores': autores,
                                'verificacion': verificacion
                            }
                            
                            if self.guardar(software, nombre_grupo):
                                total_nuevos += 1
                            
                            # Avanzar 6 filas
                            i += 6
                        else:
                            print(f"        No hay suficientes filas para procesar (necesita i+5, tiene {len(df)} filas)")
                            break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando software en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total software guardados: {total_nuevos}")
            return total_nuevos
            
        except Exception as e:
            print(f"Error procesando software: {e}")

    def procesar_con_estadisticas(self, ruta_archivo, url_index):
        """Procesa y retorna cuántos softwares NUEVOS se agregaron"""
        total_nuevos = 0
        
        try:
            if not self.conectar_bd():
                print("  Error: No se pudo conectar a la base de datos")
                return 0
            
            print(f"\n[PROCESANDO] Software de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de software
            hoja_software = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'software' in hoja_normalizada or 'softwares' in hoja_normalizada:
                    hoja_software = hoja
                    break
            
            if not hoja_software:
                print("  No se encontro hoja de software")
                return 0
            
            print(f"  Hoja encontrada: '{hoja_software}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_software, header=None)
            total_nuevos = self.procesar_software(df, nombre_grupo)
            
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
    guardar = GuardarSoftware()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_software: {e}")
    finally:
        guardar.cerrar_conexion()

def procesar_con_estadisticas(ruta_archivo_excel, url_index):
    """Procesa y retorna cuántos softwares NUEVOS se agregaron"""
    guardar = GuardarSoftware()
    total_nuevos = guardar.procesar_con_estadisticas(ruta_archivo_excel, url_index)
    return total_nuevos
