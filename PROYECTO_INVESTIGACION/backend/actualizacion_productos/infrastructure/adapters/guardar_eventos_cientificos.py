import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.infrastructure.database.mysql_connection import get_connection

class GuardarEvento:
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

            # CONSUMIR RESULTADOS PENDIENTES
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
    
    def extraer_duracion(self, texto):
        """Extrae la duración del evento"""
        texto = str(texto)
        
        # Patrón: desde fecha - hasta fecha
        match = re.search(r'desde\s+(\d{4}-\d{2}-\d{2})\s*-\s*(?:hasta\s+)?(\d{4}-\d{2}-\d{2}|\w+)', texto, re.I)
        if match:
            fecha_inicio = match.group(1)
            fecha_fin = match.group(2)
            # Si fecha_fin es "Actual" o similar, usar la fecha_inicio
            if fecha_fin.lower() in ['actual', 'presente']:
                return f"{fecha_inicio} - {fecha_inicio}"
            return f"{fecha_inicio} - {fecha_fin}"
        
        # Si no hay fecha de fin, solo fecha de inicio
        match = re.search(r'desde\s+(\d{4}-\d{2}-\d{2})', texto, re.I)
        if match:
            fecha_inicio = match.group(1)
            return f"{fecha_inicio} - {fecha_inicio}"
        
        return ''
    
    def extraer_ciudad(self, texto):
        """Extrae la ciudad del evento y la convierte a mayúsculas"""
        texto = str(texto)
        
        # Buscar ciudad en mayúsculas o con primera letra mayúscula
        # El patrón busca una secuencia de palabras que pueden empezar con mayúscula
        match = re.search(r'\b([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑa-záéíóúñ\s.,]+?)(?:,|desde|$)', texto)
        if match:
            ciudad = match.group(1).strip()
            # Limpiar la ciudad de caracteres no deseados
            ciudad = re.sub(r'[^\w\sÁÉÍÓÚÑáéíóúñ]', '', ciudad)
            # Convertir a mayúsculas
            ciudad = ciudad.upper()
            if len(ciudad) > 2 and not any(x in ciudad.lower() for x in ['desde', 'hasta']):
                return self.limpiar_texto(ciudad)
        
        # Segundo intento: buscar cualquier secuencia de palabras antes de una coma o "desde"
        match = re.search(r'^([^,]+?)(?:,|desde)', texto, re.I)
        if match:
            ciudad = match.group(1).strip()
            # Limpiar y convertir a mayúsculas
            ciudad = re.sub(r'[^\w\sÁÉÍÓÚÑáéíóúñ]', '', ciudad)
            ciudad = ciudad.upper()
            if len(ciudad) > 2 and not any(x in ciudad.lower() for x in ['desde', 'hasta']):
                return self.limpiar_texto(ciudad)
        
        return ''
    
    def extraer_ambito(self, texto):
        """Extrae el ámbito del evento (Ambito:)"""
        texto = str(texto)
        
        # Buscar después de "Ambito:"
        match = re.search(r'Ambito:\s*([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def extraer_tipo_participacion(self, texto):
        """Extrae el tipo de participación del evento (Tipos de participacion:)"""
        texto = str(texto)
        
        # Buscar después de "Tipos de participacion:"
        match = re.search(r'Tipos de participacion:\s*([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        # Buscar después de "Tipos de participación:"
        match = re.search(r'Tipos de participación:\s*([^,]+)', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(1))
        
        return ''
    
    def procesar_instituciones_y_vinculaciones(self, df, start_idx):
        """
        Procesa las instituciones y vinculaciones después de un evento.
        Con el extractor corregido, hay máximo 1 CHULO por evento. Puede aparecer:
          - Posición A: antes de 'Instituciones asociadas' (ya detectado en procesar_eventos)
          - Posición B: después del bloque de instituciones (eventos sin 'Instituciones asociadas')
        Retorna (lista_instituciones, lista_vinculaciones, chulo_encontrado, next_idx)
        """
        instituciones = []
        vinculaciones = []
        chulo_encontrado = False
        i = start_idx
        
        while i < len(df):
            texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
            texto = texto.strip()
            
            # Nuevo evento: terminar el bloque
            if texto and texto[0].isdigit():
                break
            
            # CHULO en posición B: aparece al final cuando no hay 'Instituciones asociadas'
            if texto == 'CHULO':
                chulo_encontrado = True
                i += 1
                break
            
            # Buscar instituciones
            if 'Nombre de la institucion:' in texto:
                institucion = texto.split('Nombre de la institucion:')[-1].strip()
                if institucion and institucion not in instituciones:
                    instituciones.append(self.limpiar_texto(institucion))
            
            # Buscar tipo de vinculación
            if 'Tipo de vinculacion' in texto:
                tipo = texto.replace('Tipo de vinculacion', '').strip()
                if tipo:
                    vinculaciones.append(self.limpiar_texto(tipo))
            
            i += 1
        
        return instituciones, vinculaciones, chulo_encontrado, i
    
    def guardar(self, datos_evento, nombre_grupo):
        """Guarda un evento en la tabla EVENTOS_CIENTIFICOS"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_evento.get('titulo'):
                print(f"     Evento sin titulo, omitiendo")
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Limpiar los campos para guardar y comparar (USAR EL MISMO MÉTODO)
            titulo_normalizado = (self.limpiar_texto(datos_evento.get('titulo', ''))).lower()[:300]
            tipo_participacion_normalizado = (self.limpiar_texto(datos_evento.get('tipo_participacion', ''))).lower()[:200]
            institucion_normalizada = (self.limpiar_texto(datos_evento.get('institucion', ''))).lower()[:500]
            
            # Verificar si el evento ya existe (para no duplicar)
            query_check = """
                SELECT id_evento FROM EVENTOS_CIENTIFICOS 
                WHERE id_grupo = %s 
                AND LOWER(TRIM(titulo)) = %s 
                AND LOWER(TRIM(tipo_participacion)) = %s 
                AND LOWER(TRIM(institucion)) = %s
            """
            self.cursor.execute(query_check, (
                id_grupo,
                titulo_normalizado,
                tipo_participacion_normalizado,
                institucion_normalizada

            ))
            existente = self.cursor.fetchone()

            # Consumir cualquier resultado pendiente
            while self.cursor.nextset():  
                pass
            
            
            if existente:
                print(f"     Evento ya existe (ID: {existente['id_evento']})")
                return False
            
            # Insertar nuevo evento
            query = """
                INSERT INTO EVENTOS_CIENTIFICOS 
                (id_grupo, tipo_produccion, tipo, titulo, ciudad, duracion, ambito, 
                 tipo_participacion, institucion, tipo_vinculacion, verificacion, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Determinar verificación (presencia de CHULO)
            verificacion = 1 if datos_evento.get('verificacion') else 0
            
            valores = (
                id_grupo,
                3,  # tipo_produccion para eventos científicos
                self.limpiar_texto(datos_evento.get('tipo', ''))[:50],
                self.limpiar_texto(datos_evento.get('titulo', ''))[:300],
                self.limpiar_texto(datos_evento.get('ciudad', ''))[:100],
                self.limpiar_texto(datos_evento.get('duracion', ''))[:50],
                self.limpiar_texto(datos_evento.get('ambito', ''))[:100],
                self.limpiar_texto(datos_evento.get('tipo_participacion', ''))[:200],
                self.limpiar_texto(datos_evento.get('institucion', ''))[:500],
                self.limpiar_texto(datos_evento.get('tipo_vinculacion', ''))[:200],
                verificacion,
                1   # estado activo
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()

            # Consumir cualquier resultado pendiente después del INSERT
            while self.cursor.nextset():
                pass
            
            print(f"     Evento guardado: {datos_evento.get('tipo', '')} - {datos_evento.get('titulo', '')[:50]}...")
            return True
            
        except Exception as e:
            print(f"     Error al guardar evento: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los eventos científicos"""
        try:
            print(f"\n[PROCESANDO] Eventos cientificos de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de eventos científicos
            hoja_eventos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'eventos' in hoja_normalizada and 'cientificos' in hoja_normalizada:
                    hoja_eventos = hoja
                    break
            
            if not hoja_eventos:
                print("  No se encontro hoja de eventos científicos")
                return
            
            print(f"  Hoja encontrada: '{hoja_eventos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_eventos, header=None)
            self.procesar_eventos(df, nombre_grupo)
                    
        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
    
    def procesar_eventos(self, df, nombre_grupo):
        """Procesa la hoja de eventos científicos"""
        try:
            print(f"    Procesando eventos cientificos...")
            i = 0
            total_nuevos = 0
            
            while i < len(df):
                try:
                    texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                    texto = texto.strip()
                    
                    # Saltar el título
                    if i == 0 and ('eventos científicos' in self.normalizar_texto(texto) or 
                                'eventos cientificos' in self.normalizar_texto(texto)):
                        i += 1
                        continue
                    
                    # Buscar el patrón de evento (empieza con número)
                    if texto and texto[0].isdigit():
                        # Formato: [número].- Tipo : Título
                        # Ciudad, desde fecha - (en una celda)
                        # hasta fecha (en la siguiente celda)
                        # Ambito: ..., Tipos de participacion: ...
                        # CHULO (opcional)
                        # Instituciones asociadas
                        # Nombre de la institucion: ...
                        # Tipo de vinculacion ...
                        
                        # Extraer tipo y título
                        partes_evento = texto.split(':', 1)
                        if len(partes_evento) >= 2:
                            # La primera parte contiene el número y el tipo
                            primera_parte = partes_evento[0].strip()
                            # Eliminar el número inicial
                            primera_parte = re.sub(r'^\d+\.-\s*', '', primera_parte)
                            tipo_evento = primera_parte.strip()
                            
                            # El título es lo que sigue después de los dos puntos
                            titulo_evento = partes_evento[1].strip()
                        else:
                            tipo_evento = ''
                            titulo_evento = texto
                            titulo_evento = re.sub(r'^\d+\.-\s*', '', titulo_evento)
                        
                        # Siguiente línea: ciudad y fecha inicio
                        i += 1
                        if i >= len(df):
                            break
                            
                        ciudad_texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                        ciudad = self.extraer_ciudad(ciudad_texto)
                        
                        # Extraer fecha de inicio de la misma celda
                        fecha_inicio = ''
                        match_inicio = re.search(r'desde\s+(\d{4}-\d{2}-\d{2})', ciudad_texto, re.I)
                        if match_inicio:
                            fecha_inicio = match_inicio.group(1)
                        
                        # Siguiente línea: fecha final (si existe)
                        i += 1
                        if i >= len(df):
                            break
                            
                        fecha_fin_texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                        
                        # Extraer fecha final
                        fecha_fin = fecha_inicio  # Por defecto, usar la misma fecha inicial
                        if fecha_fin_texto and 'hasta' in fecha_fin_texto.lower():
                            match_fin = re.search(r'hasta\s+(\d{4}-\d{2}-\d{2})', fecha_fin_texto, re.I)
                            if match_fin:
                                fecha_fin = match_fin.group(1)
                            else:
                                # Si dice "hasta" pero no hay fecha específica, mantener la fecha_inicio
                                fecha_fin = fecha_inicio
                        
                        # Construir duración
                        if fecha_inicio:
                            duracion = f"{fecha_inicio} - {fecha_fin}"
                        else:
                            duracion = ''
                        
                        # Siguiente línea: ámbito y tipo de participación
                        i += 1
                        if i >= len(df):
                            break
                            
                        ambito_participacion = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                        ambito = self.extraer_ambito(ambito_participacion)
                        tipo_participacion = self.extraer_tipo_participacion(ambito_participacion)
                        
                        # Siguiente línea: posible CHULO
                        i += 1
                        if i >= len(df):
                            break
                        
                        # Verificar si hay CHULO antes de las instituciones
                        verificacion = 0
                        chulo_texto = str(df.iloc[i, 0]) if pd.notna(df.iloc[i, 0]) else ""
                        if 'CHULO' in chulo_texto:
                            verificacion = 1
                            i += 1  # Saltar el CHULO
                        
                        # Siguiente línea: "Instituciones asociadas" (título)
                        if i >= len(df):
                            break
                        
                        # Procesar instituciones y vinculaciones
                        # También puede haber un CHULO al final del bloque de instituciones
                        instituciones, vinculaciones, chulo_post, nuevo_i = self.procesar_instituciones_y_vinculaciones(df, i)
                        if chulo_post:
                            verificacion = 1
                        
                        # Unir múltiples instituciones y vinculaciones
                        institucion_str = ', '.join(instituciones) if instituciones else ''
                        vinculacion_str = ', '.join(vinculaciones) if vinculaciones else ''
                        
                        evento = {
                            'tipo': tipo_evento,
                            'titulo': titulo_evento,
                            'ciudad': ciudad,
                            'duracion': duracion,
                            'ambito': ambito,
                            'tipo_participacion': tipo_participacion,
                            'institucion': institucion_str,
                            'tipo_vinculacion': vinculacion_str,
                            'verificacion': verificacion
                        }
                        
                        if self.guardar(evento, nombre_grupo):
                            total_nuevos += 1

                        # Limpiar cualquier resultado pendiente después de guardar
                        while self.cursor.nextset():
                            pass
                        
                        i = nuevo_i
                        
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando evento en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total eventos guardados: {total_nuevos}")
            return total_nuevos
        
        except Exception as e:
            print(f"Error procesando eventos cientificos: {e}")

    def procesar_con_estadisticas(self, ruta_archivo, url_index):
        """Procesa y retorna cuántos eventos NUEVOS se agregaron"""
        total_nuevos = 0
        
        try:
            if not self.conectar_bd():
                print("  Error: No se pudo conectar a la base de datos")
                return 0
            
            print(f"\n[PROCESANDO] Eventos cientificos de: {os.path.basename(ruta_archivo)}")
            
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
            
            # Buscar hoja de eventos científicos
            hoja_eventos = None
            for hoja in excel_data.sheet_names:
                hoja_normalizada = self.normalizar_texto(hoja)
                if 'eventos' in hoja_normalizada and 'cientificos' in hoja_normalizada:
                    hoja_eventos = hoja
                    break
            
            if not hoja_eventos:
                print("  No se encontro hoja de eventos científicos")
                return 0
            
            print(f"  Hoja encontrada: '{hoja_eventos}'")
            
            # Procesar la hoja
            df = pd.read_excel(ruta_archivo, sheet_name=hoja_eventos, header=None)
            total_nuevos = self.procesar_eventos(df, nombre_grupo)
            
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
    guardar = GuardarEvento()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
            # Consumir cualquier resultado pendiente antes de cerrar
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_evento: {e}")
    finally:
        guardar.cerrar_conexion()

def procesar_con_estadisticas(ruta_archivo_excel, url_index):
    """Procesa y retorna cuántos eventos NUEVOS se agregaron"""
    guardar = GuardarEvento()
    total_nuevos = guardar.procesar_con_estadisticas(ruta_archivo_excel, url_index)
    return total_nuevos
