import pandas as pd
import os
import sys
from unidecode import unidecode
import re
from datetime import datetime

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from backend.shared.domain.value_objects import ISSN, NombreRevista
from backend.shared.infrastructure.database.mysql_connection import get_connection

class GuardarArticulo:
    def __init__(self, catalogo=None):
        self.connection = None
        self.cursor = None
        self.id_grupo_actual = None
        # Puerto CatalogoRevistas (lo implementa el slice `revistas`). Cuando
        # no se inyecta se conserva la lógica histórica de este adaptador.
        self.catalogo = catalogo
        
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
    
    def extraer_issn(self, texto):
        """Extrae el ISSN de un texto (formato XXXX-XXXX)"""
        texto = str(texto)
        print(f"texto en extraer_issn: {texto}")
        # Patrón ISSN: 4 dígitos - 4 dígitos (puede tener o sin guión)
        match = re.search(r'\b(\d{4})-?(\d{3}[\dX])\b', texto, re.I)
        if match:
            # Normalizar a formato sin guión para BD
            return f"{match.group(1)}{match.group(2)}"
        
        # Buscar ISSN: después de la palabra ISSN
        match = re.search(r'ISSN:?\s*(\d{4})-?(\d{3}[\dX])', texto, re.I)
        if match:
            return f"{match.group(1)}{match.group(2)}"
        
        return None
    
    def buscar_clasificacion_por_issn(self, issn_normalizado, anio_publicacion):
        """
        Busca la clasificación de una revista por su ISSN y año de publicación
        
        Retorna:
            - La clasificación (A1, A2, B, C) si se encuentra
            - None si no se encuentra
        """
        try:
            if not issn_normalizado or not anio_publicacion:
                return None
            
            # Convertir año a entero
            try:
                anio = int(anio_publicacion)
            except:
                return None
            
            # Buscar en la tabla ISSN para obtener el tipo de revista
            query_issn = """
                SELECT 
                    revista_nacional_id,
                    revista_homologada_id
                FROM issn 
                WHERE issn_normalizado = %s
            """
            self.cursor.execute(query_issn, (issn_normalizado,))
            resultado_issn = self.cursor.fetchone()
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            if not resultado_issn:
                return None
            
            # Caso 1: Revista Nacional
            if resultado_issn['revista_nacional_id'] is not None:
                # Buscar en PUBLICACION por año
                query_nacional = """
                    SELECT clasificacion
                    FROM publicacion
                    WHERE revista_nacional_id = %s AND anio = %s
                """
                self.cursor.execute(query_nacional, (
                    resultado_issn['revista_nacional_id'],
                    anio
                ))
                resultado = self.cursor.fetchone()
                # Consumir resultados pendientes
                while self.cursor.nextset():
                    pass
                
                if resultado:
                    print(f" Clasificacion encontrada (Nacional, {anio}): {resultado['clasificacion']}")
                    return resultado['clasificacion']
                else:
                    # Si no hay clasificación para ese año específico, buscar la más reciente anterior
                    query_reciente = """
                        SELECT clasificacion, anio
                        FROM publicacion
                        WHERE revista_nacional_id = %s AND anio <= %s
                        ORDER BY anio DESC
                        LIMIT 1
                    """
                    self.cursor.execute(query_reciente, (
                        resultado_issn['revista_nacional_id'],
                        anio
                    ))
                    resultado_reciente = self.cursor.fetchone()
                    # Consumir resultados pendientes
                    while self.cursor.nextset():
                        pass
                    
                    if resultado_reciente:
                        print(f"Clasificacion encontrada (Nacional, año {resultado_reciente['anio']}): {resultado_reciente['clasificacion']}")
                        return resultado_reciente['clasificacion']
                    else:
                        print(f" No se encontro clasificacion para la revista nacional en {anio}")
                        return None
            
            # Caso 2: Revista Homologada (Internacional)
            elif resultado_issn['revista_homologada_id'] is not None:
                # Obtener fecha actual para comparar con vigencia
                fecha_actual = datetime.now().date()
                anio_actual = fecha_actual.year
                
                # Para revistas internacionales, debemos verificar la vigencia en la fecha
                # Primero, crear una fecha aproximada del artículo (1 de enero del año de publicación)
                fecha_articulo = datetime(anio, 1, 1).date()
                
                # Buscar en VIGENCIA si el año está dentro de algún período
                query_internacional = """
                    SELECT clasificacion, fecha_inicial, fecha_final
                    FROM vigencia
                    WHERE revista_homologada_id = %s 
                    AND fecha_inicial <= %s 
                    AND fecha_final >= %s
                """
                self.cursor.execute(query_internacional, (
                    resultado_issn['revista_homologada_id'],
                    fecha_articulo,
                    fecha_articulo
                ))
                resultado = self.cursor.fetchone()
                # Consumir resultados pendientes
                while self.cursor.nextset():
                    pass
                
                if resultado:
                    print(f"Clasificacion encontrada (Internacional, {anio}): {resultado['clasificacion']}")
                    return resultado['clasificacion']
                else:
                    # Si no hay vigencia exacta, buscar la vigencia más reciente que inició antes
                    query_reciente = """
                        SELECT clasificacion, fecha_inicial, fecha_final
                        FROM vigencia
                        WHERE revista_homologada_id = %s 
                        AND fecha_inicial <= %s
                        ORDER BY fecha_inicial DESC
                        LIMIT 1
                    """
                    self.cursor.execute(query_reciente, (
                        resultado_issn['revista_homologada_id'],
                        fecha_articulo
                    ))
                    resultado_reciente = self.cursor.fetchone()
                    # Consumir resultados pendientes
                    while self.cursor.nextset():
                        pass
                    
                    if resultado_reciente:
                        print(f" Clasificacion encontrada (Internacional, vigente desde {resultado_reciente['fecha_inicial']}): {resultado_reciente['clasificacion']}")
                        return resultado_reciente['clasificacion']
                    else:
                        print(f"No se encontro vigencia para la revista internacional en {anio}")
                        return None
            
            return None
            
        except Exception as e:
            print(f" Error buscando clasificacion por ISSN: {e}")
            return None
    
    def buscar_clasificacion_por_nombre(self, nombre_revista, anio_publicacion):
        """
        Busca la clasificación por nombre de revista (fallback cuando no hay ISSN)
        """
        try:
            if not nombre_revista or not anio_publicacion:
                return None
            
            nombre_normalizado = self.normalizar_texto(nombre_revista)
            
            # 1. Buscar en revistas nacionales
            query_nac = """
                SELECT rn.revista_nacional_id, p.clasificacion, p.anio
                FROM revista_nacional rn
                INNER JOIN publicacion p ON rn.revista_nacional_id = p.revista_nacional_id
                WHERE LOWER(rn.nombre) LIKE %s AND p.anio = %s
            """
            self.cursor.execute(query_nac, (f'%{nombre_normalizado}%', int(anio_publicacion)))
            resultado = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if resultado:
                print(f"Clasificacion encontrada por nombre (Nacional): {resultado['clasificacion']}")
                return resultado['clasificacion']
            
            # 2. Si no se encuentra por año exacto, buscar la más reciente
            query_nac_reciente = """
                SELECT rn.revista_nacional_id, p.clasificacion, p.anio
                FROM revista_nacional rn
                INNER JOIN publicacion p ON rn.revista_nacional_id = p.revista_nacional_id
                WHERE LOWER(rn.nombre) LIKE %s AND p.anio <= %s
                ORDER BY p.anio DESC
                LIMIT 1
            """
            self.cursor.execute(query_nac_reciente, (f'%{nombre_normalizado}%', int(anio_publicacion)))
            resultado = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if resultado:
                print(f"Clasificacion encontrada por nombre (Nacional, año {resultado['anio']}): {resultado['clasificacion']}")
                return resultado['clasificacion']
            
            # 3. Buscar en revistas homologadas (internacionales)
            fecha_articulo = datetime(int(anio_publicacion), 1, 1).date()
            
            query_hom = """
                SELECT rh.revista_homologada_id, v.clasificacion, v.fecha_inicial, v.fecha_final
                FROM revista_homologada rh
                INNER JOIN vigencia v ON rh.revista_homologada_id = v.revista_homologada_id
                WHERE LOWER(rh.nombre) LIKE %s 
                AND v.fecha_inicial <= %s 
                AND v.fecha_final >= %s
            """
            self.cursor.execute(query_hom, (f'%{nombre_normalizado}%', fecha_articulo, fecha_articulo))
            resultado = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if resultado:
                print(f"Clasificacion encontrada por nombre (Internacional): {resultado['clasificacion']}")
                return resultado['clasificacion']
            
            # 4. Si no hay vigencia exacta, buscar la más reciente
            query_hom_reciente = """
                SELECT rh.revista_homologada_id, v.clasificacion, v.fecha_inicial
                FROM revista_homologada rh
                INNER JOIN vigencia v ON rh.revista_homologada_id = v.revista_homologada_id
                WHERE LOWER(rh.nombre) LIKE %s 
                AND v.fecha_inicial <= %s
                ORDER BY v.fecha_inicial DESC
                LIMIT 1
            """
            self.cursor.execute(query_hom_reciente, (f'%{nombre_normalizado}%', fecha_articulo))
            resultado = self.cursor.fetchone()
            while self.cursor.nextset():
                pass
            
            if resultado:
                print(f"Clasificacion encontrada por nombre (Internacional, vigente desde {resultado['fecha_inicial']}): {resultado['clasificacion']}")
                return resultado['clasificacion']
            
            return None
            
        except Exception as e:
            print(f"Error buscando clasificacion por nombre: {e}")
            return None
    
    def obtener_clasificacion_articulo(self, nombre_revista, texto_completo, anio_publicacion, tipo_revista):
        """
        Obtiene la clasificación de un artículo buscando primero por ISSN, luego por nombre
        
        Parámetros:
            - tipo_revista: 1 = Nacional, 2 = Internacional
        """
        if not anio_publicacion:
            # Si no hay año, asignar según tipo de revista
            return 'RNNI' if tipo_revista == 1 else 'RINI'
        
        # 1. Intentar por ISSN
        issn = self.extraer_issn(texto_completo)
        print(f"ISSN obtenido: {issn}")
        if issn:
            clasificacion = self.buscar_clasificacion_por_issn(issn, anio_publicacion)
            if clasificacion:
                return clasificacion
        
        # 2. Si no se encontró por ISSN, intentar por nombre
        if nombre_revista and len(nombre_revista) > 3:
            clasificacion = self.buscar_clasificacion_por_nombre(nombre_revista, anio_publicacion)
            if clasificacion:
                return clasificacion
        
        # 3. Si no se encontró clasificación, asignar según tipo de revista
        if tipo_revista == 1:
            print(f"No se encontro clasificacion para revista nacional: {nombre_revista} ({anio_publicacion}) - Asignando RNNI")
            return 'RNNI'
        else:
            print(f" No se encontro clasificacion para revista internacional: {nombre_revista} ({anio_publicacion}) - Asignando RINI")
            return 'RINI'
    
    def determinar_tipo_revista(self, nombre_revista, texto_completo):
        """
        Determina si una revista es nacional (1) o internacional (2)
        Primero busca por ISSN, luego por nombre
        """
        try:
            # 1. Intentar con ISSN
            issn = self.extraer_issn(texto_completo)
            if issn:
                # Buscar en la tabla issn
                query = """
                    SELECT 
                        i.issn_normalizado,
                        CASE 
                            WHEN i.revista_nacional_id IS NOT NULL THEN 1
                            WHEN i.revista_homologada_id IS NOT NULL THEN 2
                            ELSE NULL
                        END as tipo_revista
                    FROM issn i
                    WHERE i.issn_normalizado = %s
                """
                self.cursor.execute(query, (issn,))
                resultado = self.cursor.fetchone()
                while self.cursor.nextset():
                    pass

                # Consumir resultados pendientes
                while self.cursor.nextset():
                    pass
                
                if resultado and resultado['tipo_revista']:
                    print(f"ISSN {issn} encontrado: {'Nacional' if resultado['tipo_revista'] == 1 else 'Internacional'}")
                    return resultado['tipo_revista']
            
            # 2. Si no se encontró por ISSN, intentar por nombre
            if nombre_revista and len(nombre_revista) > 3:
                nombre_normalizado = self.normalizar_texto(nombre_revista)
                
                # Buscar en revistas nacionales
                query_nac = "SELECT revista_nacional_id FROM revista_nacional WHERE LOWER(nombre) LIKE %s"
                self.cursor.execute(query_nac, (f'%{nombre_normalizado}%',))
                if self.cursor.fetchone():
                    # Consumir resultados pendientes
                    while self.cursor.nextset():
                        pass
                    print(f" Revista nacional encontrada por nombre: {nombre_revista}")
                    return 1
                
                # Buscar en revistas homologadas (internacionales)
                query_hom = "SELECT revista_homologada_id FROM revista_homologada WHERE LOWER(nombre) LIKE %s"
                self.cursor.execute(query_hom, (f'%{nombre_normalizado}%',))
                if self.cursor.fetchone():
                    # Consumir resultados pendientes
                    while self.cursor.nextset():
                        pass
                    print(f"Revista internacional encontrada por nombre: {nombre_revista}")
                    return 2
            
            # 3. Si no se encontró, devolver 2 (internacional) por defecto
            return 2
            
        except Exception as e:
            print(f"Error determinando tipo de revista: {e}")
            return 2  # Por defecto, internacional
    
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
                print(f"  No se encontro el grupo: {nombre_grupo}")
                return None
        except Exception as e:
            print(f"  Error obteniendo ID del grupo: {e}")
            return None
    
    def extraer_anio(self, texto):
        """Extrae el año de un texto"""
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
        
        # Patrón 4: Año después de "pags:" o "págs:"
        match = re.search(r'pags:.*?,\s*(19|20)\d{2}', texto, re.I)
        if match:
            anio_match = re.search(r'(19|20)\d{2}', match.group(0))
            if anio_match:
                return anio_match.group(0)
        
        # Patrón 5: Año después de "año:" 
        match = re.search(r'a[ñn]o:?\s*(19|20)\d{2}', texto, re.I)
        if match:
            return match.group(0).split(':')[-1].strip()
        
        # Patrón 6: Año como 4 dígitos rodeado de espacios o al final
        match = re.search(r'\b(19|20)\d{2}\b', texto)
        if match:
            return match.group(0)
        
        return None
    
    def extraer_doi(self, texto):
        """Extrae el DOI de un texto"""
        texto = str(texto)
        
        # Patrón 1: DOI después de "DOI:" 
        match = re.search(r'DOI[:=]\s*(10\.\d{4,9}/[-._;()/:A-Z0-9]+)', texto, re.I)
        if match:
            return match.group(1)
        
        # Patrón 2: DOI después de "doi:" 
        match = re.search(r'doi[:=]\s*(10\.\d{4,9}/[-._;()/:A-Z0-9]+)', texto, re.I)
        if match:
            return match.group(1)
        
        # Patrón 3: Solo el DOI como número
        match = re.search(r'(10\.\d{4,9}/[-._;()/:A-Z0-9]+)', texto, re.I)
        if match:
            return match.group(1)
        
        return ''
    
    def extraer_revista(self, texto):
        """Extrae el nombre de la revista del texto de GrupLAC."""

        texto = str(texto)
        if not texto.strip():
            return ''

        # 1. Recortar a partir del ISSN/ISBN y limpiar país/comas.
        nombre = NombreRevista.desde_texto_crudo(texto).value
        if nombre:
            return self.limpiar_texto(nombre)

        # 2. Sin ISSN ni comas: se limpian los patrones antiguos.
        partes = texto.split(',')
        if len(partes) > 1:
            posible_revista = NombreRevista.desde_texto_crudo(partes[0]).value
            if len(posible_revista) > 3 and 'http' not in posible_revista.lower():
                return self.limpiar_texto(posible_revista)

        # Patrón: buscar después de "Revista" o "Journal"
        match = re.search(r'(Revista|Journal|Proceedings|Lecture Notes)[^,]+', texto, re.I)
        if match:
            return self.limpiar_texto(match.group(0))

        # Si nada funciona, tomar el texto completo
        return self.limpiar_texto(texto)[:300]

    def obtener_ids_revista(self, nombre_revista, issn_extraido):
        """
        Obtiene los IDs de la revista en las tablas nacional y homologada.

        Busca primero por ISSN y luego por nombre. Devuelve una tupla con
        (revista_nacional_id, revista_homologada_id); ambos son None cuando la
        revista no se encuentra en el catálogo.
        """
        revista_nacional_id = None
        revista_homologada_id = None
        try:
            if issn_extraido:
                query_issn = """
                    SELECT
                        revista_nacional_id,
                        revista_homologada_id
                    FROM issn
                    WHERE issn_normalizado = %s
                """
                self.cursor.execute(query_issn, (issn_extraido,))
                resultado_issn = self.cursor.fetchone()
                while self.cursor.nextset():
                    pass
                if resultado_issn:
                    return (
                        resultado_issn['revista_nacional_id'],
                        resultado_issn['revista_homologada_id']
                    )

            if nombre_revista and len(str(nombre_revista).strip()) > 3:
                nombre_normalizado = self.normalizar_texto(nombre_revista)

                query_nac = """
                    SELECT revista_nacional_id
                    FROM revista_nacional
                    WHERE LOWER(nombre) LIKE %s
                    LIMIT 1
                """
                self.cursor.execute(query_nac, (f'%{nombre_normalizado}%',))
                resultado_nac = self.cursor.fetchone()
                while self.cursor.nextset():
                    pass
                if resultado_nac:
                    return (resultado_nac.get('revista_nacional_id'), None)

                query_hom = """
                    SELECT revista_homologada_id
                    FROM revista_homologada
                    WHERE LOWER(nombre) LIKE %s
                    LIMIT 1
                """
                self.cursor.execute(query_hom, (f'%{nombre_normalizado}%',))
                resultado_hom = self.cursor.fetchone()
                while self.cursor.nextset():
                    pass
                if resultado_hom:
                    return (None, resultado_hom.get('revista_homologada_id'))

            return (revista_nacional_id, revista_homologada_id)
        except Exception as e:
            print(f" Error obteniendo IDs de revista: {e}")
            return (None, None)

    def resolver_en_catalogo(self, nombre_revista, texto_completo, anio):
        """Resuelve la revista contra el puerto `CatalogoRevistas`.
        Devuelve dict con `tipo_revista`, `clasificacion` y `nombre`, o None si
        el slice de revistas no está disponible."""

        if self.catalogo is None:
            return None
        try:
            vo = ISSN.intentar(self.extraer_issn(texto_completo))
            issn = vo.normalizado() if vo else None
            resuelta = self.catalogo.resolver(
                anio, issn=issn, nombre_revista=nombre_revista
            )
            if not resuelta:
                return None
            return {
                'tipo_revista': resuelta.tipo_revista,
                'clasificacion': resuelta.clasificacion,
                'nombre': resuelta.nombre or nombre_revista,
                'metodo': resuelta.origen,
            }
        except Exception as e:
            print(f" Error consultando el catalogo de revistas: {e}")
            return None
    
    def guardar(self, datos_articulo, nombre_grupo):
        """Guarda un artículo en la tabla ARTICULOS"""
        try:
            # Verificar que tenemos los datos mínimos
            if not datos_articulo.get('titulo'):
                return False
            
            # Verificar que tenemos año válido
            anio = datos_articulo.get('anio')
            if not anio:
                print(f"Articulo sin año, omitiendo: {datos_articulo.get('titulo', '')[:50]}...")
                return False
            
            # Obtener ID del grupo
            id_grupo = self.obtener_id_grupo(nombre_grupo)
            if not id_grupo:
                return False
            
            # Extraer ISSN del texto_completo
            issn = self.extraer_issn(datos_articulo.get('texto_completo', ''))
            print(f"ISSN extraído: {issn}")
            
            # Limpiar los campos para guardar y comparar
            titulo_normalizado  = (self.limpiar_texto(datos_articulo.get('titulo', ''))).lower()[:300]
            autores_normalizado  = (self.limpiar_texto(datos_articulo.get('autores', ''))).lower()[:300]
            
            # Verificar si el artículo ya existe (para no duplicar)
            query_check = """
                SELECT id_articulo FROM ARTICULOS 
                WHERE id_grupo = %s AND LOWER(TRIM(titulo)) = %s AND anio = %s AND LOWER(TRIM(autores)) = %s
            """
            self.cursor.execute(query_check, (
                id_grupo,
                titulo_normalizado,
                anio,
                autores_normalizado
            ))
            existente = self.cursor.fetchone()

            # Consumir cualquier resultado pendiente
            while self.cursor.nextset():
                pass
                
            if existente:
                print(f"Articulo ya existe (ID: {existente['id_articulo']})")
                return False
            
            # Resolver la revista contra el catálogo (puerto compartido).
            # Prioridad: ISSN -> nombre canónico -> RINI/RNNI.
            nombre_texto = datos_articulo.get('nombre_revista', '')
            catalogo = self.resolver_en_catalogo(
                nombre_texto,
                datos_articulo.get('texto_completo', ''),
                anio
            )
            if catalogo and catalogo.get('clasificacion'):
                tipo_revista = catalogo['tipo_revista']
                clasificacion = catalogo['clasificacion']
                # El catálogo es la fuente de verdad del nombre canónico.
                nombre_texto = catalogo.get('nombre') or nombre_texto
                print(f"Clasificacion del catalogo ({catalogo['metodo']}): {clasificacion}")
            else:
                tipo_revista = self.determinar_tipo_revista(
                    nombre_texto,
                    datos_articulo.get('texto_completo', '')
                )
                clasificacion = self.obtener_clasificacion_articulo(
                    nombre_texto,
                    datos_articulo.get('texto_completo', ''),
                    anio,
                    tipo_revista
                )
            
            # Obtener los IDs de la revista para la relación directa. Si la
            # revista no está en el catálogo, ambos quedan vacíos.
            revista_nacional_id, revista_homologada_id = self.obtener_ids_revista(
                nombre_texto,
                issn
            )

            # Insertar nuevo artículo
            query = """
                INSERT INTO ARTICULOS 
                (id_grupo, tipo_produccion, titulo, anio, doi, autores, 
                nombre_revista, tipo_revista, clasificacion, verificacion, issn, estado,
                revista_nacional_id, revista_homologada_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            valores = (
                id_grupo,
                1,  # tipo_produccion por defecto para artículos
                self.limpiar_texto(datos_articulo.get('titulo', ''))[:300],
                anio,
                self.limpiar_texto(datos_articulo.get('doi', ''))[:50],
                self.limpiar_texto(datos_articulo.get('autores', ''))[:300],
                self.limpiar_texto(nombre_texto)[:300],
                tipo_revista,  # 1 = Nacional, 2 = Internacional
                clasificacion,  # A1, A2, B, C, RNNI o RINI
                datos_articulo.get('verificacion', 0),
                issn[:15] if issn else None,
                1,   # estado activo
                revista_nacional_id,
                revista_homologada_id
            )
            
            self.cursor.execute(query, valores)
            self.connection.commit()

            # Consumir cualquier resultado pendiente después del INSERT
            while self.cursor.nextset():
                pass
            
            tipo_revista_str = "Nacional" if tipo_revista == 1 else "Internacional"
            print(f"    Articulo guardado [{tipo_revista_str}, Clasificacion: {clasificacion}]: {datos_articulo.get('titulo', '')[:50]}...")
            return True
            
        except Exception as e:
            print(f"     Error al guardar articulo: {e}")
            self.connection.rollback()
            return False
    
    def procesar_excel(self, ruta_archivo, url_index):
        """Procesa un archivo Excel y extrae los artículos"""
        try:
            print(f"\n[PROCESANDO] Articulos de: {os.path.basename(ruta_archivo)}")
            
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
                print("  No se encontraron hojas de articulos")
                return
            
            print(f"  Hojas de articulos encontradas: {hojas_articulos}")
            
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
            print(f"    Procesando articulos principales...")
            i = 0
            total_nuevos = 0
            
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
                                    'verificacion': 1,
                                    'texto_completo': revista_texto  # Guardar para buscar ISSN
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_nuevos += 1
                                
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
                                    'verificacion': 0,
                                    'texto_completo': revista_texto  # Guardar para buscar ISSN
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_nuevos += 1
                                
                                i += 3
                            else:
                                break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando articulo en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total articulos principales guardados: {total_nuevos}")
            return total_nuevos
            
        except Exception as e:
            print(f"Error procesando articulos principales: {e}")
    
    def procesar_otros_articulos(self, df, nombre_grupo):
        """Procesa la hoja de Otros artículos publicados"""
        try:
            print(f"    Procesando otros articulos...")
            i = 0
            total_nuevos = 0
            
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
                                    'verificacion': 1,
                                    'texto_completo': revista_texto  # Guardar para buscar ISSN
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_nuevos += 1
                                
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
                                    'verificacion': 0,
                                    'texto_completo': revista_texto  # Guardar para buscar ISSN
                                }
                                
                                if self.guardar(articulo, nombre_grupo):
                                    total_nuevos += 1
                                
                                i += 3
                            else:
                                break
                    else:
                        i += 1
                        
                except Exception as e:
                    print(f"    Error procesando otro articulo en indice {i}")
                    i += 1
                    continue
            
            print(f"    Total otros articulos guardados: {total_nuevos}")
            return total_nuevos
            
        except Exception as e:
            print(f"Error procesando otros articulos: {e}")

def procesar_con_estadisticas(ruta_archivo_excel, url_index):
    """Procesa y retorna cuántos artículos NUEVOS se agregaron"""
    guardar = crear_guardar_articulo()
    total_nuevos = 0
    
    try:
        if guardar.conectar_bd():
            print(f"\n[PROCESANDO] Articulos de: {os.path.basename(ruta_archivo_excel)}")
            
            # Extraer nombre del grupo
            nombre_archivo = os.path.basename(ruta_archivo_excel)
            try:
                nombre_grupo = nombre_archivo.split('. ', 1)[1].replace('.xlsx', '')
            except:
                nombre_grupo = nombre_archivo.replace('.xlsx', '')
            
            print(f"  Grupo: {nombre_grupo}")
            
            # Cargar el libro de Excel
            excel_data = pd.ExcelFile(ruta_archivo_excel)
            
            # Buscar hojas de artículos
            hojas_articulos = []
            for hoja in excel_data.sheet_names:
                hoja_normalizada = guardar.normalizar_texto(hoja)
                if 'articulos' in hoja_normalizada and 'publicados' in hoja_normalizada:
                    hojas_articulos.append(hoja)
                elif 'otros articulos' in hoja_normalizada:
                    hojas_articulos.append(hoja)
            
            # Procesar cada hoja
            for hoja in hojas_articulos:
                try:
                    print(f"\n  Procesando hoja: '{hoja}'")
                    df = pd.read_excel(ruta_archivo_excel, sheet_name=hoja, header=None)
                    
                    if 'otros' in guardar.normalizar_texto(hoja):
                        total_nuevos += guardar.procesar_otros_articulos(df, nombre_grupo)
                    else:
                        total_nuevos += guardar.procesar_articulos_principales(df, nombre_grupo)
                        
                except Exception as e:
                    print(f"  Error procesando hoja {hoja}: {e}")
                    continue
            
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_articulo: {e}")
    finally:
        guardar.cerrar_conexion()
    
    return total_nuevos
    

# Función principal para ser llamada desde mainBD.py
def _catalogo_por_defecto():
    """Construye el adaptador del catálogo de revistas bajo demanda.

    El import es local para que `actualizacion_productos` no dependa de
    `revistas` en tiempo de importacion (solo al usarse)."""
    try:
        from backend.revistas.infrastructure.adapters.catalogo_mysql import (
            MySQLCatalogoRevistas,
        )
        return MySQLCatalogoRevistas()
    except Exception:
        return None


def crear_guardar_articulo(catalogo=None):
    """Instancia el adaptador con el puerto del catálogo de revistas."""
    return GuardarArticulo(
        catalogo if catalogo is not None else _catalogo_por_defecto()
    )


def procesar(ruta_archivo_excel, url_index):
    """Función principal que será llamada desde mainBD.py"""
    guardar = crear_guardar_articulo()
    
    try:
        if guardar.conectar_bd():
            guardar.procesar_excel(ruta_archivo_excel, url_index)
            while guardar.cursor and guardar.cursor.nextset():
                pass
        else:
            print("  Error: No se pudo conectar a la base de datos")
    except Exception as e:
        print(f"  Error en guardar_articulo: {e}")
    finally:
        guardar.cerrar_conexion()
