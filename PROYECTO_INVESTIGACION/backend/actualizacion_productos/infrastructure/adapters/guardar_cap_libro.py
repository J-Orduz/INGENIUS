import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.infrastructure.database.mysql_connection import get_connection

class GuardarCapituloLibro:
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
                print(f"  No se encontró el grupo: {nombre_grupo}")
                return None
        except Exception as e:
            print(f"  Error obteniendo ID del grupo: {e}")
            return None
    
    def extraer_anio(self, texto):
        """Extrae el año de un texto"""
        texto = str(texto)
        
        # Patrón 1: Año después de coma y espacio (", 2018")
        match = re.search(r',\s*(19|20)\d{2}', texto)
        if match:
            return match.group(0).strip(', ')
        
        # Patrón 2: Año después de espacio y antes de coma (" 2018,")
        match = re.search(r'\s(19|20)\d{2},', texto)
        if match:
            return match.group(0).strip(', ')
        
        # Patrón 3: Año como 4 dígitos rodeado de espacios o al final
        match = re.search(r'\b(19|20)\d{2}\b', texto)
        if match:
            return match.group(0)
        
        return None
    
    def extraer_isbn(self, texto):
        """Extrae el ISBN de un texto"""
        texto = str(texto)
        
        # Patrón ISBN: 978-XXX-XXXXXX-X o similar
        match = re.search(r'ISBN:\s*([0-9\-X]+)', texto, re.I)
        if match:
            return match.group(1).strip()
        
        # Patrón solo números
        match = re.search(r'\b(?:97[89][-\s]?)?\d[-\s]?\d+[-\s]?\d+[-\s]?\d+[-\s]?\d+\b', texto)
        if match:
            return match.group(0).replace(' ', '').replace('-', '')
        
        return ''
    
    def extraer_editorial(self, texto):
        """Extrae el nombre de la editorial del texto"""
        texto = str(texto)
        
        # Patrón: Ed. Editorial XXXX
        match = re.search(r'Ed\.\s*Editorial\s+([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        # Patrón: Ed. XXXX
        match = re.search(r'Ed\.\s*([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        # Patrón: Editorial: XXXX
        match = re.search(r'Editorial:\s*([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def extraer_libro(self, texto):
        """Extrae el nombre del libro donde se publicó el capítulo"""
        texto = str(texto)
        
        # Buscar después de "Proceedings of" (para conferencias)
        match = re.search(r'Proceedings of\s+([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        # Buscar después de "In:" o "En:"
        match = re.search(r'(?:In|En):\s*([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        # Buscar el título del libro (generalmente después del país)
        partes = texto.split(',')
        if len(partes) >= 2:
            # El título suele ser la segunda parte después del país
            posible_libro = partes[1].strip()
            # Verificar que no sea muy corto y no contenga palabras clave
            if (len(posible_libro) > 10 and 
                'ISBN' not in posible_libro and 
                'Ed.' not in posible_libro and
                'Editorial' not in posible_libro):
                return self.limpiar_texto(posible_libro)
        
        return ''
    
    def guardar(self, datos_capitulo, nombre_grupo):
        """Guarda un capítulo de libro en la tabla CAPITULOS_LIBROS"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_capitulo.get('titulo'):
                print(f"     Capitulo sin titulo, omitiendo")
                return False
            
            # Verificar que tenemos año válido
            anio = datos_capitulo.get('anio')
            if not anio:
                print(f"     Capitulo sin año, omitiendo: {datos_capitulo.get('titulo', '')[:50]}...")
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Limpiar los campos para guardar y comparar (USAR EL MISMO MÉTODO)
            titulo_normalizado = (self.limpiar_texto(datos_capitulo.get('titulo', ''))).lower()[:300]
            autores_normalizado= (self.limpiar_texto(datos_capitulo.get('autores', ''))).lower()[:150]
            
            # Verificar si el capítulo ya existe (para no duplicar)
            query_check = """
                SELECT id_capitulo FROM CAPITULOS_LIBROS 
                WHERE id_grupo = %s AND LOWER(TRIM(titulo)) = %s AND anio = %s AND LOWER(TRIM(autores)) = %s
            """
            self.cursor.execute(query_check, (
                id_grupo,
                titulo_normalizado,
                anio,
                autores_normalizado
            ))
            existente = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if existente:
                print(f"     Capitulo ya existe (ID: {existente['id_capitulo']})")
                return False
            
            # Insertar nuevo capítulo
            query = """
                INSERT INTO CAPITULOS_LIBROS 
                (id_grupo, tipo_produccion, titulo, anio, libro, isbn, editorial, autores, verificacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Determinar verificación (presencia de CHULO)
            verificacion = 1 if datos_capitulo.get('verificacion') else 0
            
            valores = (
                id_grupo,
                1,  # tipo_produccion por defecto para capítulos de libro
                self.limpiar_texto(datos_capitulo.get('titulo', ''))[:300],
                anio,
                self.limpiar_texto(datos_capitulo.get('libro', ''))[:120],
                self.limpiar_texto(datos_capitulo.get('isbn', ''))[:20],
                self.limpiar_texto(datos_capitulo.get('editorial', ''))[:50],
                self.limpiar_texto(datos_capitulo.get('autores', ''))[:150],
                verificacion,
                1   # estado activo
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            while self.cursor.nextset():
                pass
            print(f"     Capitulo guardado: {datos_capitulo.get('titulo', '')[:50]}...")
            return True
            
        except Exception as e:
            print(f"     Error al guardar capitulo: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los capítulos de libro"""
        try:
            print(f"\n[PROCESANDO] Capitulos de libro de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de capítulos de libro
            hoja_capitulos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if ('capitulos' in hoja_normalizada and 'libro' in hoja_normalizada) or 'capitulos de libro' in hoja_normalizada:
                    hoja_capitulos = hoja
                    break
            
            if not hoja_capitulos:
                print("  No se encontro hoja de capítulos de libro")
                return
            
            print(f"  Hoja encontrada: '{hoja_capitulos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_capitulos, header=None)
            self.procesar_capitulos(df, nombre_grupo)
                    
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_capitulos(self, df, nombre_grupo):
        """Procesa la hoja de capítulos de libro"""
        try:
            print(f"    Procesando capitulos de libro...")
            i = 0
            total_nuevos = 0
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and ('capítulos de libro' in self.normalizar_texto(texto) or 
                                   'capitulos de libro' in self.normalizar_texto(texto)):
                        i += 1
                        continue
                    
                    # Detectar si tiene CHULO (para verificación)
                    tiene_chulo = 'CHULO' in texto
                    
                    # Buscar el patrón de capítulo (empieza con número)
                    if texto and (texto[0].isdigit() or tiene_chulo):
                        # El formato típico es:
                        # [número].- Capitulo de libro : Título
                        # País, año, Proceedings..., ISBN: ..., Ed. ...
                        # Autores: ...
                        
                        # Determinar el formato según si tiene CHULO o no
                        if tiene_chulo:
                            # Con CHULO
                            if i + 3 < len(df):
                                # Extraer título (índice i)
                                titulo_original = texto
                                
                                # Limpiar el título ANTES de aplicar limpiar_texto
                                titulo_limpio = titulo_original
                                titulo_limpio = re.sub(r'^\d+\.-\s*', '', titulo_limpio)
                                titulo_limpio = re.sub(r'^Otro capitulo de libro publicado\s*:?\s*', '', titulo_limpio, flags=re.I)
                                titulo_limpio = re.sub(r'^Otro capitulo de libro\s*:?\s*', '', titulo_limpio, flags=re.I)
                                titulo_limpio = re.sub(r'^Capitulo de libro\s*:?\s*', '', titulo_limpio, flags=re.I)
                                
                                titulo = self.limpiar_texto(titulo_limpio)
                                
                                # Datos de la publicación (índice i+1)
                                pub_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                anio = self.extraer_anio(pub_texto)
                                libro = self.extraer_libro(pub_texto)
                                isbn = self.extraer_isbn(pub_texto)
                                editorial = self.extraer_editorial(pub_texto)
                                
                                # Autores (índice i+2)
                                autores_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                # El CHULO está en i+3, pero no necesitamos procesarlo
                                
                                capitulo = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'libro': libro,
                                    'isbn': isbn,
                                    'editorial': editorial,
                                    'autores': autores,
                                    'verificacion': 1
                                }
                                
                                if self.guardar(capitulo, nombre_grupo):
                                    total_nuevos += 1
                                
                                i += 3  # Saltamos CHULO también
                            else:
                                break
                        else:
                            # Sin CHULO: [Título, Datos, Autores]
                            if i + 2 < len(df):
                                # Extraer título (índice i)
                                titulo_original = texto
                                
                                # Limpiar el título ANTES de aplicar limpiar_texto
                                titulo_limpio = titulo_original
                                
                                titulo_limpio = re.sub(r'^\d+\.-\s*', '', titulo_limpio)
                                titulo_limpio = re.sub(r'^Otro capitulo de libro publicado\s*:?\s*', '', titulo_limpio, flags=re.I)
                                titulo_limpio = re.sub(r'^Otro capitulo de libro\s*:?\s*', '', titulo_limpio, flags=re.I)
                                titulo_limpio = re.sub(r'^Capitulo de libro\s*:?\s*', '', titulo_limpio, flags=re.I)
                                
                                
                                titulo = self.limpiar_texto(titulo_limpio)
                                
                                # Datos de la publicación (índice i+1)
                                pub_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                anio = self.extraer_anio(pub_texto)
                                libro = self.extraer_libro(pub_texto)
                                isbn = self.extraer_isbn(pub_texto)
                                editorial = self.extraer_editorial(pub_texto)
                                
                                # Autores (índice i+2)
                                autores_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                capitulo = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'libro': libro,
                                    'isbn': isbn,
                                    'editorial': editorial,
                                    'autores': autores,
                                    'verificacion': 0
                                }
                                
                                if self.guardar(capitulo, nombre_grupo):
                                    total_nuevos += 1
                                
                                i += 3
                            else:
                                break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando capitulo en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total capitulos guardados: {total_nuevos}")
            
        except Exception as e:
            print(f"Error procesando capitulos de libro: {e}")

    def procesar_con_estadisticas(self, ruta_archivo, url_index):
        """Procesa y retorna cuántos capítulos NUEVOS se agregaron"""
        total_nuevos = 0
        
        try:
            if not self.conectar_bd():
                print("  Error: No se pudo conectar a la base de datos")
                return 0
            
            print(f"\n[PROCESANDO] Capitulos de libro de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de capítulos de libro
            hoja_capitulos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if ('capitulos' in hoja_normalizada and 'libro' in hoja_normalizada) or 'capitulos de libro' in hoja_normalizada:
                    hoja_capitulos = hoja
                    break
            
            if not hoja_capitulos:
                print("  No se encontro hoja de capítulos de libro")
                return 0
            
            print(f"  Hoja encontrada: '{hoja_capitulos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_capitulos, header=None)
            total_nuevos = self.procesar_capitulos(df, nombre_grupo)
            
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
    guardar = GuardarCapituloLibro()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_cap_libro: {e}")
    finally:
        guardar.cerrar_conexion()

def procesar_con_estadisticas(ruta_archivo_excel, url_index):
    """Procesa y retorna cuántos capítulos NUEVOS se agregaron"""
    guardar = GuardarCapituloLibro()
    total_nuevos = guardar.procesar_con_estadisticas(ruta_archivo_excel, url_index)
    return total_nuevos
