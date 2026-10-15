import os
import pandas as pd
from datetime import datetime
import re
from backend.shared.infrastructure.database.mysql_connection import get_connection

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
            # Filtros de revista (solo aplican a ARTICULOS, por la relación
            # directa con revista_nacional / revista_homologada).
            tipo_revista = (filtros.get('tipo_revista') or '').strip().upper()
            nombre_revista = (filtros.get('nombre_revista') or '').strip()
            tiene_filtro_revista = bool(tipo_revista or nombre_revista)

            # Limpiar ISSN (eliminar guiones y espacios)
            issn_limpio = None
            if issn:
                issn_limpio = issn.replace('-', '').replace(' ', '').strip().upper()
                print(f"Buscando artículos con ISSN: {issn_limpio}")
            
            # Si hay filtro por proyecto, obtener los IDs de los grupos asociados a ese proyecto
            grupos_ids_por_proyecto = None
            if nombre_proyecto:
                # Obtener el ID del proyecto por su nombre
                query_proyecto = "SELECT id_proyecto FROM PROYECTOS_CURRICULARES WHERE nombre_proyecto = %s"
                self.cursor.execute(query_proyecto, (nombre_proyecto,))
                proyecto_result = self.cursor.fetchone()
                while self.cursor.nextset():
                    pass
                
                if proyecto_result:
                    id_proyecto = proyecto_result['id_proyecto']
                    
                    # Obtener todos los grupos asociados a este proyecto
                    query_grupos = """
                        SELECT DISTINCT g.id_grupo
                        FROM GRUPOINVESTIGACION g
                        WHERE g.id_proyecto = %s
                        UNION
                        SELECT pg.id_grupo
                        FROM PROYECTOS_GRUPO pg
                        WHERE pg.id_proyecto = %s
                    """
                    self.cursor.execute(query_grupos, (id_proyecto, id_proyecto))
                    grupos_asociados = self.cursor.fetchall()
                    while self.cursor.nextset():
                        pass
                    
                    grupos_ids_por_proyecto = [row['id_grupo'] for row in grupos_asociados]
                    print(f"Proyecto '{nombre_proyecto}' tiene {len(grupos_ids_por_proyecto)} grupos asociados (incluyendo adicionales)")
                else:
                    print(f"No se encontró el proyecto: {nombre_proyecto}")
                    grupos_ids_por_proyecto = []

                if grupos_ids_por_proyecto == []:
                    print(f"Proyecto '{nombre_proyecto}' no tiene grupos asociados")
                    return self.aplicar_agrupacion([], filtros)

            # Procesar cada tabla
            for tabla in tablas:
                # Si hay filtro de revista o ISSN y NO es la tabla ARTICULOS, saltar esta tabla
                if (issn or tiene_filtro_revista) and tabla['nombre_tabla'] != 'ARTICULOS':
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

                # Agregar campo ISSN para la tabla ARTICULOS
                if tabla['nombre_tabla'] == 'ARTICULOS':
                    query += f", t.issn AS issn"
                
                query += f"""
                    FROM {tabla['nombre_tabla']} t
                    JOIN GRUPOINVESTIGACION g ON t.id_grupo = g.id_grupo
                    LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                """

                # Cruzar con el catálogo de revistas cuando hay filtro de revista
                if tiene_filtro_revista and tabla['nombre_tabla'] == 'ARTICULOS':
                    query += """
                    LEFT JOIN revista_nacional rn ON t.revista_nacional_id = rn.revista_nacional_id
                    LEFT JOIN revista_homologada rh ON t.revista_homologada_id = rh.revista_homologada_id
                    """
                
                # Agregar WHERE según los filtros
                where_conditions = []
                params = []
                
                if nombre_grupo:
                    where_conditions.append("g.nombre_grupo = %s")
                    params.append(nombre_grupo)
                elif nombre_proyecto and grupos_ids_por_proyecto:
                    # Usar los IDs de grupos asociados al proyecto (incluyendo adicionales)
                    placeholders = ','.join(['%s'] * len(grupos_ids_por_proyecto))
                    where_conditions.append(f"g.id_grupo IN ({placeholders})")
                    params.extend(grupos_ids_por_proyecto)
                
                # Aplicar filtro de clasificación si existe y es la tabla de artículos
                if clasificacion and tabla['nombre_tabla'] == 'ARTICULOS':
                    where_conditions.append("t.clasificacion = %s")
                    params.append(clasificacion)
                
                 # Aplicar filtro de ISSN (nombre_revista) para la tabla ARTICULOS
                if issn_limpio and tabla['nombre_tabla'] == 'ARTICULOS':
                    where_conditions.append("t.issn = %s")
                    params.append(issn_limpio)

                # Aplicar filtros de revista (tipo y nombre) para la tabla ARTICULOS
                if tiene_filtro_revista and tabla['nombre_tabla'] == 'ARTICULOS':
                    if tipo_revista == 'NACIONAL':
                        where_conditions.append("t.revista_nacional_id IS NOT NULL")
                    elif tipo_revista == 'HOMOLOGADA':
                        where_conditions.append("t.revista_homologada_id IS NOT NULL")
                    elif tipo_revista:
                        # Tipo desconocido: no hay coincidencias posibles
                        where_conditions.append("1 = 0")
                    if nombre_revista:
                        where_conditions.append(
                            "LOWER(TRIM(COALESCE(rn.nombre, rh.nombre))) = LOWER(TRIM(%s))"
                        )
                        params.append(nombre_revista)

                if where_conditions:
                    query += " WHERE " + " AND ".join(where_conditions)
                
                print(f"Ejecutando consulta para {tabla['nombre_tabla']} con {len(params)} parámetros")
                self.cursor.execute(query, params)
                
                registros = self.cursor.fetchall()
                while self.cursor.nextset():
                    pass
                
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

                    # Agregar ISSN si existe
                    if 'issn' in reg and reg['issn']:
                        registro['issn'] = reg['issn']
                    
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
    
    def listar_revistas(self, tipo=None, texto=None, limite=50):
        """Lista las revistas del catálogo que tienen artículos registrados.

        Solo devuelve revistas referenciadas por ARTICULOS (vía
        revista_nacional_id / revista_homologada_id), para que el filtro del
        frontend siempre tenga resultados. `texto` filtra por subcadena del
        nombre y `limite` acota la respuesta para el autocompletado.
        """
        try:
            if not self.conectar_bd():
                return []

            consultas = []
            params = []
            patron = f"%{texto.lower()}%" if texto else None

            if tipo in (None, 'NACIONAL'):
                consultas.append("""
                    SELECT DISTINCT rn.nombre AS nombre, 'NACIONAL' AS tipo
                    FROM revista_nacional rn
                    INNER JOIN ARTICULOS a ON a.revista_nacional_id = rn.revista_nacional_id
                """ + ("WHERE LOWER(rn.nombre) LIKE %s" if patron else ""))
                if patron:
                    params.append(patron)

            if tipo in (None, 'HOMOLOGADA'):
                consultas.append("""
                    SELECT DISTINCT rh.nombre AS nombre, 'HOMOLOGADA' AS tipo
                    FROM revista_homologada rh
                    INNER JOIN ARTICULOS a ON a.revista_homologada_id = rh.revista_homologada_id
                """ + ("WHERE LOWER(rh.nombre) LIKE %s" if patron else ""))
                if patron:
                    params.append(patron)

            if not consultas:
                return []

            query = " UNION ".join(f"({consulta})" for consulta in consultas)
            query += " ORDER BY nombre LIMIT %s"
            params.append(int(limite))

            self.cursor.execute(query, params)
            filas = self.cursor.fetchall()
            while self.cursor.nextset():
                pass

            return [
                {"valor": fila["nombre"], "label": fila["nombre"], "tipo": fila["tipo"]}
                for fila in (filas or [])
            ]
        except Exception as e:
            print(f"Error listando revistas: {e}")
            return []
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
        """Consulta todos los grupos de investigación con sus proyectos asociados
        (proyecto principal y proyectos adicionales)"""
        try:
            if not self.conectar_bd():
                return []
            
            # Primero obtener todos los grupos con su proyecto principal
            query = """
                SELECT 
                    g.id_grupo, 
                    g.nombre_grupo, 
                    g.cod_minciencias, 
                    g.sigla, 
                    g.director, 
                    g.clasificacion,
                    p.nombre_proyecto AS proyecto_principal,
                    g.varios_proyectos_curriculares
                FROM GRUPOINVESTIGACION g
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                ORDER BY g.nombre_grupo
            """
            self.cursor.execute(query)
            grupos = self.cursor.fetchall()
            
            while self.cursor.nextset():
                pass
            
            # Para cada grupo, obtener sus proyectos adicionales
            resultados = []
            for grupo in grupos:
                grupo_dict = dict(grupo)
                
                # Obtener proyectos adicionales si el grupo tiene varios_proyectos_curriculares = True
                if grupo_dict.get('varios_proyectos_curriculares'):
                    query_adicionales = """
                        SELECT p.id_proyecto, p.nombre_proyecto
                        FROM PROYECTOS_GRUPO pg
                        JOIN PROYECTOS_CURRICULARES p ON pg.id_proyecto = p.id_proyecto
                        WHERE pg.id_grupo = %s
                    """
                    self.cursor.execute(query_adicionales, (grupo_dict['id_grupo'],))
                    proyectos_adicionales = self.cursor.fetchall()
                    
                    while self.cursor.nextset():
                        pass
                    
                    # Construir la cadena de proyectos para mostrar
                    proyectos_nombres = [grupo_dict.get('proyecto_principal', '')]
                    for proy in proyectos_adicionales:
                        if proy['nombre_proyecto'] != grupo_dict.get('proyecto_principal'):
                            proyectos_nombres.append(proy['nombre_proyecto'])
                    
                    # Unir los nombres de los proyectos con coma
                    grupo_dict['proyecto'] = ', '.join([p for p in proyectos_nombres if p])
                    grupo_dict['proyectos_adicionales'] = list(proyectos_adicionales)
                else:
                    grupo_dict['proyecto'] = grupo_dict.get('proyecto_principal', '')
                    grupo_dict['proyectos_adicionales'] = []
                
                # Eliminar el campo auxiliar
                if 'proyecto_principal' in grupo_dict:
                    del grupo_dict['proyecto_principal']
                
                resultados.append(grupo_dict)
            
            return resultados
            
        except Exception as e:
            print(f"Error consultando grupos: {e}")
            import traceback
            traceback.print_exc()
            return []
        finally:
            self.cerrar_conexion()
    
    def consultar_proyectos(self):
        """Consulta todos los proyectos curriculares que tienen al menos un grupo asociado
        (ya sea como proyecto principal o como proyecto adicional en PROYECTOS_GRUPO)"""
        try:
            if not self.conectar_bd():
                return []
            # Se deshabilita la consulta para obtener proyectos que tienen al menos un grupo asociado
            query = """
                SELECT DISTINCT 
                    p.id_proyecto, 
                    p.nombre_proyecto
                FROM PROYECTOS_CURRICULARES p
                ORDER BY p.nombre_proyecto
            """
                # WHERE EXISTS (
                #     SELECT 1 FROM GRUPOINVESTIGACION g WHERE g.id_proyecto = p.id_proyecto
                #     UNION
                #     SELECT 1 FROM PROYECTOS_GRUPO pg WHERE pg.id_proyecto = p.id_proyecto
                # )
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            return resultados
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
                {'tipo': 'Artículos', 'campo': 'total_articulos', 'color': '#003366', 'icono': './Artículo.png'},
                {'tipo': 'Libros', 'campo': 'total_libros', 'color': '#ff6600', 'icono': './Libro.png'},
                {'tipo': 'Capítulos de Libros', 'campo': 'total_capitulos', 'color': '#2e7d32', 'icono': './CapLibro.png'},
                {'tipo': 'Software', 'campo': 'total_software', 'color': '#1565c0', 'icono': './Software.png'},
                {'tipo': 'Prototipos', 'campo': 'total_prototipos', 'color': '#cd7f32', 'icono': './Prototipo.png'},
                {'tipo': 'Trabajos Dirigidos', 'campo': 'total_trabajos', 'color': '#9c27b0', 'icono': './TDirigidos.png'},
                {'tipo': 'Eventos Científicos', 'campo': 'total_eventos', 'color': '#f44336', 'icono': './Eventos.png'}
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
        También toma los proyectos adicionales de los grupos (PROYECTOS_GRUPO)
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
            
            # Construir condición de fechas para cada tipo de tabla
            def build_date_condition(table_alias):
                if anio_inicio and anio_fin:
                    return f"AND {table_alias}.anio BETWEEN %s AND %s"
                elif anio_inicio:
                    return f"AND {table_alias}.anio >= %s"
                elif anio_fin:
                    return f"AND {table_alias}.anio <= %s"
                return ""
            
            # Consulta para obtener todos los grupos por proyecto (principales + adicionales)
            # Primero obtenemos los proyectos y sus grupos
            query_grupos_por_proyecto = """
                SELECT 
                    p.id_proyecto,
                    p.nombre_proyecto,
                    g.id_grupo
                FROM PROYECTOS_CURRICULARES p
                LEFT JOIN GRUPOINVESTIGACION g ON g.id_proyecto = p.id_proyecto
                UNION
                SELECT 
                    p.id_proyecto,
                    p.nombre_proyecto,
                    pg.id_grupo
                FROM PROYECTOS_CURRICULARES p
                INNER JOIN PROYECTOS_GRUPO pg ON pg.id_proyecto = p.id_proyecto
            """
            
            self.cursor.execute(query_grupos_por_proyecto)
            grupos_por_proyecto = self.cursor.fetchall()
            while self.cursor.nextset():
                pass
            
            # Organizar grupos por proyecto
            proyectos_map = {}
            for row in grupos_por_proyecto:
                id_proyecto = row['id_proyecto']
                nombre_proyecto = row['nombre_proyecto']
                id_grupo = row['id_grupo']
                
                if id_proyecto not in proyectos_map:
                    proyectos_map[id_proyecto] = {
                        'nombre': nombre_proyecto,
                        'grupos': []
                    }
                if id_grupo:
                    proyectos_map[id_proyecto]['grupos'].append(id_grupo)
            
            # Para cada proyecto, contar productos por tipo
            resultados = []
            
            for id_proyecto, data in proyectos_map.items():
                nombre_proyecto = data['nombre']
                grupos_ids = data['grupos']
                
                if not grupos_ids:
                    # Si no hay grupos, agregar con ceros
                    resultados.append({
                        'nombre_proyecto': nombre_proyecto,
                        'articulos': 0,
                        'libros': 0,
                        'capitulos': 0,
                        'software': 0,
                        'prototipos': 0,
                        'trabajos_dirigidos': 0,
                        'eventos_cientificos': 0
                    })
                    continue
                
                # Crear placeholders para la consulta IN
                placeholders = ','.join(['%s'] * len(grupos_ids))
                
                # Contar artículos
                date_cond = build_date_condition('a')
                query_articulos = f"""
                    SELECT COUNT(*) as total
                    FROM ARTICULOS a
                    WHERE a.id_grupo IN ({placeholders})
                    {date_cond}
                """
                params = list(grupos_ids)
                if anio_inicio and anio_fin:
                    params.extend([anio_inicio, anio_fin])
                elif anio_inicio:
                    params.append(anio_inicio)
                elif anio_fin:
                    params.append(anio_fin)
                
                self.cursor.execute(query_articulos, params)
                total_articulos = self.cursor.fetchone()['total']
                while self.cursor.nextset():
                    pass
                
                # Contar libros
                date_cond = build_date_condition('l')
                query_libros = f"""
                    SELECT COUNT(*) as total
                    FROM LIBROS l
                    WHERE l.id_grupo IN ({placeholders})
                    {date_cond}
                """
                self.cursor.execute(query_libros, params[:len(grupos_ids)] + (params[len(grupos_ids):] if len(params) > len(grupos_ids) else []))
                total_libros = self.cursor.fetchone()['total']
                while self.cursor.nextset():
                    pass
                
                # Contar capítulos
                date_cond = build_date_condition('c')
                query_capitulos = f"""
                    SELECT COUNT(*) as total
                    FROM CAPITULOS_LIBROS c
                    WHERE c.id_grupo IN ({placeholders})
                    {date_cond}
                """
                self.cursor.execute(query_capitulos, params[:len(grupos_ids)] + (params[len(grupos_ids):] if len(params) > len(grupos_ids) else []))
                total_capitulos = self.cursor.fetchone()['total']
                while self.cursor.nextset():
                    pass
                
                # Contar software
                date_cond = build_date_condition('s')
                query_software = f"""
                    SELECT COUNT(*) as total
                    FROM SOFTWARE s
                    WHERE s.id_grupo IN ({placeholders})
                    {date_cond}
                """
                self.cursor.execute(query_software, params[:len(grupos_ids)] + (params[len(grupos_ids):] if len(params) > len(grupos_ids) else []))
                total_software = self.cursor.fetchone()['total']
                while self.cursor.nextset():
                    pass
                
                # Contar prototipos
                date_cond = build_date_condition('p')
                query_prototipos = f"""
                    SELECT COUNT(*) as total
                    FROM PROTOTIPOS p
                    WHERE p.id_grupo IN ({placeholders})
                    {date_cond}
                """
                self.cursor.execute(query_prototipos, params[:len(grupos_ids)] + (params[len(grupos_ids):] if len(params) > len(grupos_ids) else []))
                total_prototipos = self.cursor.fetchone()['total']
                while self.cursor.nextset():
                    pass
                
                # Contar trabajos dirigidos (no tienen año, no aplica filtro de fecha)
                query_trabajos = f"""
                    SELECT COUNT(*) as total
                    FROM TRABAJOS_DIRIGIDOS td
                    WHERE td.id_grupo IN ({placeholders})
                """
                self.cursor.execute(query_trabajos, grupos_ids)
                total_trabajos = self.cursor.fetchone()['total']
                while self.cursor.nextset():
                    pass
                
                # Contar eventos científicos (no tienen año, no aplica filtro de fecha)
                query_eventos = f"""
                    SELECT COUNT(*) as total
                    FROM EVENTOS_CIENTIFICOS ec
                    WHERE ec.id_grupo IN ({placeholders})
                """
                self.cursor.execute(query_eventos, grupos_ids)
                total_eventos = self.cursor.fetchone()['total']
                while self.cursor.nextset():
                    pass
                
                resultados.append({
                    'nombre_proyecto': nombre_proyecto,
                    'articulos': total_articulos,
                    'libros': total_libros,
                    'capitulos': total_capitulos,
                    'software': total_software,
                    'prototipos': total_prototipos,
                    'trabajos_dirigidos': total_trabajos,
                    'eventos_cientificos': total_eventos
                })
            
            if not resultados:
                return None
            
            # Preparar datos para el gráfico
            proyectos = []
            datos = []
            
            # Nombres de tipos para mostrar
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

    def obtener_grupos_por_proyecto_completo(id_proyecto):
        """
        Obtiene todos los grupos asociados a un proyecto:
        - Los que tienen id_proyecto = id_proyecto (grupos principales)
        - Los que están en PROYECTOS_GRUPO (grupos adicionales)
        """
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        
        query = """
            SELECT DISTINCT g.id_grupo
            FROM GRUPOINVESTIGACION g
            WHERE g.id_proyecto = %s
            UNION
            SELECT pg.id_grupo
            FROM PROYECTOS_GRUPO pg
            WHERE pg.id_proyecto = %s
        """
        
        cursor.execute(query, (id_proyecto, id_proyecto))
        resultados = cursor.fetchall()
        
        while cursor.nextset():
            pass
        
        grupos_ids = [row['id_grupo'] for row in resultados]
        
        cursor.close()
        conn.close()
        
        return grupos_ids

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
