import sys
import os
from typing import Optional, Dict, Any

# Importar la conexión
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class UpdateGrupos:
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
            
            # Consumir resultados pendientes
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
            print(f"Error obteniendo grupo actualizado: {e}")
            return None
        finally:
            self.cerrar_conexion()


# Funciones globales para uso desde la API
def actualizar_grupo(id_grupo: int, datos: Dict[str, Any]) -> Dict[str, Any]:
    """Función global para actualizar un grupo"""
    updater = UpdateGrupos()
    return updater.actualizar_grupo(id_grupo, datos)
