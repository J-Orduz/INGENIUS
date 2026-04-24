import sys
import os
import pandas as pd
from datetime import datetime
import re

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class Productividad:
    def __init__(self):
        self.connection = None
        self.cursor = None
        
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
    
    def extraer_anio_duracion(self, duracion):
        """Extrae el año final de una cadena de duración"""
        if not duracion:
            return None
        
        duracion = str(duracion)
        
        # Formato: "Mayo 2024 - Enero 2025"
        # Buscar todos los años en el texto
        años = re.findall(r'\b\d{4}\b', duracion)
        if años:
            # Tomar el último año encontrado (año final)
            return int(años[-1])
        
        # Formato: "2020-06-16 - 2022-04-05"
        # Buscar todas las fechas en formato YYYY-MM-DD
        fechas = re.findall(r'\b(\d{4})-\d{2}-\d{2}\b', duracion)
        if fechas:
            # Tomar el último año encontrado (año final)
            return int(fechas[-1])
        
        return None
    
    def obtener_tablas_productos(self):
        """Devuelve la lista de tablas de productos con su información"""
        return [
            {
                'nombre_tabla': 'ARTICULOS',
                'nombre_producto': 'Artículo',
                'campo_nombre': 'titulo',
                'campo_fecha': 'anio',
                'es_fecha_directa': True,
                'autores': 'autores',
                'campos_adicionales': ['clasificacion']  # Nuevo campo para artículos
            },
            {
                'nombre_tabla': 'LIBROS',
                'nombre_producto': 'Libro',
                'campo_nombre': 'titulo',
                'campo_fecha': 'anio',
                'es_fecha_directa': True,
                'autores': 'autores'
            },
            {
                'nombre_tabla': 'CAPITULOS_LIBROS',
                'nombre_producto': 'Capítulo de libro',
                'campo_nombre': 'titulo',
                'campo_fecha': 'anio',
                'es_fecha_directa': True,
                'autores': 'autores'
            },
            {
                'nombre_tabla': 'SOFTWARE',
                'nombre_producto': 'Software',
                'campo_nombre': 'nombre_software',
                'campo_fecha': 'anio',
                'es_fecha_directa': True,
                'autores': 'autores'
            },
            {
                'nombre_tabla': 'PROTOTIPOS',
                'nombre_producto': 'Prototipo',
                'campo_nombre': 'nombre_prototipo',
                'campo_fecha': 'anio',
                'es_fecha_directa': True,
                'autores': 'autores'
            },
            {
                'nombre_tabla': 'TRABAJOS_DIRIGIDOS',
                'nombre_producto': 'Trabajo dirigido',
                'campo_nombre': 'titulo',
                'campo_fecha': 'duracion',
                'es_fecha_directa': False,
                'autores': 'estudiantes'
            },
            {
                'nombre_tabla': 'EVENTOS_CIENTIFICOS',
                'nombre_producto': 'Evento científico',
                'campo_nombre': 'titulo',
                'campo_fecha': 'duracion',
                'es_fecha_directa': False,
                'autores': 'institucion'
            }
        ]
    
    def construir_filtro_fechas(self, anio=None, anio_inicio=None, anio_fin=None):
        """Construye la condición WHERE para filtro de fechas"""
        condiciones = []
        
        if anio:
            condiciones.append(f"fecha_anio = {anio}")
        
        if anio_inicio is not None and anio_fin is not None:
            condiciones.append(f"fecha_anio BETWEEN {anio_inicio} AND {anio_fin}")
        elif anio_inicio is not None:
            condiciones.append(f"fecha_anio >= {anio_inicio}")
        elif anio_fin is not None:
            condiciones.append(f"fecha_anio <= {anio_fin}")
        
        return " AND ".join(condiciones) if condiciones else None
    
    def consultar_productos(self, filtros):
        """
        Consulta productos según los filtros aplicados
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            resultados = []
            tablas = self.obtener_tablas_productos()
            
            # Filtrar tablas si se especificó un tipo de producto
            if filtros.get('tipo_producto'):
                tablas = [t for t in tablas if t['nombre_tabla'] == filtros['tipo_producto']]
            
            # Permitir tanto 'proyecto' como 'nombre_proyecto' para compatibilidad
            nombre_proyecto = filtros.get('nombre_proyecto') or filtros.get('proyecto')
            nombre_grupo = filtros.get('nombre_grupo') or filtros.get('grupo')
            clasificacion = filtros.get('clasificacion')
            issn = filtros.get('issn')
            tipo_producto = filtros.get('tipo_producto')

            # Si hay filtro ISSN y NO hay tipo_producto o tipo_producto es ARTICULOS
            # entonces obtener el nombre de la revista asociada al ISSN
            nombre_revista_issn = None
            if issn and (not tipo_producto or tipo_producto == 'ARTICULOS'):
                nombre_revista_issn, _ = self.obtener_revista_por_issn(issn)
                if not nombre_revista_issn:
                    print(f"Advertencia: No se encontró revista para el ISSN {issn}")
            
            # Procesar cada tabla
            for tabla in tablas:
                # Si hay filtro ISSN y NO es la tabla ARTICULOS, saltar esta tabla
                if issn and tabla['nombre_tabla'] != 'ARTICULOS':
                    continue

                # Obtener el nombre del campo de autores según la tabla
                campo_autores = tabla.get('autores', '')
                
                # Construir la consulta base
                query = f"""
                    SELECT 
                        g.id_grupo,
                        g.nombre_grupo,
                        g.cod_minciencias,
                        p.nombre_proyecto AS proyecto,
                        '{tabla['nombre_producto']}' AS tipo_producto,
                        t.{tabla['campo_nombre']} AS nombre_producto,
                        t.{tabla['campo_fecha']} AS fecha_original
                """
                
                # Agregar campos adicionales si existen (como clasificacion para artículos)
                if tabla.get('campos_adicionales'):
                    for campo in tabla['campos_adicionales']:
                        query += f", t.{campo} AS {campo}"
                else:
                    query += ", '' AS campo_adicional"
                
                # Agregar el campo de autores SOLO si existe
                if campo_autores:
                    query += f", t.{campo_autores} AS autores"
                else:
                    query += ", '' AS autores"
                
                query += f"""
                    FROM {tabla['nombre_tabla']} t
                    JOIN GRUPOINVESTIGACION g ON t.id_grupo = g.id_grupo
                    LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                """
                
                # Agregar WHERE según los filtros
                where_conditions = []
                
                if nombre_grupo:
                    where_conditions.append(f"g.nombre_grupo = '{nombre_grupo}'")
                elif nombre_proyecto:
                    where_conditions.append(f"p.nombre_proyecto = '{nombre_proyecto}'")
                
                # Aplicar filtro de clasificación si existe y es la tabla de artículos
                if clasificacion and tabla['nombre_tabla'] == 'ARTICULOS':
                    where_conditions.append(f"t.clasificacion = '{clasificacion}'")
                
                 # Aplicar filtro de ISSN (nombre_revista) para la tabla ARTICULOS
                if issn and nombre_revista_issn and tabla['nombre_tabla'] == 'ARTICULOS':
                    where_conditions.append(f"t.nombre_revista = '{nombre_revista_issn}'")

                if where_conditions:
                    query += " WHERE " + " AND ".join(where_conditions)
                
                self.cursor.execute(query)
                registros = self.cursor.fetchall()
                
                # Procesar cada registro para extraer año y aplicar filtros adicionales
                for reg in registros:
                    # Extraer año según el tipo de campo
                    if tabla['es_fecha_directa']:
                        fecha_anio = reg['fecha_original']
                    else:
                        fecha_anio = self.extraer_anio_duracion(reg['fecha_original'])
                    
                    # Aplicar filtro de nombre del producto
                    if filtros.get('nombre_producto'):
                        nombre_producto = reg['nombre_producto'] or ""
                        if filtros['nombre_producto'].lower() not in nombre_producto.lower():
                            continue
                    
                    # Aplicar filtro de año
                    if fecha_anio:
                        anio_cumple = True
                        if filtros.get('anio') and fecha_anio != filtros['anio']:
                            anio_cumple = False
                        if filtros.get('anio_inicio') and fecha_anio < filtros['anio_inicio']:
                            anio_cumple = False
                        if filtros.get('anio_fin') and fecha_anio > filtros['anio_fin']:
                            anio_cumple = False
                        
                        if not anio_cumple:
                            continue
                    elif filtros.get('anio') or filtros.get('anio_inicio') or filtros.get('anio_fin'):
                        # Si hay filtro de año pero el producto no tiene año, omitir
                        continue
                    
                    # Obtener autores, asegurándose de que no sea None
                    autores = reg.get('autores', '') or ''
                    
                    # Limpiar autores si contiene palabras clave
                    if autores and 'Autores:' in autores:
                        autores = autores.split('Autores:')[-1].strip()
                    elif autores and 'Nombre del estudiante:' in autores:
                        autores = autores.split('Nombre del estudiante:')[-1].strip()
                    elif autores and 'Nombre del estudiante' in autores:
                        autores = autores.split('Nombre del estudiante')[-1].strip()
                    
                    # Crear el registro base
                    registro = {
                        'id_grupo': reg['id_grupo'],
                        'nombre_grupo': reg['nombre_grupo'],
                        'cod_minciencias': reg['cod_minciencias'],
                        'proyecto': reg['proyecto'],
                        'tipo_producto': reg['tipo_producto'],
                        'nombre_producto': reg['nombre_producto'],
                        'anio': fecha_anio,
                        'fecha_original': reg['fecha_original'],
                        'autores': autores
                    }
                    
                    # Agregar clasificación si existe
                    if tabla.get('campos_adicionales') and 'clasificacion' in reg:
                        registro['clasificacion'] = reg['clasificacion']
                    
                    resultados.append(registro)
            
            # Aplicar agrupación si es necesario
            return self.aplicar_agrupacion(resultados, filtros)
            
        except Exception as e:
            print(f"Error consultando productos: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            self.cerrar_conexion()
    
    def obtener_revista_por_issn(self, issn):
        """
        Obtiene el nombre de la revista a partir de un ISSN
        Retorna: (nombre_revista, tipo_revista) o (None, None) si no se encuentra
        """
        if not issn:
            return None, None
        
        # Normalizar ISSN: eliminar guiones y espacios
        issn_normalizado = issn.replace('-', '').replace(' ', '').strip()
        
        try:
            if not self.conectar_bd():
                return None, None
            
            query = """
                SELECT 
                    COALESCE(rn.nombre, rh.nombre) AS nombre_revista,
                    CASE 
                        WHEN rn.revista_nacional_id IS NOT NULL THEN 'NACIONAL'
                        WHEN rh.revista_homologada_id IS NOT NULL THEN 'INTERNACIONAL'
                        ELSE NULL
                    END AS tipo_revista
                FROM issn i
                LEFT JOIN revista_nacional rn ON i.revista_nacional_id = rn.revista_nacional_id
                LEFT JOIN revista_homologada rh ON i.revista_homologada_id = rh.revista_homologada_id
                WHERE i.issn_normalizado = %s
            """
            self.cursor.execute(query, (issn_normalizado,))
            resultado = self.cursor.fetchone()
            
            if resultado:
                return resultado['nombre_revista'], resultado['tipo_revista']
            return None, None
            
        except Exception as e:
            print(f"Error buscando revista por ISSN: {e}")
            return None, None

    def aplicar_agrupacion(self, resultados, filtros):
        """
        Aplica agrupación según los filtros y devuelve el resultado formateado
        """
        if not resultados:
            return {'tipo': 'sin_resultados', 'datos': [], 'total': 0}
        
        # Verificar si hay filtros de año
        tiene_filtro_anio = (filtros.get('anio') or filtros.get('anio_inicio') or filtros.get('anio_fin'))

        # Caso 1: Sin filtros de grupo, proyecto, tipo_producto, nombre_producto, año
        # Debe mostrar los grupos y la cantidad de productos por tipo
        if (not filtros.get('nombre_grupo') and not filtros.get('nombre_proyecto') and 
            not filtros.get('tipo_producto') and not filtros.get('nombre_producto') and
            not tiene_filtro_anio):
            
            # Agrupar por grupo y tipo de producto
            grupos = {}
            for r in resultados:
                grupo_id = r['id_grupo']
                if grupo_id not in grupos:
                    grupos[grupo_id] = {
                        'id_grupo': grupo_id,
                        'nombre_grupo': r['nombre_grupo'],
                        'cod_minciencias': r['cod_minciencias'],
                        'proyecto': r['proyecto'],
                        'productos': {}
                    }
                
                tipo = r['tipo_producto']
                if tipo not in grupos[grupo_id]['productos']:
                    grupos[grupo_id]['productos'][tipo] = 0
                grupos[grupo_id]['productos'][tipo] += 1
            
            # Convertir a formato de salida
            datos = []
            for grupo in grupos.values():
                grupo_datos = {
                    'nombre_grupo': grupo['nombre_grupo'],
                    'cod_minciencias': grupo['cod_minciencias'],
                    'proyecto': grupo['proyecto']
                }
                # Agregar cada tipo de producto como columna
                for tipo, cantidad in grupo['productos'].items():
                    grupo_datos[tipo] = cantidad
                datos.append(grupo_datos)
            
            # Calcular totales por tipo de producto para el resumen
            totales_por_tipo = self.obtener_estadisticas_por_tipo(resultados)
            
            return {
                'tipo': 'grupos_con_productos',
                'datos': datos,
                'total_grupos': len(grupos),
                'total_productos': len(resultados),
                'productos_individuales': resultados,  # Lista de productos individuales para la tabla
                'estadisticas_por_tipo': totales_por_tipo  # Totales por tipo para el resumen
            }
        
        # Caso 2: Filtro por grupo o proyecto (con o sin año), sin filtro por tipo de producto
        if (filtros.get('nombre_grupo') or filtros.get('nombre_proyecto')) and not filtros.get('tipo_producto'):
            agrupados = {}
            for r in resultados:
                tipo = r['tipo_producto']
                if tipo not in agrupados:
                    agrupados[tipo] = {
                        'tipo_producto': tipo,
                        'cantidad': 0,
                        'productos': []
                    }
                agrupados[tipo]['cantidad'] += 1
                producto = {
                    'nombre': r['nombre_producto'],
                    'anio': r['anio'],
                    'autores': r['autores']
                }
                if 'clasificacion' in r:
                    producto['clasificacion'] = r['clasificacion']
                agrupados[tipo]['productos'].append(producto)
            
            # Calcular totales por tipo de producto
            totales_por_tipo = self.obtener_estadisticas_por_tipo(resultados)
            
            return {
                'tipo': 'agrupado_por_tipo',
                'grupo': filtros.get('nombre_grupo'),
                'proyecto': filtros.get('nombre_proyecto'),
                'datos': list(agrupados.values()),
                'total_productos': len(resultados),
                'productos_individuales': resultados,  # Lista de productos individuales
                'estadisticas_por_tipo': totales_por_tipo
            }
        
        # Caso 3: Consulta con filtros que devuelve lista de productos
        return {
            'tipo': 'lista_productos',
            'filtros_aplicados': filtros,
            'datos': resultados,
            'total': len(resultados),
            'estadisticas_por_tipo': self.obtener_estadisticas_por_tipo(resultados)
        }
    
    def consultar_grupos(self):
        """Consulta todos los grupos de investigación"""
        try:
            if not self.conectar_bd():
                return []
            
            query = """
                SELECT 
                    g.id_grupo, 
                    g.nombre_grupo, 
                    g.cod_minciencias, 
                    g.sigla, 
                    g.director, 
                    g.clasificacion,
                    p.nombre_proyecto AS proyecto
                FROM GRUPOINVESTIGACION g
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                ORDER BY g.nombre_grupo
            """
            self.cursor.execute(query)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error consultando grupos: {e}")
            return []
        finally:
            self.cerrar_conexion()
    
    def consultar_proyectos(self):
        """Consulta todos los proyectos curriculares"""
        try:
            if not self.conectar_bd():
                return []
            
            query = """
                SELECT id_proyecto, nombre_proyecto
                FROM PROYECTOS_CURRICULARES
                ORDER BY nombre_proyecto
            """
            self.cursor.execute(query)
            return self.cursor.fetchall()
        except Exception as e:
            print(f"Error consultando proyectos: {e}")
            return []
        finally:
            self.cerrar_conexion()
    
    def exportar_a_excel(self, resultados, ruta_destino):
        """Exporta los resultados a un archivo Excel siempre incluyendo una hoja de detalle"""
        try:
            if not resultados or not resultados.get('datos'):
                print("No hay datos para exportar")
                return False
            
            with pd.ExcelWriter(ruta_destino, engine='openpyxl') as writer:
                # Variable para saber si ya se creó la hoja de detalle
                detalle_creado = False
                
                # Caso 1: grupos
                if resultados['tipo'] == 'grupos':
                    df = pd.DataFrame(resultados['datos'])
                    df.to_excel(writer, sheet_name='Grupos_Investigacion', index=False)
                    detalle_creado = True
                
                # Caso 2: grupos_con_productos
                elif resultados['tipo'] == 'grupos_con_productos':
                    df = pd.DataFrame(resultados['datos'])
                    df.to_excel(writer, sheet_name='Grupos_Productos', index=False)
                    
                    # Hoja de detalle con productos individuales
                    if resultados.get('productos_individuales'):
                        df_detalle = pd.DataFrame(resultados['productos_individuales'])
                        # Seleccionar columnas relevantes
                        columnas_detalle = ['nombre_grupo', 'tipo_producto', 'nombre_producto', 'anio', 'autores', 'clasificacion']
                        columnas_existentes = [col for col in columnas_detalle if col in df_detalle.columns]
                        df_detalle = df_detalle[columnas_existentes]
                        # Renombrar columnas
                        df_detalle = df_detalle.rename(columns={
                            'nombre_grupo': 'Grupo de Investigación',
                            'tipo_producto': 'Tipo de Producto',
                            'nombre_producto': 'Nombre del Producto',
                            'anio': 'Año',
                            'autores': 'Autores',
                            'clasificacion': 'Clasificación'
                        })
                        df_detalle.to_excel(writer, sheet_name='Detalle', index=False)
                        detalle_creado = True
                
                # Caso 3: agrupado_por_tipo
                elif resultados['tipo'] == 'agrupado_por_tipo':
                    # Crear DataFrame con resumen por tipo
                    resumen = []
                    for item in resultados['datos']:
                        resumen.append({
                            'Tipo de Producto': item['tipo_producto'],
                            'Cantidad': item['cantidad']
                        })
                    df_resumen = pd.DataFrame(resumen)
                    df_resumen.to_excel(writer, sheet_name='Resumen', index=False)
                    
                    # Crear hoja de detalle desde productos_individuales
                    if resultados.get('productos_individuales'):
                        df_detalle = pd.DataFrame(resultados['productos_individuales'])
                        columnas_detalle = ['nombre_grupo', 'tipo_producto', 'nombre_producto', 'anio', 'autores', 'clasificacion']
                        columnas_existentes = [col for col in columnas_detalle if col in df_detalle.columns]
                        df_detalle = df_detalle[columnas_existentes]
                        df_detalle = df_detalle.rename(columns={
                            'nombre_grupo': 'Grupo de Investigación',
                            'tipo_producto': 'Tipo de Producto',
                            'nombre_producto': 'Nombre del Producto',
                            'anio': 'Año',
                            'autores': 'Autores',
                            'clasificacion': 'Clasificación'
                        })
                        df_detalle.to_excel(writer, sheet_name='Detalle', index=False)
                        detalle_creado = True
                    else:
                        # Si no hay productos_individuales, crear detalle desde los datos agrupados
                        detalle = []
                        for item in resultados['datos']:
                            for prod in item['productos']:
                                detalle_item = {
                                    'Tipo de Producto': item['tipo_producto'],
                                    'Nombre': prod['nombre'],
                                    'Año': prod['anio'],
                                    'Autores': prod['autores']
                                }
                                if 'clasificacion' in prod:
                                    detalle_item['Clasificación'] = prod['clasificacion']
                                detalle.append(detalle_item)
                        if detalle:
                            df_detalle = pd.DataFrame(detalle)
                            df_detalle.to_excel(writer, sheet_name='Detalle', index=False)
                            detalle_creado = True
                
                # Caso 4: lista_productos
                else:  # lista_productos
                    df = pd.DataFrame(resultados['datos'])
                    # Seleccionar columnas relevantes
                    columnas = ['nombre_grupo', 'proyecto', 'tipo_producto', 'nombre_producto', 'anio', 'autores']
                    if resultados['datos'] and 'clasificacion' in resultados['datos'][0]:
                        columnas.append('clasificacion')
                    df = df[[c for c in columnas if c in df.columns]]
                    
                    # Renombrar para mejor presentación como hoja de detalle
                    df = df.rename(columns={
                        'nombre_grupo': 'Grupo de Investigación',
                        'proyecto': 'Proyecto Curricular',
                        'tipo_producto': 'Tipo de Producto',
                        'nombre_producto': 'Nombre del Producto',
                        'anio': 'Año',
                        'autores': 'Autores',
                        'clasificacion': 'Clasificación'
                    })
                    df.to_excel(writer, sheet_name='Detalle', index=False)
                    detalle_creado = True
                
                # Si por algún motivo no se creó la hoja de detalle, crearla desde los datos originales
                if not detalle_creado and resultados.get('datos'):
                    df_detalle = pd.DataFrame(resultados['datos'])
                    df_detalle.to_excel(writer, sheet_name='Detalle', index=False)
            
            print(f"Exportado exitosamente a: {ruta_destino}")
            return True
            
        except Exception as e:
            print(f"Error exportando a Excel: {e}")
            import traceback
            traceback.print_exc()
            return False

    def obtener_datos_grafico_pastel_por_tipo_producto(self, anio_inicio: int = None, anio_fin: int = None):
        """
        Obtiene los datos para el gráfico de pastel: total de productos por tipo de producto
        Puede filtrar por rango de años
        
        Retorna:
        {
            'tipos_producto': [
                {'tipo': 'Artículos', 'total': 150, 'color': '#003366'},
                {'tipo': 'Libros', 'total': 30, 'color': '#ff6600'},
                ...
            ],
            'total_general': 500
        }
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            # Construir condición de fechas
            fecha_condition_articulos = ""
            fecha_condition_libros = ""
            fecha_condition_capitulos = ""
            fecha_condition_software = ""
            fecha_condition_prototipos = ""
            fecha_condition_trabajos = ""
            fecha_condition_eventos = ""
            params = []
            
            if anio_inicio and anio_fin:
                fecha_condition_articulos = "AND a.anio BETWEEN %s AND %s"
                fecha_condition_libros = "AND l.anio BETWEEN %s AND %s"
                fecha_condition_capitulos = "AND cl.anio BETWEEN %s AND %s"
                fecha_condition_software = "AND s.anio BETWEEN %s AND %s"
                fecha_condition_prototipos = "AND pr.anio BETWEEN %s AND %s"
                fecha_condition_trabajos = "AND td.duracion IS NOT NULL"  # Los trabajos dirigidos no tienen año directo
                fecha_condition_eventos = "AND ec.duracion IS NOT NULL"  # Los eventos no tienen año directo
                params = [anio_inicio, anio_fin, anio_inicio, anio_fin, 
                        anio_inicio, anio_fin, anio_inicio, anio_fin,
                        anio_inicio, anio_fin]
            elif anio_inicio:
                fecha_condition_articulos = "AND a.anio >= %s"
                fecha_condition_libros = "AND l.anio >= %s"
                fecha_condition_capitulos = "AND cl.anio >= %s"
                fecha_condition_software = "AND s.anio >= %s"
                fecha_condition_prototipos = "AND pr.anio >= %s"
                fecha_condition_trabajos = "AND td.duracion IS NOT NULL"
                fecha_condition_eventos = "AND ec.duracion IS NOT NULL"
                params = [anio_inicio, anio_inicio, anio_inicio, anio_inicio, anio_inicio]
            elif anio_fin:
                fecha_condition_articulos = "AND a.anio <= %s"
                fecha_condition_libros = "AND l.anio <= %s"
                fecha_condition_capitulos = "AND cl.anio <= %s"
                fecha_condition_software = "AND s.anio <= %s"
                fecha_condition_prototipos = "AND pr.anio <= %s"
                fecha_condition_trabajos = "AND td.duracion IS NOT NULL"
                fecha_condition_eventos = "AND ec.duracion IS NOT NULL"
                params = [anio_fin, anio_fin, anio_fin, anio_fin, anio_fin]
            
            # Consulta para obtener total de productos por tipo
            query = f"""
                SELECT 
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM ARTICULOS a
                        {fecha_condition_articulos if fecha_condition_articulos else ''}
                    ), 0) AS total_articulos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM LIBROS l
                        {fecha_condition_libros if fecha_condition_libros else ''}
                    ), 0) AS total_libros,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM CAPITULOS_LIBROS cl
                        {fecha_condition_capitulos if fecha_condition_capitulos else ''}
                    ), 0) AS total_capitulos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM SOFTWARE s
                        {fecha_condition_software if fecha_condition_software else ''}
                    ), 0) AS total_software,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM PROTOTIPOS pr
                        {fecha_condition_prototipos if fecha_condition_prototipos else ''}
                    ), 0) AS total_prototipos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM TRABAJOS_DIRIGIDOS td
                        {fecha_condition_trabajos if fecha_condition_trabajos else ''}
                    ), 0) AS total_trabajos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM EVENTOS_CIENTIFICOS ec
                        {fecha_condition_eventos if fecha_condition_eventos else ''}
                    ), 0) AS total_eventos
            """
            
            self.cursor.execute(query, params)
            resultado = self.cursor.fetchone()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            # Definir tipos de producto con sus colores
            tipos_producto = [
                {'tipo': 'Artículos', 'campo': 'total_articulos', 'color': '#003366', 'icono': '📄'},
                {'tipo': 'Libros', 'campo': 'total_libros', 'color': '#ff6600', 'icono': '📖'},
                {'tipo': 'Capítulos de Libros', 'campo': 'total_capitulos', 'color': '#2e7d32', 'icono': '📚'},
                {'tipo': 'Software', 'campo': 'total_software', 'color': '#1565c0', 'icono': '💻'},
                {'tipo': 'Prototipos', 'campo': 'total_prototipos', 'color': '#cd7f32', 'icono': '🔧'},
                {'tipo': 'Trabajos Dirigidos', 'campo': 'total_trabajos', 'color': '#9c27b0', 'icono': '🎓'},
                {'tipo': 'Eventos Científicos', 'campo': 'total_eventos', 'color': '#f44336', 'icono': '🔍'}
            ]
            
            datos_tipos = []
            total_general = 0
            
            for tipo in tipos_producto:
                total = resultado[tipo['campo']] if resultado else 0
                if total > 0:
                    datos_tipos.append({
                        'tipo': tipo['tipo'],
                        'total': total,
                        'color': tipo['color'],
                        'icono': tipo['icono']
                    })
                    total_general += total
            
            return {
                'tipos_producto': datos_tipos,
                'total_general': total_general
            }
            
        except Exception as e:
            print(f"Error obteniendo datos para gráfico de pastel por tipo: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            self.cerrar_conexion()


    def obtener_datos_grafico_barras_por_proyectos_y_tipo(self, anio_inicio: int = None, anio_fin: int = None):
        """
        Obtiene los datos para el gráfico de barras agrupado: 
        por cada proyecto curricular, muestra barras para cada tipo de producto
        
        Retorna:
        {
            'proyectos': ['Ingeniería de Sistemas', 'Ingeniería Catastral', ...],
            'tipos_producto': ['Artículos', 'Libros', ...],
            'datos': [
                {'proyecto': 'Ingeniería de Sistemas', 'Artículos': 45, 'Libros': 10, ...},
                ...
            ]
        }
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            # Construir condición de fechas
            fecha_condition = ""
            params = []
            
            if anio_inicio and anio_fin:
                fecha_condition = "AND a.anio BETWEEN %s AND %s"
            elif anio_inicio:
                fecha_condition = "AND a.anio >= %s"
            elif anio_fin:
                fecha_condition = "AND a.anio <= %s"
            
            # Consulta para obtener productos por proyecto y tipo
            query = f"""
                SELECT 
                    p.id_proyecto,
                    p.nombre_proyecto,
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM GRUPOINVESTIGACION g
                        JOIN ARTICULOS a ON a.id_grupo = g.id_grupo
                        WHERE g.id_proyecto = p.id_proyecto
                        {fecha_condition.replace('a.', 'a.') if fecha_condition else ''}
                    ), 0) AS articulos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM GRUPOINVESTIGACION g
                        JOIN LIBROS l ON l.id_grupo = g.id_grupo
                        WHERE g.id_proyecto = p.id_proyecto
                        {fecha_condition.replace('a.', 'l.') if fecha_condition else ''}
                    ), 0) AS libros,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM GRUPOINVESTIGACION g
                        JOIN CAPITULOS_LIBROS cl ON cl.id_grupo = g.id_grupo
                        WHERE g.id_proyecto = p.id_proyecto
                        {fecha_condition.replace('a.', 'cl.') if fecha_condition else ''}
                    ), 0) AS capitulos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM GRUPOINVESTIGACION g
                        JOIN SOFTWARE s ON s.id_grupo = g.id_grupo
                        WHERE g.id_proyecto = p.id_proyecto
                        {fecha_condition.replace('a.', 's.') if fecha_condition else ''}
                    ), 0) AS software,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM GRUPOINVESTIGACION g
                        JOIN PROTOTIPOS pr ON pr.id_grupo = g.id_grupo
                        WHERE g.id_proyecto = p.id_proyecto
                        {fecha_condition.replace('a.', 'pr.') if fecha_condition else ''}
                    ), 0) AS prototipos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM GRUPOINVESTIGACION g
                        JOIN TRABAJOS_DIRIGIDOS td ON td.id_grupo = g.id_proyecto
                        WHERE g.id_proyecto = p.id_proyecto
                    ), 0) AS trabajos_dirigidos,
                    
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM GRUPOINVESTIGACION g
                        JOIN EVENTOS_CIENTIFICOS ec ON ec.id_grupo = g.id_grupo
                        WHERE g.id_proyecto = p.id_proyecto
                    ), 0) AS eventos_cientificos
                    
                FROM PROYECTOS_CURRICULARES p
                ORDER BY p.nombre_proyecto
            """
            
            # Preparar parámetros
            if anio_inicio and anio_fin:
                params = [anio_inicio, anio_fin, anio_inicio, anio_fin, 
                        anio_inicio, anio_fin, anio_inicio, anio_fin,
                        anio_inicio, anio_fin]
            elif anio_inicio:
                params = [anio_inicio, anio_inicio, anio_inicio, anio_inicio, anio_inicio]
            elif anio_fin:
                params = [anio_fin, anio_fin, anio_fin, anio_fin, anio_fin]
            
            self.cursor.execute(query, params)
            resultados = self.cursor.fetchall()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            if not resultados:
                return None
            
            # Preparar datos para el gráfico
            proyectos = []
            datos = []
            
            # Tipos de producto en orden
            tipos_producto = ['articulos', 'libros', 'capitulos', 'software', 'prototipos', 'trabajos_dirigidos', 'eventos_cientificos']
            nombres_tipos = ['Artículos', 'Libros', 'Capítulos', 'Software', 'Prototipos', 'Trabajos Dirigidos', 'Eventos Científicos']
            
            for row in resultados:
                proyecto = row['nombre_proyecto']
                proyectos.append(proyecto)
                
                datos.append({
                    'proyecto': proyecto,
                    'Artículos': row['articulos'],
                    'Libros': row['libros'],
                    'Capítulos': row['capitulos'],
                    'Software': row['software'],
                    'Prototipos': row['prototipos'],
                    'Trabajos Dirigidos': row['trabajos_dirigidos'],
                    'Eventos Científicos': row['eventos_cientificos']
                })
            
            return {
                'proyectos': proyectos,
                'tipos_producto': nombres_tipos,
                'datos': datos
            }
            
        except Exception as e:
            print(f"Error obteniendo datos para gráfico de barras por proyectos: {e}")
            import traceback
            traceback.print_exc()
            return None
        finally:
            self.cerrar_conexion()

    def obtener_estadisticas_por_tipo(self, resultados):
        """
        Calcula estadísticas de totales por tipo de producto a partir de los resultados
        Retorna un diccionario con los totales por tipo
        """
        estadisticas = {
            'articulos': 0,
            'libros': 0,
            'capitulos': 0,
            'software': 0,
            'prototipos': 0,
            'trabajos_dirigidos': 0,
            'eventos_cientificos': 0
        }
        
        for r in resultados:
            tipo = r['tipo_producto']
            if tipo == 'Artículo':
                estadisticas['articulos'] += 1
            elif tipo == 'Libro':
                estadisticas['libros'] += 1
            elif tipo == 'Capítulo de libro':
                estadisticas['capitulos'] += 1
            elif tipo == 'Software':
                estadisticas['software'] += 1
            elif tipo == 'Prototipo':
                estadisticas['prototipos'] += 1
            elif tipo == 'Trabajo dirigido':
                estadisticas['trabajos_dirigidos'] += 1
            elif tipo == 'Evento científico':
                estadisticas['eventos_cientificos'] += 1
        
        return estadisticas

# Funciones globales para uso desde la interfaz gráfica
def consultar_productividad(filtros):
    """Función global para consultar productividad con filtros"""
    prod = Productividad()
    return prod.consultar_productos(filtros)


def obtener_grupos():
    """Función global para obtener lista de grupos"""
    prod = Productividad()
    return prod.consultar_grupos()


def obtener_proyectos():
    """Función global para obtener lista de proyectos"""
    prod = Productividad()
    return prod.consultar_proyectos()


def exportar_resultados(resultados, ruta_destino):
    """Función global para exportar resultados a Excel"""
    prod = Productividad()
    return prod.exportar_a_excel(resultados, ruta_destino)

def obtener_datos_grafico_pastel_por_tipo_producto(anio_inicio: int = None, anio_fin: int = None):
    """Función global para obtener datos del gráfico de pastel por tipo de producto"""
    prod = Productividad()
    return prod.obtener_datos_grafico_pastel_por_tipo_producto(anio_inicio, anio_fin)


def obtener_datos_grafico_barras_por_proyectos_y_tipo(anio_inicio: int = None, anio_fin: int = None):
    """Función global para obtener datos del gráfico de barras por proyectos y tipo de producto"""
    prod = Productividad()
    return prod.obtener_datos_grafico_barras_por_proyectos_y_tipo(anio_inicio, anio_fin)