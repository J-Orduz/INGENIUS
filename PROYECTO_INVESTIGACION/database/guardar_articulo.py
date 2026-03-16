import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection

class GuardarArticulo:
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
            query = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE nombre_grupo = %s"
            self.cursor.execute(query, (nombre_grupo,))
            resultado = self.cursor.fetchone()
            if resultado:
                return resultado['id_grupo']
            else:
                print(f"  ⚠ No se encontró el grupo: {nombre_grupo}")
                return None
        except Exception as e:
            print(f"  Error obteniendo ID del grupo: {e}")
            return None
    
    def extraer_anio(self, texto):
        texto = str(texto)
        
        # Patrón 1: Año después de coma y espacio (", 2020")
        match = re.search(r',\s*(19|20)\d{2}', texto)
        if match:
            return match.group(0).strip(', ')
        
        # Patrón 2: Año después de espacio y antes de "vol:" (" 2020 vol:")
        match = re.search(r'\s(19|20)\d{2}\s+vol', texto)
        if match:
            return match.group(0).strip()
        
        # Patrón 3: Año después de "ISSN:" ("ISSN: 1234-5678, 2020")
        match = re.search(r'ISSN:.*?,\s*(19|20)\d{2}', texto)
        if match:
            anio_match = re.search(r'(19|20)\d{2}', match.group(0))
            if anio_match:
                return anio_match.group(0)
        
        # Patrón 4: Año como 4 dígitos rodeado de espacios o al final
        match = re.search(r'\b(19|20)\d{2}\b', texto)
        if match:
            return match.group(0)
        
        return None
    
    def extraer_doi(self, texto):
        """Extrae el DOI de un texto"""
        # Patrón típico de DOI: 10.xxxx/xxxxx
        match = re.search(r'10\.\d{4,9}/[-._;()/:A-Z0-9]+', texto, re.I)
        if match:
            return match.group(0)
        return ''
    
    def extraer_revista(self, texto):
        """Extrae el nombre de la revista del texto"""
        texto = str(texto)
        # Limpiar el texto
        texto = texto.replace('Colombia,', '').replace('Mexico,', '').strip()
        
        # Buscar patrones comunes
        # Caso 1: "Revista, ISSN: ..."
        match = re.search(r'^([^,]+),?\s+(?:ISSN|ISBN)', texto)
        if match:
            return self.limpiar_texto(match.group(1))
        
        # Caso 2: Tomar la primera parte antes de la primera coma si parece un nombre
        partes = texto.split(',')
        if len(partes) > 0:
            posible_revista = partes[0].strip()
            if len(posible_revista) > 3 and not any(x in posible_revista for x in ['http', 'www', '.com']):
                return self.limpiar_texto(posible_revista)
        
        # Si no se encuentra, devolver el texto completo truncado
        return self.limpiar_texto(texto)[:100]
    
    def guardar(self, datos_articulo, nombre_grupo):
        """Guarda un artículo en la tabla ARTICULOS"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_articulo.get('titulo'):
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Verificar si el artículo ya existe (para no duplicar)
            query_check = """
                SELECT id_articulo FROM ARTICULOS 
                WHERE id_grupo = %s AND titulo = %s AND anio = %s
            """
            self.cursor.execute(query_check, (
                id_grupo,
                datos_articulo.get('titulo', '')[:100],
                datos_articulo.get('anio')
            ))
            existente = self.cursor.fetchone()
            
            if existente:
                print(f"    ⏩ Artículo ya existe (ID: {existente['id_articulo']})")
                return True
            
            # Insertar nuevo artículo
            query = """
                INSERT INTO ARTICULOS 
                (id_grupo, tipo_produccion, titulo, anio, doi, autores, 
                 nombre_revista, tipo_revista, verificacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            valores = (
                id_grupo,
                1,  # tipo_produccion por defecto para artículos
                self.limpiar_texto(datos_articulo.get('titulo', ''))[:120],
                datos_articulo.get('anio'),
                self.limpiar_texto(datos_articulo.get('doi', ''))[:50],
                self.limpiar_texto(datos_articulo.get('autores', ''))[:150],
                self.limpiar_texto(datos_articulo.get('nombre_revista', ''))[:200],
                1,  # tipo_revista por defecto
                datos_articulo.get('verificacion', 0),
                1   # estado activo
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            print(f"    ✅ Artículo guardado: {datos_articulo.get('titulo', '')[:50]}...")
            return True
            
        except Exception as e:
            print(f"    ❌ Error al guardar artículo: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los artículos"""
        try:
            print(f"\n📄 Procesando artículos de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hojas de artículos
            hojas_articulos = []
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'articulos' in hoja_normalizada and 'publicados' in hoja_normalizada:
                    hojas_articulos.append(hoja)
                elif 'otros articulos' in hoja_normalizada:
                    hojas_articulos.append(hoja)
            
            if not hojas_articulos:
                print("  No se encontraron hojas de artículos")
                return
            
            print(f"  Hojas de artículos encontradas: {hojas_articulos}")
            
            # Procesar cada hoja de artículos
            for hoja in hojas_articulos:
                try:
                    print(f"\n  Procesando hoja: '{hoja}'")
                    df = pd.read_excel(ruta_archivo, sheet_name=hoja, header=None)
                    
                    # Determinar el formato según la hoja
                    if 'otros' in self.normalizar_texto(hoja):
                        self.procesar_otros_articulos(df, nombre_grupo)
                    else:
                        self.procesar_articulos_principales(df, nombre_grupo)
                        
                except Exception as e:
                    print(f"  Error procesando hoja {hoja}: {e}")
                    continue
                    
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_articulos_principales(self, df, nombre_grupo):
        """Procesa la hoja de Artículos publicados"""
        try:
            print(f"    Procesando artículos principales...")
            i = 0
            total_articulos = 0
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and ('artículos publicados' in self.normalizar_texto(texto) or 
                                   'articulos publicados' in self.normalizar_texto(texto)):
                        i += 1
                        continue
                    
                    # Detectar si es un artículo verificado (CHULO)
                    verificacion = 1 if 'CHULO' in texto else 0
                    
                    # Buscar el patrón de artículo (empieza con número)
                    if texto and (texto[0].isdigit() or verificacion):
                        # Determinar el formato según si tiene CHULO o no
                        if verificacion:
                            # Formato con CHULO: [CHULO, Título, Revista, Autores]
                            if i + 3 < len(df):
                                # Título (índice i+1)
                                titulo_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                titulo = self.limpiar_texto(titulo_texto)
                                
                                # Datos de revista (índice i+2)
                                revista_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                nombre_revista = self.extraer_revista(revista_texto)
                                doi = self.extraer_doi(revista_texto)
                                anio = self.extraer_anio(revista_texto)
                                
                                # Autores (índice i+3)
                                autores_texto = str(df.iloc[i + 3, 0]) if pd.notna(df.iloc[i + 3, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                # Limpiar título (quitar "1.- " etc.)
                                titulo = re.sub(r'^\d+\.-\s*', '', titulo)
                                if ':' in titulo:
                                    titulo = titulo.split(':', 1)[-1].strip()
                                
                                articulo = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'doi': doi,
                                    'autores': autores,
                                    'nombre_revista': nombre_revista,
                                    'verificacion': 1
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_articulos += 1
                                
                                i += 4
                            else:
                                break
                        else:
                            # Formato sin CHULO: [Título, Revista, Autores]
                            if i + 2 < len(df):
                                # Título (índice i)
                                titulo_texto = texto
                                titulo = self.limpiar_texto(titulo_texto)
                                
                                # Datos de revista (índice i+1)
                                revista_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                nombre_revista = self.extraer_revista(revista_texto)
                                doi = self.extraer_doi(revista_texto)
                                anio = self.extraer_anio(revista_texto)
                                
                                # Autores (índice i+2)
                                autores_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                # Limpiar título
                                titulo = re.sub(r'^\d+\.-\s*', '', titulo)
                                if ':' in titulo:
                                    titulo = titulo.split(':', 1)[-1].strip()
                                
                                articulo = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'doi': doi,
                                    'autores': autores,
                                    'nombre_revista': nombre_revista,
                                    'verificacion': 0
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_articulos += 1
                                
                                i += 3
                            else:
                                break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando artículo en índice {i}: {e}")
                    i += 1
                    continue
            
            print(f"    Total artículos principales guardados: {total_articulos}")
            
        except Exception as e:
            print(f"Error procesando artículos principales: {e}")
    
    def procesar_otros_articulos(self, df, nombre_grupo):
        """Procesa la hoja de Otros artículos publicados"""
        try:
            print(f"    Procesando otros artículos...")
            i = 0
            total_articulos = 0
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and ('otros artículos' in self.normalizar_texto(texto) or 
                                   'otros articulos' in self.normalizar_texto(texto)):
                        i += 1
                        continue
                    
                    # Detectar si es un artículo verificado (CHULO)
                    verificacion = 1 if 'CHULO' in texto else 0
                    
                    # Buscar el patrón de artículo (empieza con número)
                    if texto and (texto[0].isdigit() or verificacion):
                        # Formato para otros artículos: [Título, Revista, Autores] o [CHULO, Título, Revista, Autores]
                        if verificacion:
                            # Con CHULO
                            if i + 3 < len(df):
                                # Título
                                titulo_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                titulo = self.limpiar_texto(titulo_texto)
                                
                                # Revista
                                revista_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                nombre_revista = self.extraer_revista(revista_texto)
                                anio = self.extraer_anio(revista_texto)
                                
                                # Autores
                                autores_texto = str(df.iloc[i + 3, 0]) if pd.notna(df.iloc[i + 3, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                # Limpiar título
                                titulo = re.sub(r'^\d+\.-\s*', '', titulo)
                                if ':' in titulo:
                                    titulo = titulo.split(':', 1)[-1].strip()
                                
                                articulo = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'doi': '',
                                    'autores': autores,
                                    'nombre_revista': nombre_revista,
                                    'verificacion': 1
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_articulos += 1
                                
                                i += 4
                            else:
                                break
                        else:
                            # Sin CHULO
                            if i + 2 < len(df):
                                # Título
                                titulo_texto = texto
                                titulo = self.limpiar_texto(titulo_texto)
                                
                                # Revista
                                revista_texto = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                                nombre_revista = self.extraer_revista(revista_texto)
                                anio = self.extraer_anio(revista_texto)
                                
                                # Autores
                                autores_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                                if 'Autores:' in autores_texto:
                                    autores = autores_texto.split('Autores:')[-1].strip()
                                else:
                                    autores = autores_texto
                                
                                # Limpiar título
                                titulo = re.sub(r'^\d+\.-\s*', '', titulo)
                                if ':' in titulo:
                                    titulo = titulo.split(':', 1)[-1].strip()
                                
                                articulo = {
                                    'titulo': titulo,
                                    'anio': anio,
                                    'doi': '',
                                    'autores': autores,
                                    'nombre_revista': nombre_revista,
                                    'verificacion': 0
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_articulos += 1
                                
                                i += 3
                            else:
                                break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando otro artículo en índice {i}: {e}")
                    i += 1
                    continue
            
            print(f"    Total otros artículos guardados: {total_articulos}")
            
        except Exception as e:
            print(f"Error procesando otros artículos: {e}")


# Función principal para ser llamada desde mainBD.py
def procesar(ruta_archivo_excel, url_index):
    """Función principal que será llamada desde mainBD.py"""
    guardar = GuardarArticulo()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_articulo: {e}")
    finally:
        guardar.cerrar_conexion()


# Para pruebas independientes
if __name__ == "__main__":
    if len(sys.argv) > 1:
        ruta_excel = sys.argv[1]
        url_index = sys.argv[2] if len(sys.argv) > 2 else 1
        procesar(ruta_excel, url_index)