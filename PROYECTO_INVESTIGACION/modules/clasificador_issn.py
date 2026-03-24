import sys
import os
import re
from datetime import datetime

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class ClasificadorISSN:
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
    
    def normalizar_issn(self, issn):
        """
        Normaliza el ISSN: elimina guiones, espacios y convierte a mayúsculas
        Ejemplo: "0123-4567" -> "01234567"
        """
        if not issn:
            return None
        
        # Limpiar caracteres no deseados
        issn_limpio = re.sub(r'[-\s]', '', str(issn).strip())
        
        # Asegurar que sea mayúscula (para la X final)
        issn_limpio = issn_limpio.upper()
        
        # Validar formato: 8 caracteres (4+4) con posible X al final
        if len(issn_limpio) == 8 and re.match(r'^\d{7}[\dX]$', issn_limpio):
            return issn_limpio
        elif len(issn_limpio) == 9 and re.match(r'^\d{4}[\dX]{5}$', issn_limpio):
            # Formato con guión pero sin separar correctamente
            return issn_limpio[:4] + issn_limpio[5:]
        
        return None
    
    def obtener_info_por_issn(self, issn):
        """
        Obtiene la información de la revista a partir del ISSN
        Retorna un diccionario con:
            - nombre: Nombre de la revista
            - tipo: 'Nacional' o 'Internacional'
            - clasificacion: Clasificación actual (A1, A2, B, C)
            - anio_vigencia: Año de la clasificación (para nacionales)
            - fecha_vigencia: Rango de fechas de vigencia (para internacionales)
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            # Normalizar el ISSN
            issn_normalizado = self.normalizar_issn(issn)
            if not issn_normalizado:
                print(f"ISSN inválido: {issn}")
                return None
            
            # Buscar el ISSN en la tabla
            query_issn = """
                SELECT 
                    i.revista_nacional_id,
                    i.revista_homologada_id
                FROM ISSN i
                WHERE i.issn_normalizado = %s
            """
            self.cursor.execute(query_issn, (issn_normalizado,))
            resultado_issn = self.cursor.fetchone()
            
            if not resultado_issn:
                print(f"ISSN {issn} no encontrado en la base de datos")
                return None
            
            # Determinar si es revista nacional o internacional
            if resultado_issn['revista_nacional_id']:
                return self._obtener_info_nacional(resultado_issn['revista_nacional_id'])
            elif resultado_issn['revista_homologada_id']:
                return self._obtener_info_internacional(resultado_issn['revista_homologada_id'])
            else:
                return None
                
        except Exception as e:
            print(f"Error obteniendo información del ISSN: {e}")
            return None
        finally:
            self.cerrar_conexion()
    
    def _obtener_info_nacional(self, revista_nacional_id):
        """Obtiene información de una revista nacional"""
        try:
            # Obtener nombre de la revista
            query_nombre = """
                SELECT nombre 
                FROM REVISTA_NACIONAL 
                WHERE revista_nacional_id = %s
            """
            self.cursor.execute(query_nombre, (revista_nacional_id,))
            revista = self.cursor.fetchone()
            
            if not revista:
                return None
            
            # Obtener la clasificación más reciente (por año)
            query_clasificacion = """
                SELECT anio, clasificacion 
                FROM PUBLICACION 
                WHERE revista_nacional_id = %s 
                ORDER BY anio DESC 
                LIMIT 1
            """
            self.cursor.execute(query_clasificacion, (revista_nacional_id,))
            clasificacion = self.cursor.fetchone()
            
            resultado = {
                'nombre': revista['nombre'],
                'tipo': 'Nacional',
                'revista_id': revista_nacional_id,
                'clasificacion': clasificacion['clasificacion'] if clasificacion else 'Sin clasificación',
                'anio_vigencia': clasificacion['anio'] if clasificacion else None,
                'fecha_vigencia': None
            }
            
            return resultado
            
        except Exception as e:
            print(f"Error obteniendo información de revista nacional: {e}")
            return None
    
    def _obtener_info_internacional(self, revista_homologada_id):
        """Obtiene información de una revista internacional (homologada)"""
        try:
            # Obtener nombre de la revista
            query_nombre = """
                SELECT nombre 
                FROM REVISTA_HOMOLOGADA 
                WHERE revista_homologada_id = %s
            """
            self.cursor.execute(query_nombre, (revista_homologada_id,))
            revista = self.cursor.fetchone()
            
            if not revista:
                return None
            
            # Obtener la vigencia actual (fecha actual dentro del rango)
            fecha_actual = datetime.now().date()
            
            query_vigencia = """
                SELECT fecha_inicial, fecha_final, clasificacion 
                FROM VIGENCIA 
                WHERE revista_homologada_id = %s 
                AND %s BETWEEN fecha_inicial AND fecha_final
                ORDER BY fecha_inicial DESC
                LIMIT 1
            """
            self.cursor.execute(query_vigencia, (revista_homologada_id, fecha_actual))
            vigencia = self.cursor.fetchone()
            
            # Si no hay vigencia actual, buscar la más reciente
            if not vigencia:
                query_vigencia = """
                    SELECT fecha_inicial, fecha_final, clasificacion 
                    FROM VIGENCIA 
                    WHERE revista_homologada_id = %s 
                    ORDER BY fecha_inicial DESC 
                    LIMIT 1
                """
                self.cursor.execute(query_vigencia, (revista_homologada_id,))
                vigencia = self.cursor.fetchone()
            
            resultado = {
                'nombre': revista['nombre'],
                'tipo': 'Internacional',
                'revista_id': revista_homologada_id,
                'clasificacion': vigencia['clasificacion'] if vigencia else 'Sin clasificación',
                'anio_vigencia': None,
                'fecha_vigencia': f"{vigencia['fecha_inicial']} - {vigencia['fecha_final']}" if vigencia else None
            }
            
            return resultado
            
        except Exception as e:
            print(f"Error obteniendo información de revista internacional: {e}")
            return None
    
    def obtener_clasificacion_por_issn(self, issn):
        """
        Método simplificado: solo devuelve la clasificación de la revista
        """
        info = self.obtener_info_por_issn(issn)
        if info:
            return info['clasificacion']
        return None
    
    def obtener_nombre_por_issn(self, issn):
        """
        Método simplificado: solo devuelve el nombre de la revista
        """
        info = self.obtener_info_por_issn(issn)
        if info:
            return info['nombre']
        return None
    
    def clasificar_articulo(self, issn, nombre_revista=None):
        """
        Clasifica un artículo basado en su ISSN (y opcionalmente su nombre)
        Retorna un diccionario con la clasificación y tipo de revista
        """
        # Primero intentar por ISSN
        info = self.obtener_info_por_issn(issn)
        
        if info:
            return {
                'encontrado': True,
                'nombre': info['nombre'],
                'tipo': info['tipo'],
                'clasificacion': info['clasificacion'],
                'metodo': 'ISSN'
            }
        
        # Si no se encontró por ISSN y tenemos nombre, buscar por nombre
        if nombre_revista and self.conectar_bd():
            try:
                nombre_normalizado = nombre_revista.lower().strip()
                
                # Buscar en revistas nacionales
                query_nac = """
                    SELECT revista_nacional_id, nombre 
                    FROM REVISTA_NACIONAL 
                    WHERE LOWER(nombre) LIKE %s
                    LIMIT 1
                """
                self.cursor.execute(query_nac, (f'%{nombre_normalizado}%',))
                nacional = self.cursor.fetchone()
                
                if nacional:
                    info_nacional = self._obtener_info_nacional(nacional['revista_nacional_id'])
                    if info_nacional:
                        info_nacional['metodo'] = 'Nombre (aproximado)'
                        return info_nacional
                
                # Buscar en revistas internacionales
                query_hom = """
                    SELECT revista_homologada_id, nombre 
                    FROM REVISTA_HOMOLOGADA 
                    WHERE LOWER(nombre) LIKE %s
                    LIMIT 1
                """
                self.cursor.execute(query_hom, (f'%{nombre_normalizado}%',))
                homologada = self.cursor.fetchone()
                
                if homologada:
                    info_homologada = self._obtener_info_internacional(homologada['revista_homologada_id'])
                    if info_homologada:
                        info_homologada['metodo'] = 'Nombre (aproximado)'
                        return info_homologada
                        
            except Exception as e:
                print(f"Error buscando por nombre: {e}")
            finally:
                self.cerrar_conexion()
        
        return {
            'encontrado': False,
            'issn': issn,
            'nombre': nombre_revista,
            'tipo': 'No clasificada',
            'clasificacion': 'Sin clasificación',
            'metodo': 'No encontrado'
        }


# Funciones globales para uso desde otros módulos
def obtener_info_por_issn(issn):
    """Función global para obtener información de una revista por ISSN"""
    clasificador = ClasificadorISSN()
    return clasificador.obtener_info_por_issn(issn)


def obtener_clasificacion_por_issn(issn):
    """Función global para obtener solo la clasificación"""
    clasificador = ClasificadorISSN()
    return clasificador.obtener_clasificacion_por_issn(issn)


def obtener_nombre_por_issn(issn):
    """Función global para obtener solo el nombre de la revista"""
    clasificador = ClasificadorISSN()
    return clasificador.obtener_nombre_por_issn(issn)


def clasificar_articulo(issn, nombre_revista=None):
    """Función global para clasificar un artículo"""
    clasificador = ClasificadorISSN()
    return clasificador.clasificar_articulo(issn, nombre_revista)


# Para pruebas independientes
if __name__ == "__main__":
    print("=== Clasificador de Revistas por ISSN ===\n")
    
    # Ejemplo de prueba
    issn_prueba = "0123-4567"  # Cambiar por un ISSN real
    
    clasificador = ClasificadorISSN()
    
    print(f"Buscando información para ISSN: {issn_prueba}")
    print("-" * 50)
    
    info = clasificador.obtener_info_por_issn(issn_prueba)
    
    if info:
        print(f"Revista: {info['nombre']}")
        print(f"Tipo: {info['tipo']}")
        print(f"Clasificación: {info['clasificacion']}")
        if info['anio_vigencia']:
            print(f"Año de vigencia: {info['anio_vigencia']}")
        if info['fecha_vigencia']:
            print(f"Vigencia: {info['fecha_vigencia']}")
    else:
        print("No se encontró información para este ISSN")