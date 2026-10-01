import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.infrastructure.database.mysql_connection import get_connection


class GuardarTrabajoDirigido:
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
                print(f"  No se encontro el grupo: {nombre_grupo}")
                return None
        except Exception as e:
            print(f"  Error obteniendo ID del grupo: {e}")
            return None
    
    def convertir_mes_numero_a_texto(self, mes_numero):
        """Convierte número de mes a nombre del mes"""
        meses = {
            '1': 'Enero', '2': 'Febrero', '3': 'Marzo', '4': 'Abril',
            '5': 'Mayo', '6': 'Junio', '7': 'Julio', '8': 'Agosto',
            '9': 'Septiembre', '10': 'Octubre', '11': 'Noviembre', '12': 'Diciembre'
        }
        return meses.get(str(mes_numero), mes_numero)
    
    def extraer_duracion(self, fecha_inicio_texto, fecha_fin_texto):
        """Extrae y formatea la duración del trabajo dirigido"""
        fecha_inicio = str(fecha_inicio_texto) if pd.notna(fecha_inicio_texto) else ""
        fecha_fin = str(fecha_fin_texto) if pd.notna(fecha_fin_texto) else ""
        
        inicio_formateado = ""
        fin_formateado = ""
        
        # Procesar fecha de inicio (ej: "Desde 9 2024 hasta")
        if 'Desde' in fecha_inicio:
            match = re.search(r'Desde\s+(\d+)\s+(\d{4})', fecha_inicio, re.I)
            if match:
                mes_num = match.group(1)
                anio = match.group(2)
                mes_texto = self.convertir_mes_numero_a_texto(mes_num)
                inicio_formateado = f"{mes_texto} {anio}"
        
        # Procesar fecha de fin (ej: "Julio 2025, Tipo de orientacion: ...")
        if fecha_fin:
            # Extraer solo la fecha antes de la coma
            fecha_fin_limpia = fecha_fin.split(',')[0].strip()

            # Verificar si la fecha fin es válida (tiene mes y año)
            # Patrón para mes y año (ej: "Julio 2025")
            match_fin = re.search(r'([A-Za-z]+)\s+(\d{4})', fecha_fin_limpia, re.I)
            if match_fin:
                # Tiene mes y año completo
                fin_formateado = fecha_fin_limpia
            elif fecha_fin_limpia.lower() in ['actual', '']:
                # Si es "Actual" o vacío, usar la fecha de inicio
                fin_formateado = inicio_formateado
            else:
                # Si solo tiene mes o formato incompleto, usar la fecha de inicio
                print(f"        Fecha fin incompleta: '{fecha_fin_limpia}', usando fecha inicio")
                fin_formateado = inicio_formateado
        # Si no hay fecha_fin o está vacía, usar fecha_inicio
        if not fecha_fin or fecha_fin.strip() == '':
            fin_formateado = inicio_formateado
        # Construir la duración final
        if inicio_formateado and fin_formateado:
            return f"{inicio_formateado} - {fin_formateado}"
        elif inicio_formateado:
            # Si solo hay fecha inicio, usarla también como fin
            return f"{inicio_formateado} - {inicio_formateado}"
        elif fin_formateado:
            return fin_formateado
        else:
            return ''
    
    def extraer_tipo_orientacion(self, texto):
        """Extrae el tipo de orientación"""
        texto = str(texto)
        
        # Buscar Tipo de orientacion: 
        match = re.search(r'Tipo de orientacion:\s*([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def extraer_titulo(self, texto):
        """Extrae el título del trabajo dirigido"""
        texto = str(texto)
        
        # Limpiar el título eliminando el prefijo numérico y el tipo
        titulo_limpio = texto
        
        # Eliminar número inicial (ej: "1.- ")
        titulo_limpio = re.sub(r'^\d+\.-\s*', '', titulo_limpio)
        
        # Eliminar "Trabajos de grado de pregrado :"
        titulo_limpio = re.sub(r'^Trabajos de grado de pregrado\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar "Trabajos dirigidos/Tutorias de otro tipo :"
        titulo_limpio = re.sub(r'^Trabajos dirigidos/Tutorias de otro tipo\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar "Trabajo de grado de maestria o especialidad clinica :"
        titulo_limpio = re.sub(r'^Trabajo de grado de maestria o especialidad clinica\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar "Monografia de conclusion de curso de perfeccionamiento/especializacion :"
        titulo_limpio = re.sub(r'^Monografia de conclusion de curso de perfeccionamiento/especializacion\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar "Iniciacion Cientifica :"
        titulo_limpio = re.sub(r'^Iniciacion Cientifica\s*:?\s*', '', titulo_limpio, flags=re.I)
        
        # Eliminar dos puntos al inicio si quedaron
        titulo_limpio = re.sub(r'^:\s*', '', titulo_limpio)
        
        return self.limpiar_texto(titulo_limpio)
    
    def guardar(self, datos_trabajo, nombre_grupo):
        """Guarda un trabajo dirigido en la tabla TRABAJOS_DIRIGIDOS"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_trabajo.get('titulo'):
                print(f"     Trabajo sin titulo, omitiendo")
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Limpiar los campos para guardar y comparar
            titulo_normalizado = (self.limpiar_texto(datos_trabajo.get('titulo', ''))).lower()[:400]
            estudiantes_normalizado = (self.limpiar_texto(datos_trabajo.get('estudiantes', ''))).lower()[:200]
            tipo_orientacion_normalizado = (self.limpiar_texto(datos_trabajo.get('tipo_orientacion', ''))).lower()[:50]
            
            # Verificar si el trabajo ya existe (para no duplicar)
            query_check = """
                SELECT id_trabajo FROM TRABAJOS_DIRIGIDOS 
                WHERE id_grupo = %s AND LOWER(TRIM(titulo)) = %s AND LOWER(TRIM(estudiantes)) = %s AND LOWER(TRIM(tipo_orientacion)) = %s
            """
            self.cursor.execute(query_check, (
                id_grupo,
                titulo_normalizado,
                estudiantes_normalizado,
                tipo_orientacion_normalizado
            ))
            existente = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if existente:
                print(f"     Trabajo ya existe (ID: {existente['id_trabajo']})")
                return False
            
            # Insertar nuevo trabajo
            query = """
                INSERT INTO TRABAJOS_DIRIGIDOS 
                (id_grupo, tipo_produccion, titulo, duracion, tipo_orientacion, 
                 estudiantes, institucion, tutor, verificacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            valores = (
                id_grupo,
                4,  # tipo_produccion por defecto para trabajos dirigidos
                self.limpiar_texto(datos_trabajo.get('titulo', ''))[:400],
                self.limpiar_texto(datos_trabajo.get('duracion', ''))[:70],
                self.limpiar_texto(datos_trabajo.get('tipo_orientacion', ''))[:50],
                self.limpiar_texto(datos_trabajo.get('estudiantes', ''))[:200],
                self.limpiar_texto(datos_trabajo.get('institucion', ''))[:150],
                self.limpiar_texto(datos_trabajo.get('tutor', ''))[:200],
                datos_trabajo.get('verificacion', 0),
                1   # estado activo
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            while self.cursor.nextset():
                pass
            
            verificacion_str = "Verificado" if datos_trabajo.get('verificacion', 0) else ""
            print(f"     Trabajo guardado: {datos_trabajo.get('titulo', '')[:50]}... {verificacion_str}")
            return True
            
        except Exception as e:
            print(f"     Error al guardar trabajo: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los trabajos dirigidos"""
        try:
            print(f"\n[PROCESANDO] Trabajos dirigidos de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de trabajos dirigidos
            hoja_trabajos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'trabajos dirigidos' in hoja_normalizada or 'trabajos dirigidos/turorias' in hoja_normalizada:
                    hoja_trabajos = hoja
                    break
            
            if not hoja_trabajos:
                print("  No se encontro hoja de trabajos dirigidos")
                return
            
            print(f"  Hoja encontrada: '{hoja_trabajos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_trabajos, header=None)
            self.procesar_trabajos(df, nombre_grupo)
                    
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_trabajos(self, df, nombre_grupo):
        """Procesa la hoja de trabajos dirigidos"""
        try:
            print(f"    Procesando trabajos dirigidos...")
            i = 0
            total_nuevos = 0
            chulo_pendiente = False  # Variable para recordar si hay un CHULO pendiente para el próximo trabajo
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and ('trabajos dirigidos' in self.normalizar_texto(texto) or 
                                   'trabajos dirigidos/turorias' in self.normalizar_texto(texto)):
                        print(f"      Saltando título en fila {i}")
                        i += 1
                        continue
                    
                    # Detectar si hay CHULO (puede estar antes del trabajo)
                    if 'CHULO' in texto:
                        print(f"      CHULO detectado en fila {i} - sera asociado al proximo trabajo")
                        chulo_pendiente = True
                        i += 1
                        continue
                    
                    # Buscar el patrón de trabajo (empieza con número)
                    if texto and len(texto) > 0 and texto[0].isdigit():
                        print(f"      Procesando trabajo en fila {i}")
                        
                        # Formato de trabajo según el Excel:
                        # Fila i: [número].- Tipo : Título
                        # Fila i+1: Desde X año hasta (fecha inicio)
                        # Fila i+2: Fecha fin, Tipo de orientacion: ...
                        # Fila i+3: Nombre del estudiante:
                        # Fila i+4: Estudiantes (nombres)
                        # Fila i+5: Programa academico: ... (no se guarda)
                        # Fila i+6: Numero de paginas: ... (no se guarda)
                        # Fila i+7: Institucion: ...
                        # Fila i+8: Tutor(es)/Cotutor(es): ...
                        
                        if i + 8 < len(df):
                            # Extraer título (índice i)
                            titulo = self.extraer_titulo(texto)
                            
                            # Fecha inicio (índice i+1)
                            fecha_inicio = str(df.iloc[i + 1, 0]) if pd.notna(df.iloc[i + 1, 0]) else ""
                            
                            # Fecha fin y tipo orientación (índice i+2)
                            fecha_fin_texto = str(df.iloc[i + 2, 0]) if pd.notna(df.iloc[i + 2, 0]) else ""
                            duracion = self.extraer_duracion(fecha_inicio, fecha_fin_texto)
                            tipo_orientacion = self.extraer_tipo_orientacion(fecha_fin_texto)
                            
                            # Saltar "Nombre del estudiante:" (índice i+3)
                            
                            # Estudiantes (índice i+4)
                            estudiantes_texto = str(df.iloc[i + 4, 0]) if pd.notna(df.iloc[i + 4, 0]) else ""
                            estudiantes = estudiantes_texto.strip()
                            
                            # Saltar "Programa academico:" (índice i+5)
                            # Saltar "Numero de paginas:" (índice i+6)
                            
                            # Institución (índice i+7)
                            institucion_texto = str(df.iloc[i + 7, 0]) if pd.notna(df.iloc[i + 7, 0]) else ""
                            if 'Institucion:' in institucion_texto:
                                institucion = institucion_texto.split('Institucion:')[-1].strip()
                            else:
                                institucion = institucion_texto
                            
                            # Tutor (índice i+8)
                            tutor_texto = str(df.iloc[i + 8, 0]) if pd.notna(df.iloc[i + 8, 0]) else ""
                            if 'Tutor(es)/Cotutor(es):' in tutor_texto:
                                tutor = tutor_texto.split('Tutor(es)/Cotutor(es):')[-1].strip()
                            else:
                                tutor = tutor_texto
                            
                            # Usar el CHULO pendiente para este trabajo
                            verificacion = 1 if chulo_pendiente else 0
                            if verificacion:
                                print(f"        Aplicando CHULO pendiente a este trabajo")
                                chulo_pendiente = False  # Resetear después de usarlo
                            
                            trabajo = {
                                'titulo': titulo,
                                'duracion': duracion,
                                'tipo_orientacion': tipo_orientacion,
                                'estudiantes': estudiantes,
                                'institucion': institucion,
                                'tutor': tutor,
                                'verificacion': verificacion
                            }
                            
                            if self.guardar(trabajo, nombre_grupo):
                                total_nuevos += 1
                            
                            # Avanzar 9 filas
                            i += 9
                        else:
                            print(f"        No hay suficientes filas para procesar (necesita i+8, tiene {len(df)} filas)")
                            break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando trabajo en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total trabajos dirigidos guardados: {total_nuevos}")
            return total_nuevos
            
        except Exception as e:
            print(f"Error procesando trabajos dirigidos: {e}")
    
    def procesar_con_estadisticas(self, ruta_archivo, url_index):
        """Procesa y retorna cuántos trabajos dirigidos NUEVOS se agregaron"""
        total_nuevos = 0
        
        try:
            if not self.conectar_bd():
                print("  Error: No se pudo conectar a la base de datos")
                return 0
            
            print(f"\n[PROCESANDO] Trabajos dirigidos de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de trabajos dirigidos
            hoja_trabajos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'trabajos dirigidos' in hoja_normalizada or 'trabajos dirigidos/turorias' in hoja_normalizada:
                    hoja_trabajos = hoja
                    break
            
            if not hoja_trabajos:
                print("  No se encontro hoja de trabajos dirigidos")
                return 0
            
            print(f"  Hoja encontrada: '{hoja_trabajos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_trabajos, header=None)
            total_nuevos = self.procesar_trabajos(df, nombre_grupo)
            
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
    guardar = GuardarTrabajoDirigido()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_trabajo_dirigido: {e}")
    finally:
        guardar.cerrar_conexion()

def procesar_con_estadisticas(ruta_archivo_excel, url_index):
    """Procesa y retorna cuántos trabajos dirigidos NUEVOS se agregaron"""
    guardar = GuardarTrabajoDirigido()
    total_nuevos = guardar.procesar_con_estadisticas(ruta_archivo_excel, url_index)
    return total_nuevos
