import pandas as pd
import os
import sys
from unidecode import unidecode
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.infrastructure.database.mysql_connection import get_connection


class GuardarGrupo:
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
    
    def eliminar_acentos(self, texto):
        """Elimina acentos y caracteres especiales manualmente"""
        if not texto:
            return texto
        
        # Mapeo de caracteres acentuados a sus equivalentes sin acento
        mapeo = {
            'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u',
            'Á': 'A', 'É': 'E', 'Í': 'I', 'Ó': 'O', 'Ú': 'U',
            'ñ': 'n', 'Ñ': 'N',
            'ü': 'u', 'Ü': 'U',
            'ç': 'c', 'Ç': 'C',
            'à': 'a', 'è': 'e', 'ì': 'i', 'ò': 'o', 'ù': 'u',
            'À': 'A', 'È': 'E', 'Ì': 'I', 'Ò': 'O', 'Ù': 'U',
            'â': 'a', 'ê': 'e', 'î': 'i', 'ô': 'o', 'û': 'u',
            'Â': 'A', 'Ê': 'E', 'Î': 'I', 'Ô': 'O', 'Û': 'U',
            'ä': 'a', 'ë': 'e', 'ï': 'i', 'ö': 'o', 'ü': 'u',
            'Ä': 'A', 'Ë': 'E', 'Ï': 'I', 'Ö': 'O', 'Ü': 'U'
        }
        
        for acento, sin_acento in mapeo.items():
            texto = texto.replace(acento, sin_acento)
        
        return texto
    
    def limpiar_texto(self, texto):
        """Limpia y normaliza el texto para la BD"""
        if pd.isna(texto) or texto is None:
            return ""
        texto = str(texto)
        texto = self.eliminar_acentos(texto)
        texto = re.sub(r'[^\w\s\-.,;:()]', '', texto)
        return texto.strip()
    
    def normalizar_texto(self, texto):
        """Normaliza el texto para comparaciones (quita acentos, mayúsculas)"""
        if pd.isna(texto) or texto is None:
            return ""
        texto = str(texto)
        texto = self.eliminar_acentos(texto)
        texto = texto.lower().strip()
        return texto
    
    def guardar(self, datos_grupo, info_adicional=None):
        """Guarda SOLO los campos esenciales del grupo"""
        if info_adicional is None:
            info_adicional = {}

        #nombre_grupo, director, clasificacion, lineas_investigacion, Los demás campos se dejan con valores por defecto
        try:
            # Verificar que tenemos al menos el nombre del grupo
            if not datos_grupo.get('nombre_grupo'):
                print("  Error: No se puede guardar grupo sin nombre")
                return {"id_grupo": None, "creado": None, "error": "No se puede guardar grupo sin nombre"}
            
            nombre_completo = datos_grupo['nombre_grupo']
            # 1. PRIMERO: Buscar coincidencia exacta
            query_check_exact = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE nombre_grupo = %s LIMIT 1"
            self.cursor.execute(query_check_exact, (nombre_completo,))
            existente = self.cursor.fetchone()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass

            # 2. Si no hay coincidencia exacta, buscar por 80% (para grupos que tienen siglas al final)
            if not existente:
                longitud = len(nombre_completo)
                longitud_90 = int(longitud * 0.9)
                nombre_parcial = nombre_completo[:longitud_90]
                
                query_check_partial = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE nombre_grupo LIKE CONCAT(%s, '%') LIMIT 1"
                self.cursor.execute(query_check_partial, (nombre_parcial,))
                existente = self.cursor.fetchone()
                
                while self.cursor.nextset():
                    pass

                if not existente:
                    longitud = len(nombre_completo)
                    longitud_80 = int(longitud * 0.8)
                    nombre_parcial = nombre_completo[:longitud_80]
                    
                    query_check_partial = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE nombre_grupo LIKE CONCAT(%s, '%') LIMIT 1"
                    self.cursor.execute(query_check_partial, (nombre_parcial,))
                    existente = self.cursor.fetchone()
                    
                    while self.cursor.nextset():
                        pass

                    if not existente:
                        longitud = len(nombre_completo)
                        longitud_70 = int(longitud * 0.7)
                        nombre_parcial = nombre_completo[:longitud_70]
                        
                        query_check_partial = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE nombre_grupo LIKE CONCAT(%s, '%') LIMIT 1"
                        self.cursor.execute(query_check_partial, (nombre_parcial,))
                        existente = self.cursor.fetchone()
                        
                        while self.cursor.nextset():
                            pass

            # Nuevos campos para múltiples proyectos
            proyectos_adicionales = info_adicional.get('proyectos_adicionales', [])
            varios_proyectos = len(proyectos_adicionales) > 0
            
            if existente:
                # Actualizar el grupo existente con los nuevos campos
                print(f"  El grupo '{datos_grupo['nombre_grupo']}' ya existe. Actualizando informacion...")
                query_update = """
                    UPDATE GRUPOINVESTIGACION 
                    SET correo = %s,
                        areas_conocimiento = %s,
                        link_gruplac = %s,
                        link_pagina_web = %s,
                        director = %s,
                        clasificacion = %s,
                        lineas_investigacion = %s,
                        varios_proyectos_curriculares = %s
                    WHERE id_grupo = %s
                """
                valores_update = (
                    info_adicional.get('correo', '')[:100],
                    info_adicional.get('areas_conocimiento', '')[:400],
                    info_adicional.get('link_gruplac', '')[:200],
                    info_adicional.get('link_pagina_web', '')[:200],
                    self.limpiar_texto(datos_grupo.get('director', 'SIN DIRECTOR')),
                    self.limpiar_texto(datos_grupo.get('clasificacion', 'No reconocido')),
                    self.limpiar_texto(datos_grupo.get('lineas_investigacion', 'SIN LINEAS'))[:1000],
                    varios_proyectos,
                    existente['id_grupo']
                )
                self.cursor.execute(query_update, valores_update)
                self.connection.commit()

                # Actualizar proyectos adicionales en PROYECTOS_GRUPO
                if varios_proyectos:
                    # Eliminar relaciones existentes
                    self.cursor.execute("DELETE FROM PROYECTOS_GRUPO WHERE id_grupo = %s", (existente['id_grupo'],))
                    self.connection.commit()
                    
                    # Insertar nuevas relaciones
                    for id_proyecto in proyectos_adicionales:
                        self.cursor.execute("INSERT INTO PROYECTOS_GRUPO (id_proyecto, id_grupo) VALUES (%s, %s)", 
                                        (id_proyecto, existente['id_grupo']))
                    self.connection.commit()

                self.id_grupo_actual = existente['id_grupo']
                print(f"  Grupo actualizado correctamente con ID: {self.id_grupo_actual}")
                return {"id_grupo": existente['id_grupo'], "creado": False, "error": None}
            
            # Si no existe, insertar nuevo grupo SOLO con los campos disponibles
            query = """
                INSERT INTO GRUPOINVESTIGACION 
                (id_proyecto, cod_minciencias, nombre_grupo, sigla, director, 
                 clasificacion, lineas_investigacion, num_proyectos_recursos_especie, 
                 correo, areas_conocimiento, link_gruplac, link_pagina_web, estado,
                 varios_proyectos_curriculares)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            # Valores por defecto para campos obligatorios pero no disponibles
            valores = (
                1,  # id_proyecto por defecto (asegúrate de que exista un proyecto con ID=1)
                datos_grupo.get('cod_minciencias', 'PENDIENTE'),
                self.limpiar_texto(datos_grupo.get('nombre_grupo', '')),
                self.limpiar_texto(datos_grupo.get('sigla', datos_grupo.get('nombre_grupo', '')[:20])),
                self.limpiar_texto(datos_grupo.get('director', 'SIN DIRECTOR')),
                self.limpiar_texto(datos_grupo.get('clasificacion', 'No reconocido')),
                self.limpiar_texto(datos_grupo.get('lineas_investigacion', 'SIN LINEAS'))[:1000],
                0,  # num_proyectos_recursos_especie por defecto
                info_adicional.get('correo', '')[:100],
                info_adicional.get('areas_conocimiento', '')[:400],
                info_adicional.get('link_gruplac', '')[:200],
                info_adicional.get('link_pagina_web', '')[:200],
                1,   # estado activo
                varios_proyectos
            )

            self.cursor.execute(query, valores)
            self.connection.commit()
            self.id_grupo_actual = self.cursor.lastrowid

            # Insertar proyectos adicionales
            if varios_proyectos:
                for id_proyecto in proyectos_adicionales:
                    self.cursor.execute("INSERT INTO PROYECTOS_GRUPO (id_proyecto, id_grupo) VALUES (%s, %s)", 
                                    (id_proyecto, self.id_grupo_actual))
                self.connection.commit()

            # Consumir cualquier resultado pendiente después del INSERT
            while self.cursor.nextset():
                pass

            print(f"  Grupo guardado correctamente con ID: {self.id_grupo_actual}")
            print(f"    - Nombre: {datos_grupo.get('nombre_grupo', '')}")
            print(f"    - Director: {datos_grupo.get('director', 'SIN DIRECTOR')}")
            print(f"    - Clasificacion: {datos_grupo.get('clasificacion', 'No reconocido')}")
            print(f"    - Correo: {info_adicional.get('correo', 'No disponible')}")
            print(f"    - Areas: {info_adicional.get('areas_conocimiento', 'No disponible')[:50]}...")
            print(f"    - Link GrupLAC: {info_adicional.get('link_gruplac', 'No disponible')}")
            return {"id_grupo": self.id_grupo_actual, "creado": True, "error": None}

        except Exception as e:
            print(f"Error al guardar grupo: {e}")
            self.connection.rollback()
            return {"id_grupo": None, "creado": None, "error": str(e)}
    
    def procesar_excel(self, ruta_archivo, url_index, info_adicional=None):
        """Procesa un archivo Excel y extrae SOLO la información básica del grupo"""
        if info_adicional is None:
            info_adicional = {}

        try:
            print(f"\nProcesando archivo: {os.path.basename(ruta_archivo)}")
            
            # Verificar que el archivo existe
            if not os.path.exists(ruta_archivo):
                print(f"  ERROR: El archivo no existe: {ruta_archivo}")
                return {"id_grupo": None, "creado": None, "error": f"No se encontró el Excel generado: {ruta_archivo}"}
            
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
            
            print(f"  Nombre del grupo extraido: {grupo}")
            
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
                        print(f"     Procesando como DATOS BASICOS")
                        self.procesar_datos_basicos(df, datos_grupo)
                    
                    elif ('lineas' in hoja_normalizada and 'investigacion' in hoja_normalizada) or 'lineas de investigacion' in hoja_normalizada:
                        print(f"     Procesando como LINEAS DE INVESTIGACION")
                        self.procesar_lineas_investigacion(df, datos_grupo)
                    
                    else:
                        print(f"     Hoja ignorada (no es Datos basicos ni Lineas)")
                        
                except Exception as e:
                    print(f"  Error procesando hoja {hoja}: {e}")
                    continue
            
            # Mostrar qué datos se recopilaron
            print(f"  Datos recopilados FINALES:")
            print(f"    - Director: '{datos_grupo.get('director', 'No encontrado')}'")
            print(f"    - Clasificacion: '{datos_grupo.get('clasificacion', 'No encontrado')}'")
            print(f"    - Sigla: '{datos_grupo.get('sigla', 'No encontrado')}'")
            print(f"    - Lineas: '{datos_grupo.get('lineas_investigacion', 'No encontrado')[:50]}...'")
            
            # Guardar el grupo con la información recopilada e informar lo que pasó
            return self.guardar(datos_grupo, info_adicional)

        except Exception as e:
            print(f"Error procesando archivo Excel: {e}")
            import traceback
            traceback.print_exc()
            return {"id_grupo": None, "creado": None, "error": str(e)}
    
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
                    print(f"      Encontrado Lider en fila {index}: '{texto[:50]}...'")
                    if index + 1 < len(df):
                        valor_director = df.iloc[index + 1, 0]
                        if pd.notna(valor_director):
                            datos_grupo['director'] = self.limpiar_texto(valor_director)
                            print(f"         Director guardado: '{datos_grupo['director']}'")
                
                # Buscar clasificación
                elif 'clasificacion' in texto_normalizado or 'clasificación' in texto_normalizado:
                    print(f"       Encontrado Clasificacion en fila {index}: '{texto[:50]}...'")
                    if index + 1 < len(df):
                        valor_clasificacion = df.iloc[index + 1, 0]
                        if pd.notna(valor_clasificacion):
                            clasificacion_raw = self.limpiar_texto(valor_clasificacion)
                            clasificacion_normalizada = self.normalizar_texto(clasificacion_raw)

                            # Verificar si el valor es "Área de conocimiento" (o su forma normalizada)
                            if 'area de conocimiento' in clasificacion_normalizada or 'área de conocimiento' in clasificacion_normalizada:
                                datos_grupo['clasificacion'] = 'No reconocido'
                                print(f"         Se encontró 'Área de conocimiento' en lugar de clasificación, asignando: 'No reconocido'")
                            else:
                                datos_grupo['clasificacion'] = clasificacion_raw
                                print(f"         Clasificación guardada: '{clasificacion_raw}'")
                                
                            # clasificacion = self.limpiar_texto(valor_clasificacion)
                            # datos_grupo['clasificacion'] = clasificacion
                            # print(f"         Clasificación guardada: '{clasificacion}'")
                
                # Buscar sigla
                elif 'sigla' in texto_normalizado or 'acronimo' in texto_normalizado or 'acrónimo' in texto_normalizado:
                    print(f"       Encontrado 'Sigla/Acronimo' en fila {index}: '{texto[:50]}...'")
                    if index + 1 < len(df):
                        valor_sigla = df.iloc[index + 1, 0]
                        if pd.notna(valor_sigla):
                            datos_grupo['sigla'] = self.limpiar_texto(valor_sigla)[:25]
                            print(f"         Sigla guardada: '{datos_grupo['sigla']}'")
                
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
                                print(f"         Posible sigla encontrada en parentesis: '{datos_grupo['sigla']}'")
                                
        except Exception as e:
            print(f"Error procesando datos básicos: {e}")
    
    def procesar_lineas_investigacion(self, df, datos_grupo):
        """Procesa la hoja de líneas de investigación"""
        try:
            print(f"    Buscando lineas de investigación...")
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
                    print(f"       Titulo encontrado, comenzando a procesar lineas...")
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
                            print(f"        Linea encontrada: '{linea_limpia[:50]}...'")
            
            if lineas:
                datos_grupo['lineas_investigacion'] = '; '.join(lineas)[:1000]
                print(f"      Total lineas encontradas: {len(lineas)}")
            else:
                # Si no encontramos líneas con el método anterior, intentar recolectar todo lo que no sea título
                print(f"      No se encontraron líneas con el metodo principal, intentando metodo alternativo...")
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
                    datos_grupo['lineas_investigacion'] = '; '.join(lineas)[:1000]
                    print(f"      Lineas encontradas (metodo alternativo): {len(lineas)}"
                    )
                else:
                    datos_grupo['lineas_investigacion'] = "SIN LINEAS REGISTRADAS"
                    print(f"      No se encontraron lineas de investigacion")
            
        except Exception as e:
            print(f"Error procesando lineas de investigacion: {e}")
            datos_grupo['lineas_investigacion'] = "SIN LINEAS REGISTRADAS"

# Función principal para ser llamada desde mainBD.py
def procesar(ruta_archivo_excel, url_index, info_adicional=None):
    """Procesa el Excel del grupo e informa lo que pasó.

    Retorna {"id_grupo": int|None, "creado": True|False|None, "error": str|None}:
    creado=True (se insertó), False (ya existía, se actualizó), None (falló).
    """
    guardar = GuardarGrupo()

    try:
        if guardar.conectar_bd():
            resultado = guardar.procesar_excel(ruta_archivo_excel, url_index, info_adicional)
            if isinstance(resultado, dict):
                return resultado
            # Consumir cualquier resultado pendiente antes de cerrar
            while guardar.cursor and guardar.cursor.nextset():
                pass
            return {"id_grupo": guardar.id_grupo_actual, "creado": None,
                    "error": "El guardado no informó resultado"}
        print("  Error: No se pudo conectar a la base de datos")
        return {"id_grupo": None, "creado": None, "error": "No se pudo conectar a la base de datos"}
    except Exception as e:
        print(f"  Error en guardar_grupo: {e}")
        return {"id_grupo": None, "creado": None, "error": str(e)}
    finally:
        guardar.cerrar_conexion()
