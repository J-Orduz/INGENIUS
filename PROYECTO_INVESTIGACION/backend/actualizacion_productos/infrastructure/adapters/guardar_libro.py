import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.infrastructure.database.mysql_connection import get_connection


class GuardarLibro:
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
        
        # Patrón 1: Año después de coma y espacio (", 2015")
        match = re.search(r',\s*(19|20)\d{2}', texto)
        if match:
            return match.group(0).strip(', ')
        
        # Patrón 2: Año como 4 dígitos con coma al final ("2015,")
        match = re.search(r'\b(19|20)\d{2},', texto)
        if match:
            return match.group(0).strip(',')
        
        # Patrón 3: Año en línea propia (solo el año, sin coma)
        match = re.search(r'^(19|20)\d{2}$', texto.strip())
        if match:
            return match.group(0)
        
        # Patrón 4: Año como 4 dígitos con coma y espacio después
        match = re.search(r'(19|20)\d{2}', texto)
        if match:
            return match.group(0)
        
        return None
    
    def extraer_isbn(self, texto):
        """Extrae el ISBN de un texto y lo formatea con guiones"""
        texto = str(texto)
        isbn_limpio = ""
        
        # Patrón ISBN después de "ISBN:"
        match = re.search(r'ISBN:\s*([0-9\-X]+)', texto, re.I)
        if match:
            isbn_limpio = match.group(1).strip()
        
        # Patrón ISBN después de "ISBN" sin dos puntos
        if not isbn_limpio:
            match = re.search(r'ISBN\s+([0-9\-X]+)', texto, re.I)
            if match:
                isbn_limpio = match.group(1).strip()
        
        # Patrón solo números de ISBN (sin formato)
        if not isbn_limpio:
            # Buscar 10 o 13 dígitos (pueden tener o no guiones)
            match = re.search(r'\b(?:97[89])?[-\s]?\d[-\s]?\d+[-\s]?\d+[-\s]?\d+[-\s]?\d+\b', texto)
            if match:
                isbn_limpio = match.group(0).replace(' ', '').replace('-', '')
        
        # Formatear el ISBN con guiones según el estándar
        if isbn_limpio:
            return self.formatear_isbn(isbn_limpio)
        
        return ''

    def formatear_isbn(self, isbn):
        """
        Formatea un ISBN con guiones según el estándar:
        - ISBN-13 (13 dígitos): 978-958-8897-30-1
        - ISBN-10 (10 dígitos): 958-8897-30-1
        """
        # Limpiar el ISBN (quitar guiones existentes y espacios)
        isbn_limpio = re.sub(r'[-\s]', '', isbn.upper())
        
        # ISBN-13: comienza con 978 o 979 y tiene 13 dígitos
        if len(isbn_limpio) == 13 and (isbn_limpio.startswith('978') or isbn_limpio.startswith('979')):
            # Formato: 978-958-8897-30-1
            return f"{isbn_limpio[0:3]}-{isbn_limpio[3:6]}-{isbn_limpio[6:10]}-{isbn_limpio[10:12]}-{isbn_limpio[12]}"
        
        # ISBN-13 sin prefijo 978? (13 dígitos que no empiezan con 978/979)
        elif len(isbn_limpio) == 13:
            # Formato: 123-456-789-012-3
            return f"{isbn_limpio[0:3]}-{isbn_limpio[3:6]}-{isbn_limpio[6:9]}-{isbn_limpio[9:12]}-{isbn_limpio[12]}"
        
        # ISBN-10: 10 dígitos (puede terminar en X)
        elif len(isbn_limpio) == 10:
            # Formato: 958-8897-30-1
            return f"{isbn_limpio[0:3]}-{isbn_limpio[3:7]}-{isbn_limpio[7:9]}-{isbn_limpio[9]}"
        
        # Si tiene 9 dígitos (caso especial como 01247115)
        elif len(isbn_limpio) == 9 or len(isbn_limpio) == 8:
            # Formato: 012-4711-5 (podría ser un ISBN incompleto)
            return f"{isbn_limpio[0:3]}-{isbn_limpio[3:7]}-{isbn_limpio[7]}"
        
        # Si tiene 4 dígitos (código corto)
        elif len(isbn_limpio) == 4:
            return isbn_limpio
        
        # Para otros casos, devolver el ISBN sin formato especial
        else:
            return isbn_limpio
    
    def extraer_editorial(self, texto):
        """Extrae el nombre de la editorial del texto"""
        texto = str(texto)
        
        # Patrón: Ed. Editorial XXXX
        match = re.search(r'Ed\.\s*Editorial\s+([^,]+)', texto, re.I)
        if match:
            editorial = match.group(1).strip()
            editorial = re.sub(r'[\(\)]', '', editorial)
            return self.limpiar_texto(editorial)
        
        # Patrón: Ed. XXXX
        match = re.search(r'Ed\.\s*([^,]+)', texto, re.I)
        if match:
            editorial = match.group(1).strip()
            editorial = re.sub(r'[\(\)]', '', editorial)
            editorial = re.sub(r'^Editorial\s+', '', editorial, flags=re.I)
            return self.limpiar_texto(editorial)
        
        # Patrón: Editorial: XXXX
        match = re.search(r'Editorial:\s*([^,]+)', texto, re.I)
        if match:
            editorial = match.group(1).strip()
            editorial = re.sub(r'[\(\)]', '', editorial)
            return self.limpiar_texto(editorial)
        
        # Patrón: Editorial XXXX (sin dos puntos)
        match = re.search(r'Editorial\s+([^,]+)', texto, re.I)
        if match:
            editorial = match.group(1).strip()
            editorial = re.sub(r'[\(\)]', '', editorial)
            return self.limpiar_texto(editorial)
        
        return ''
    
    def extraer_titulo(self, texto):
        """Extrae el título del libro del texto"""
        texto = str(texto)
        
        # Limpiar el título eliminando el prefijo numérico y el tipo
        titulo_limpio = texto
        
        # Eliminar número inicial (ej: "1.- ")
        titulo_limpio = re.sub(r'^\d+\.-\s*', '', titulo_limpio)
        
        # Eliminar "Libro resultado de investigacion :"
        titulo_limpio = re.sub(r'^Libro resultado de investigacion\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar "Otro libro publicado :"
        titulo_limpio = re.sub(r'^Otro libro publicado\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar "Libro de divulgacion :"
        titulo_limpio = re.sub(r'^Libro de divulgacion\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar "Manual :"
        titulo_limpio = re.sub(r'^Manual\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar dos puntos al inicio si quedaron
        titulo_limpio = re.sub(r'^:\s*', '', titulo_limpio)
        
        return self.limpiar_texto(titulo_limpio)
    
    def guardar(self, datos_libro, nombre_grupo):
        """Guarda un libro en la tabla LIBROS"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_libro.get('titulo'):
                print(f"     Libro sin titulo, omitiendo")
                return False
            
            # Verificar que tenemos año válido
            anio = datos_libro.get('anio')
            if not anio:
                print(f"     Libro sin año, omitiendo: {datos_libro.get('titulo', '')[:50]}...")
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Limpiar los campos para guardar y comparar
            titulo_normalizado = (self.limpiar_texto(datos_libro.get('titulo', ''))).lower()[:150]
            autores_normalizado  = (self.limpiar_texto(datos_libro.get('autores', ''))).lower()[:150]

            # Verificar si el libro ya existe (para no duplicar)
            query_check = """
                SELECT id_libro FROM LIBROS 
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
                print(f"     Libro ya existe (ID: {existente['id_libro']})")
                return False
            
            # Insertar nuevo libro
            query = """
                INSERT INTO LIBROS 
                (id_grupo, tipo_produccion, titulo, anio, isbn, editorial, autores, verificacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Determinar verificación (presencia de CHULO)
            verificacion = 1 if datos_libro.get('verificacion') else 0
            
            valores = (
                id_grupo,
                1,  # tipo_produccion por defecto para libros
                self.limpiar_texto(datos_libro.get('titulo', ''))[:150],
                anio,
                self.limpiar_texto(datos_libro.get('isbn', ''))[:20],
                self.limpiar_texto(datos_libro.get('editorial', ''))[:50],
                self.limpiar_texto(datos_libro.get('autores', ''))[:150],
                verificacion,
                1   # estado activo
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            while self.cursor.nextset():
                pass
            
            print(f"     Libro guardado: {datos_libro.get('titulo', '')[:50]}...")
            return True
            
        except Exception as e:
            print(f"     Error al guardar libro: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los libros"""
        try:
            print(f"\n[PROCESANDO] Libros de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hojas de libros
            hojas_libros = []
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'libros publicados' in hoja_normalizada:
                    hojas_libros.append(hoja)
                elif 'otros libros publicados' in hoja_normalizada:
                    hojas_libros.append(hoja)
                elif 'libros de divulgacion' in hoja_normalizada:
                    hojas_libros.append(hoja)
            
            if not hojas_libros:
                print("  No se encontraron hojas de libros")
                return
            
            print(f"  Hojas de libros encontradas: {hojas_libros}")
            
            # Procesar cada hoja de libros
            for hoja in hojas_libros:
                try:
                    print(f"\n  Procesando hoja: '{hoja}'")
                    df = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)
                    
                    # Detectar qué tipo de hoja es para usar el método adecuado
                    hoja_normalizada = self.normalizar_texto(hoja)
                    if 'otros' in hoja_normalizada:
                        self.procesar_libros_otros(df, nombre_grupo)
                    else:
                        self.procesar_libros_principales(df, nombre_grupo)
                        
                except Exception as e:
                    print(f"  Error procesando hoja {hoja}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_libros_principales(self, df, nombre_grupo):
        """Procesa la hoja de Libros publicados (formato con año en celda separada)"""
        try:
            print(f"    Procesando libros principales (formato con año separado)...")
            i = 0
            total_nuevos = 0
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and 'libros publicados' in self.normalizar_texto(texto):
                        i += 1
                        continue
                    
                    # Detectar si tiene CHULO (para verificación)
                    tiene_chulo = 'CHULO' in texto
                    
                    # Buscar el patrón de libro (empieza con número)
                    if texto and texto[0].isdigit():
                        # Formato de libros principales:
                        # Fila i: Título (1.- Libro resultado...)
                        # Fila i+1: País, (Colombia,)
                        # Fila i+2: Año (2015,)
                        # Fila i+3: ISBN (ISBN: 978-...)
                        # Fila i+4: Editorial (Ed. Editorial UD...)
                        # Fila i+5: Autores (Autores: ...)
                        
                        if i + 5 < len(df):
                            # Extraer título (índice i)
                            titulo = self.extraer_titulo(texto)
                            
                            # País (índice i+1) - no se guarda en BD
                            
                            # Año (índice i+2)
                            anio_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                            anio = self.extraer_anio(anio_texto)
                            
                            # ISBN (índice i+3)
                            isbn_texto = str(df.iloc[i + 3, 0]) if pd.notna(df.iloc[i + 3, 0]) else ""
                            isbn = self.extraer_isbn(isbn_texto)
                            
                            # Editorial (índice i+4)
                            editorial_texto = str(df.iloc[i + 4, 0]) if pd.notna(df.iloc[i + 4, 0]) else ""
                            editorial = self.extraer_editorial(editorial_texto)
                            
                            # Autores (índice i+5)
                            autores_texto = str(df.iloc[i + 5, 0]) if pd.notna(df.iloc[i + 5, 0]) else ""
                            if 'Autores:' in autores_texto:
                                autores = autores_texto.split('Autores:')[-1].strip()
                            else:
                                autores = autores_texto
                            
                            # Verificar si hay CHULO después de los autores (índice i+6)
                            verificacion = 0
                            if i + 6 < len(df):
                                chulo_texto = str(df.iloc[i + 6, 0]) if pd.notna(df.iloc[i + 6, 0]) else ""
                                if 'CHULO' in chulo_texto:
                                    verificacion = 1
                            
                            libro = {
                                'titulo': titulo,
                                'anio': anio,
                                'isbn': isbn,
                                'editorial': editorial,
                                'autores': autores,
                                'verificacion': verificacion or (1 if tiene_chulo else 0)
                            }
                            
                            if self.guardar(libro, nombre_grupo):
                                total_nuevos += 1
                            
                            # Avanzar 6 filas (más el CHULO si existe)
                            i += 7 if verificacion else 6
                        else:
                            break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando libro en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total libros principales guardados: {total_nuevos}")
            return total_nuevos
            
        except Exception as e:
            print(f"Error procesando libros principales: {e}")
    
    def procesar_libros_otros(self, df, nombre_grupo):
        """Procesa la hoja de Otros Libros publicados (formato con datos en la misma celda)"""
        try:
            print(f"    Procesando otros libros (formato compacto)...")
            i = 0
            total_nuevos = 0
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and 'otros libros publicados' in self.normalizar_texto(texto):
                        i += 1
                        continue
                    
                    # Detectar si tiene CHULO (para verificación)
                    tiene_chulo = 'CHULO' in texto
                    
                    # Buscar el patrón de libro (empieza con número o tiene CHULO)
                    if texto and (texto[0].isdigit() or tiene_chulo):
                        
                        # Determinar el formato según si tiene CHULO o no
                        if tiene_chulo:
                            # Con CHULO: [CHULO, Título, Datos, Autores]
                            if i + 3 < len(df):
                                # Extraer título (índice i+1)
                                titulo_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                titulo = self.extraer_titulo(titulo_texto)
                                
                                # Datos de la publicación (índice i+2)
                                pub_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                anio = self.extraer_anio(pub_texto)
                                isbn = self.extraer_isbn(pub_texto)
                                editorial = self.extraer_editorial(pub_texto)
                                
                                # Autores (índice i+3)
                                autores_texto = str(df.iloc[i + 3, 0]) if pd.notna(df.iloc[i + 3, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                libro = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'isbn': isbn,
                                    'editorial': editorial,
                                    'autores': autores,
                                    'verificacion': 1
                                }
                                
                                if self.guardar(libro, nombre_grupo):
                                    total_nuevos += 1
                                
                                i += 4  # Saltar CHULO incluido
                            else:
                                break
                        else:
                            # Sin CHULO: buscar en las siguientes 3 celdas
                            if i + 2 < len(df):
                                # Extraer título (índice i)
                                titulo = self.extraer_titulo(texto)
                                
                                # Datos de la publicación (índice i+1)
                                pub_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                anio = self.extraer_anio(pub_texto)
                                isbn = self.extraer_isbn(pub_texto)
                                editorial = self.extraer_editorial(pub_texto)
                                
                                # Autores (índice i+2)
                                autores_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                libro = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'isbn': isbn,
                                    'editorial': editorial,
                                    'autores': autores,
                                    'verificacion': 0
                                }
                                
                                if self.guardar(libro, nombre_grupo):
                                    total_nuevos += 1
                                
                                i += 3
                            else:
                                break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando libro en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total otros libros guardados: {total_nuevos}")
            return total_nuevos
            
        except Exception as e:
            print(f"Error procesando otros libros: {e}")
    
    def procesar_con_estadisticas(self, ruta_archivo, url_index):
        """Procesa y retorna cuántos libros NUEVOS se agregaron"""
        total_nuevos = 0
        
        try:
            if not self.conectar_bd():
                print("  Error: No se pudo conectar a la base de datos")
                return 0
            
            print(f"\n[PROCESANDO] Libros de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hojas de libros
            hojas_libros = []
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'libros publicados' in hoja_normalizada:
                    hojas_libros.append(hoja)
                elif 'otros libros publicados' in hoja_normalizada:
                    hojas_libros.append(hoja)
                elif 'libros de divulgacion' in hoja_normalizada:
                    hojas_libros.append(hoja)
            
            if not hojas_libros:
                print("  No se encontraron hojas de libros")
                return 0
            
            print(f"  Hojas de libros encontradas: {hojas_libros}")
            
            # Procesar cada hoja de libros
            for hoja in hojas_libros:
                try:
                    print(f"\n  Procesando hoja: '{hoja}'")
                    df = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)
                    
                    # Detectar qué tipo de hoja es para usar el método adecuado
                    hoja_normalizada = self.normalizar_texto(hoja)
                    if 'otros' in hoja_normalizada:
                        total_nuevos += self.procesar_libros_otros(df, nombre_grupo)
                    else:
                        total_nuevos += self.procesar_libros_principales(df, nombre_grupo)
                        
                except Exception as e:
                    print(f"  Error procesando hoja {hoja}: {e}")
                    continue
            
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
    guardar = GuardarLibro()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_libro: {e}")
    finally:
        guardar.cerrar_conexion()

def procesar_con_estadisticas(ruta_archivo_excel, url_index):
    """Procesa y retorna cuántos libros NUEVOS se agregaron"""
    guardar = GuardarLibro()
    total_nuevos = guardar.procesar_con_estadisticas(ruta_archivo_excel, url_index)
    return total_nuevos
