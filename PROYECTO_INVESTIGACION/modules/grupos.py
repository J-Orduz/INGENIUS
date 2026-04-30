import sys
import os
from typing import Optional, Dict, Any

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class Grupos:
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
    
    def obtener_todos_los_grupos(self):
        """
        Obtiene toda la información de todos los grupos de investigación
        Retorna una lista de diccionarios con todos los campos de GRUPOINVESTIGACION
        y el nombre del proyecto curricular asociado
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return []
            
            query = """
                SELECT 
                    g.id_grupo,
                    g.id_proyecto,
                    p.nombre_proyecto AS proyecto_curricular,
                    g.cod_minciencias,
                    g.nombre_grupo,
                    g.sigla,
                    g.director,
                    g.clasificacion,
                    g.lineas_investigacion,
                    g.num_proyectos_recursos_especie,
                    g.correo,
                    g.areas_conocimiento,
                    g.link_gruplac,
                    g.link_pagina_web,
                    g.estado,
                    g.varios_proyectos_curriculares
                FROM GRUPOINVESTIGACION g
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                ORDER BY g.nombre_grupo
            """
            
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            # Para cada grupo, obtener proyectos adicionales si varios_proyectos_curriculares es True
            for grupo in resultados:
                if grupo.get('varios_proyectos_curriculares'):
                    grupo['proyectos_adicionales'] = self.obtener_proyectos_adicionales_por_grupo(grupo['id_grupo'])
                else:
                    grupo['proyectos_adicionales'] = []

            return resultados
            
        except Exception as e:
            print(f"Error obteniendo todos los grupos: {e}")
            return []
        finally:
            self.cerrar_conexion()
    
    def obtener_grupo_por_id(self, id_grupo: int):
        """
        Obtiene toda la información de un grupo específico por su ID
        Retorna un diccionario con todos los campos del grupo
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            query = """
                SELECT 
                    g.id_grupo,
                    g.id_proyecto,
                    p.nombre_proyecto AS proyecto_curricular,
                    g.cod_minciencias,
                    g.nombre_grupo,
                    g.sigla,
                    g.director,
                    g.clasificacion,
                    g.lineas_investigacion,
                    g.num_proyectos_recursos_especie,
                    g.correo,
                    g.areas_conocimiento,
                    g.link_gruplac,
                    g.link_pagina_web,
                    g.estado
                FROM GRUPOINVESTIGACION g
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                WHERE g.id_grupo = %s
            """
            
            self.cursor.execute(query, (id_grupo,))
            resultado = self.cursor.fetchone()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            return resultado
            
        except Exception as e:
            print(f"Error obteniendo grupo por ID {id_grupo}: {e}")
            return None
        finally:
            self.cerrar_conexion()
    
    def obtener_grupos_por_proyecto(self, id_proyecto: int):
        """
        Obtiene todos los grupos que pertenecen a un proyecto curricular específico
        Retorna una lista de diccionarios
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return []
            
            query = """
                SELECT 
                    g.id_grupo,
                    g.id_proyecto,
                    p.nombre_proyecto AS proyecto_curricular,
                    g.cod_minciencias,
                    g.nombre_grupo,
                    g.sigla,
                    g.director,
                    g.clasificacion,
                    g.lineas_investigacion,
                    g.num_proyectos_recursos_especie,
                    g.correo,
                    g.areas_conocimiento,
                    g.link_gruplac,
                    g.link_pagina_web,
                    g.estado
                FROM GRUPOINVESTIGACION g
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                WHERE g.id_proyecto = %s
                ORDER BY g.nombre_grupo
            """
            
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            return resultados
            
        except Exception as e:
            print(f"Error obteniendo grupos por proyecto {id_proyecto}: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_productos_por_grupo(self, id_grupo: int):
        """
        Obtiene la cantidad de cada tipo de producto para un grupo específico
        Retorna un diccionario con los conteos de cada producto
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return None
            
            # Consulta para obtener todos los conteos en una sola consulta
            query = """
                SELECT 
                    -- Artículos nacionales
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM ARTICULOS a 
                        WHERE a.id_grupo = %s 
                        AND a.tipo_revista = 1
                    ), 0) AS articulos_nacionales,
                    
                    -- Artículos internacionales
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM ARTICULOS a 
                        WHERE a.id_grupo = %s 
                        AND a.tipo_revista = 2
                    ), 0) AS articulos_internacionales,
                    
                    -- Eventos científicos
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM EVENTOS_CIENTIFICOS e 
                        WHERE e.id_grupo = %s
                    ), 0) AS eventos_cientificos,
                    
                    -- Capítulos de libros
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM CAPITULOS_LIBROS cl 
                        WHERE cl.id_grupo = %s
                    ), 0) AS capitulos_libros,
                    
                    -- Libros
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM LIBROS l 
                        WHERE l.id_grupo = %s
                    ), 0) AS libros,
                    
                    -- Prototipos
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM PROTOTIPOS p 
                        WHERE p.id_grupo = %s
                    ), 0) AS prototipos,
                    
                    -- Software
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM SOFTWARE s 
                        WHERE s.id_grupo = %s
                    ), 0) AS software,
                    
                    -- Trabajos dirigidos
                    COALESCE((
                        SELECT COUNT(*) 
                        FROM TRABAJOS_DIRIGIDOS td 
                        WHERE td.id_grupo = %s
                    ), 0) AS trabajos_dirigidos
            """
            
            self.cursor.execute(query, (id_grupo, id_grupo, id_grupo, id_grupo, 
                                        id_grupo, id_grupo, id_grupo, id_grupo))
            resultado = self.cursor.fetchone()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            if resultado:
                # Calcular total de productos
                total_productos = (
                    resultado['articulos_nacionales'] +
                    resultado['articulos_internacionales'] +
                    resultado['eventos_cientificos'] +
                    resultado['capitulos_libros'] +
                    resultado['libros'] +
                    resultado['prototipos'] +
                    resultado['software'] +
                    resultado['trabajos_dirigidos']
                )
                
                return {
                    'articulos_nacionales': resultado['articulos_nacionales'],
                    'articulos_internacionales': resultado['articulos_internacionales'],
                    'eventos_cientificos': resultado['eventos_cientificos'],
                    'capitulos_libros': resultado['capitulos_libros'],
                    'libros': resultado['libros'],
                    'prototipos': resultado['prototipos'],
                    'software': resultado['software'],
                    'trabajos_dirigidos': resultado['trabajos_dirigidos'],
                    'total_productos': total_productos
                }
            
            return None
            
        except Exception as e:
            print(f"Error obteniendo productos del grupo {id_grupo}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def validar_id_grupo(self, id_grupo: int) -> bool:
        """Verifica si el grupo existe en la base de datos"""
        try:
            query = "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE id_grupo = %s"
            self.cursor.execute(query, (id_grupo,))
            resultado = self.cursor.fetchone()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            return resultado is not None
        except Exception as e:
            print(f"Error validando grupo: {e}")
            return False
    
    def actualizar_grupo(self, id_grupo: int, datos: Dict[str, Any]) -> Dict[str, Any]:
        """
        Actualiza un grupo de investigación con los datos proporcionados (PATCH)
        
        Args:
            id_grupo: ID del grupo a actualizar
            datos: Diccionario con los campos a actualizar
        
        Retorna:
            Diccionario con el resultado de la operación
        """
        try:
            if not self.conectar_bd():
                return {
                    'success': False,
                    'error': 'No se pudo conectar a la base de datos'
                }
            
            # Validar que el grupo existe
            if not self.validar_id_grupo(id_grupo):
                return {
                    'success': False,
                    'error': f'No existe un grupo con ID: {id_grupo}'
                }
            
            self.cursor.execute("SELECT id_proyecto FROM GRUPOINVESTIGACION WHERE id_grupo = %s", (id_grupo,))
            current_row = self.cursor.fetchone()
            current_id_proyecto = current_row['id_proyecto'] if current_row else None
            while self.cursor.nextset():
                pass

            # Obtener los proyectos adicionales actuales
            self.cursor.execute("SELECT id_proyecto FROM PROYECTOS_GRUPO WHERE id_grupo = %s", (id_grupo,))
            current_adicionales = [row['id_proyecto'] for row in self.cursor.fetchall()]
            while self.cursor.nextset():
                pass
            
            # Campos permitidos para actualización
            campos_permitidos = [
                'id_proyecto',
                'cod_minciencias',
                'nombre_grupo',
                'sigla',
                'director',
                'clasificacion',
                'lineas_investigacion',
                'num_proyectos_recursos_especie',
                'correo',
                'areas_conocimiento',
                'link_gruplac',
                'link_pagina_web'
            ]
            
            # Filtrar solo los campos que vienen en la solicitud y son válidos
            campos_a_actualizar = {}
            for campo in campos_permitidos:
                if campo in datos and datos[campo] is not None:
                    campos_a_actualizar[campo] = datos[campo]
            
            # Manejar proyectos adicionales
            nuevos_proyectos_adicionales = datos.get('proyectos_adicionales', [])

            # Si el proyecto principal cambió, eliminar ese proyecto de PROYECTOS_GRUPO si existía
            if 'id_proyecto' in campos_a_actualizar:
                nuevo_id_proyecto = campos_a_actualizar['id_proyecto']
                # Verificar si el nuevo proyecto principal ya estaba en PROYECTOS_GRUPO como adicional
                if nuevo_id_proyecto in current_adicionales:
                    self.cursor.execute(
                        "DELETE FROM PROYECTOS_GRUPO WHERE id_grupo = %s AND id_proyecto = %s",
                        (id_grupo, nuevo_id_proyecto)
                    )
                    self.connection.commit()
                    print(f"  Eliminado proyecto {nuevo_id_proyecto} de PROYECTOS_GRUPO porque ahora es el proyecto principal")
                    # Actualizar la lista de adicionales actuales
                    current_adicionales.remove(nuevo_id_proyecto)
            
            # Si se modificaron los proyectos adicionales
            # Verificar si hubo cambio en los proyectos adicionales
            if set(nuevos_proyectos_adicionales) != set(current_adicionales):
                # Eliminar todos los proyectos adicionales actuales
                self.cursor.execute("DELETE FROM PROYECTOS_GRUPO WHERE id_grupo = %s", (id_grupo,))
                self.connection.commit()
                
                # Insertar los nuevos proyectos adicionales
                for id_proyecto in nuevos_proyectos_adicionales:
                    # Verificar que no sea el proyecto principal (para no duplicar)
                    final_id_proyecto = campos_a_actualizar.get('id_proyecto', current_id_proyecto)
                    if id_proyecto != final_id_proyecto:
                        self.cursor.execute(
                            "INSERT INTO PROYECTOS_GRUPO (id_proyecto, id_grupo) VALUES (%s, %s)",
                            (id_proyecto, id_grupo)
                        )
                        print(f"  Insertado proyecto adicional {id_proyecto} para grupo {id_grupo}")
                self.connection.commit()

            varios_proyectos = len(nuevos_proyectos_adicionales) > 0
            campos_a_actualizar['varios_proyectos_curriculares'] = varios_proyectos

            if not campos_a_actualizar:
                return {
                    'success': False,
                    'error': 'No se proporcionaron campos válidos para actualizar'
                }
            
            # Construir consulta dinámica
            set_clause = ", ".join([f"{campo} = %s" for campo in campos_a_actualizar.keys()])
            valores = list(campos_a_actualizar.values())
            valores.append(id_grupo)
            
            query = f"""
                UPDATE GRUPOINVESTIGACION 
                SET {set_clause}
                WHERE id_grupo = %s
            """
            
            self.cursor.execute(query, valores)
            self.connection.commit()
            while self.cursor.nextset():
                pass
            
            # Obtener los datos actualizados del grupo
            grupo_actualizado = self.obtener_grupo_actualizado(id_grupo)
            
            return {
                'success': True,
                'message': f'Grupo {id_grupo} actualizado correctamente',
                'campos_actualizados': list(campos_a_actualizar.keys()),
                'data': grupo_actualizado
            }
            
        except Exception as e:
            self.connection.rollback()
            print(f"Error actualizando grupo: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            self.cerrar_conexion()

    def obtener_grupo_actualizado(self, id_grupo: int) -> Optional[Dict[str, Any]]:
        """Obtiene los datos actualizados del grupo"""
        try:
            if not self.conectar_bd():
                return None
            
            query = """
                SELECT 
                    g.id_grupo,
                    g.id_proyecto,
                    p.nombre_proyecto AS proyecto_curricular,
                    g.cod_minciencias,
                    g.nombre_grupo,
                    g.sigla,
                    g.director,
                    g.clasificacion,
                    g.lineas_investigacion,
                    g.num_proyectos_recursos_especie,
                    g.correo,
                    g.areas_conocimiento,
                    g.link_gruplac,
                    g.link_pagina_web,
                    g.estado,
                    g.varios_proyectos_curriculares
                FROM GRUPOINVESTIGACION g
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                WHERE g.id_grupo = %s
            """
            
            self.cursor.execute(query, (id_grupo,))
            resultado = self.cursor.fetchone()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass

            if resultado:
                # Obtener proyectos adicionales
                self.cursor.execute("""
                    SELECT p.id_proyecto, p.nombre_proyecto
                    FROM PROYECTOS_GRUPO pg
                    JOIN PROYECTOS_CURRICULARES p ON pg.id_proyecto = p.id_proyecto
                    WHERE pg.id_grupo = %s
                """, (id_grupo,))
                
                proyectos_adicionales = self.cursor.fetchall()
            
                while self.cursor.nextset():
                    pass

                resultado['proyectos_adicionales'] = proyectos_adicionales if proyectos_adicionales else []
            
            return resultado
            
        except Exception as e:
            print(f"Error obteniendo grupo actualizado: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def eliminar_grupo(self, id_grupo: int) -> Dict[str, Any]:
        """
        Elimina un grupo de investigación y todos sus productos asociados
        (debido a ON DELETE CASCADE en la BD)
        
        Args:
            id_grupo: ID del grupo a eliminar
        
        Retorna:
            Diccionario con el resultado de la operación
        """
        try:
            if not self.conectar_bd():
                return {
                    'success': False,
                    'error': 'No se pudo conectar a la base de datos'
                }
            
            # Primero verificar si el grupo existe
            query_check = "SELECT id_grupo, nombre_grupo FROM GRUPOINVESTIGACION WHERE id_grupo = %s"
            self.cursor.execute(query_check, (id_grupo,))
            grupo = self.cursor.fetchone()
            
            if not grupo:
                return {
                    'success': False,
                    'error': f'No existe un grupo con ID: {id_grupo}'
                }
            
            nombre_grupo = grupo['nombre_grupo']
            
            # Ejecutar la eliminación (los productos se eliminan automáticamente por ON DELETE CASCADE)
            query_delete = "DELETE FROM GRUPOINVESTIGACION WHERE id_grupo = %s"
            self.cursor.execute(query_delete, (id_grupo,))
            self.connection.commit()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            return {
                'success': True,
                'message': f'Grupo "{nombre_grupo}" (ID: {id_grupo}) eliminado correctamente',
                'id_grupo': id_grupo,
                'nombre_grupo': nombre_grupo
            }
            
        except Exception as e:
            self.connection.rollback()
            print(f"Error eliminando grupo: {e}")
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            self.cerrar_conexion()

    def obtener_proyectos_adicionales_por_grupo(self, id_grupo: int):
        """Obtiene los proyectos curriculares adicionales de un grupo"""
        try:
            query = """
                SELECT p.id_proyecto, p.nombre_proyecto
                FROM PROYECTOS_GRUPO pg
                JOIN PROYECTOS_CURRICULARES p ON pg.id_proyecto = p.id_proyecto
                WHERE pg.id_grupo = %s
            """
            self.cursor.execute(query, (id_grupo,))
            resultados = self.cursor.fetchall()
            
            while self.cursor.nextset():
                pass
            
            return resultados
        except Exception as e:
            print(f"Error obteniendo proyectos adicionales: {e}")
            return []
    
    def obtener_grupos_por_proyecto_completo(self, id_proyecto: int):
        """
        Obtiene todos los grupos que pertenecen a un proyecto curricular específico,
        incluyendo:
        - Los que tienen id_proyecto = id_proyecto (grupos principales)
        - Los que están en PROYECTOS_GRUPO (grupos adicionales)
        Retorna una lista de diccionarios
        """
        try:
            if not self.conectar_bd():
                print("Error: No se pudo conectar a la base de datos")
                return []
            
            query = """
                SELECT 
                    g.id_grupo,
                    g.id_proyecto,
                    p.nombre_proyecto AS proyecto_curricular,
                    g.cod_minciencias,
                    g.nombre_grupo,
                    g.sigla,
                    g.director,
                    g.clasificacion,
                    g.lineas_investigacion,
                    g.num_proyectos_recursos_especie,
                    g.correo,
                    g.areas_conocimiento,
                    g.link_gruplac,
                    g.link_pagina_web,
                    g.estado,
                    g.varios_proyectos_curriculares,
                    CASE 
                        WHEN g.id_proyecto = %s THEN 'principal'
                        ELSE 'adicional'
                    END AS tipo_asociacion
                FROM GRUPOINVESTIGACION g
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                WHERE g.id_proyecto = %s
                UNION
                SELECT 
                    g.id_grupo,
                    g.id_proyecto,
                    p.nombre_proyecto AS proyecto_curricular,
                    g.cod_minciencias,
                    g.nombre_grupo,
                    g.sigla,
                    g.director,
                    g.clasificacion,
                    g.lineas_investigacion,
                    g.num_proyectos_recursos_especie,
                    g.correo,
                    g.areas_conocimiento,
                    g.link_gruplac,
                    g.link_pagina_web,
                    g.estado,
                    g.varios_proyectos_curriculares,
                    'adicional' AS tipo_asociacion
                FROM PROYECTOS_GRUPO pg
                JOIN GRUPOINVESTIGACION g ON pg.id_grupo = g.id_grupo
                LEFT JOIN PROYECTOS_CURRICULARES p ON g.id_proyecto = p.id_proyecto
                WHERE pg.id_proyecto = %s
                ORDER BY nombre_grupo
            """
            
            self.cursor.execute(query, (id_proyecto, id_proyecto, id_proyecto))
            resultados = self.cursor.fetchall()
            
            # Consumir resultados pendientes
            while self.cursor.nextset():
                pass
            
            return resultados
            
        except Exception as e:
            print(f"Error obteniendo grupos por proyecto completo {id_proyecto}: {e}")
            import traceback
            traceback.print_exc()
            return []
        finally:
            self.cerrar_conexion()

# Funciones globales para uso desde la API
def obtener_todos_los_grupos():
    """Función global para obtener todos los grupos"""
    grupos = Grupos()
    return grupos.obtener_todos_los_grupos()


def obtener_grupo_por_id(id_grupo: int):
    """Función global para obtener un grupo por ID"""
    grupos = Grupos()
    return grupos.obtener_grupo_por_id(id_grupo)


def obtener_grupos_por_proyecto(id_proyecto: int):
    """Función global para obtener grupos por proyecto"""
    grupos = Grupos()
    return grupos.obtener_grupos_por_proyecto(id_proyecto)

def obtener_productos_por_grupo(id_grupo: int):
    """Función global para obtener productos de un grupo"""
    grupos = Grupos()
    return grupos.obtener_productos_por_grupo(id_grupo)

def actualizar_grupo(id_grupo: int, datos: Dict[str, Any]) -> Dict[str, Any]:
    """Función global para actualizar un grupo"""
    grupos = Grupos()
    return grupos.actualizar_grupo(id_grupo, datos)

def eliminar_grupo(id_grupo: int) -> Dict[str, Any]:
    """Función global para eliminar un grupo"""
    grupos = Grupos()
    return grupos.eliminar_grupo(id_grupo)

def obtener_grupos_por_proyecto_completo(id_proyecto: int):
    """Función global para obtener grupos por proyecto incluyendo adicionales"""
    grupos = Grupos()
    return grupos.obtener_grupos_por_proyecto_completo(id_proyecto)