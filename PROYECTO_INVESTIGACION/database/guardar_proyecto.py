import os
import sys
from typing import Any, Dict, List, Optional

# Importar la conexion
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class GuardarProyecto:
    def __init__(self):
        self.connection = None
        self.cursor = None

    def conectar_bd(self):
        """Establece la conexion con la base de datos"""
        self.connection = get_connection()
        if self.connection:
            self.cursor = self.connection.cursor(dictionary=True)
            return True
        return False

    def cerrar_conexion(self):
        """Cierra la conexion con la base de datos"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def obtener_todos(self) -> List[Dict[str, Any]]:
        """Obtiene todos los proyectos curriculares"""
        try:
            if not self.conectar_bd():
                return []

            query = """
                SELECT id_proyecto, nombre_proyecto, imagen
                FROM PROYECTOS_CURRICULARES
                ORDER BY nombre_proyecto
            """
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()

            while self.cursor.nextset():
                pass

            return resultados
        except Exception as e:
            print(f"Error obteniendo proyectos curriculares: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_por_id(self, id_proyecto: int) -> Optional[Dict[str, Any]]:
        """Obtiene un proyecto curricular por ID"""
        try:
            if not self.conectar_bd():
                return None

            query = """
                SELECT id_proyecto, nombre_proyecto, imagen
                FROM PROYECTOS_CURRICULARES
                WHERE id_proyecto = %s
            """
            self.cursor.execute(query, (id_proyecto,))
            resultado = self.cursor.fetchone()

            while self.cursor.nextset():
                pass

            return resultado
        except Exception as e:
            print(f"Error obteniendo proyecto curricular {id_proyecto}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def existe_nombre(self, nombre_proyecto: str, excluir_id: Optional[int] = None) -> bool:
        """Valida si ya existe un proyecto con el mismo nombre"""
        query = """
            SELECT id_proyecto
            FROM PROYECTOS_CURRICULARES
            WHERE LOWER(nombre_proyecto) = LOWER(%s)
        """
        params = [nombre_proyecto]

        if excluir_id is not None:
            query += " AND id_proyecto <> %s"
            params.append(excluir_id)

        query += " LIMIT 1"

        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()

        while self.cursor.nextset():
            pass

        return resultado is not None

    def crear(self, nombre_proyecto: str) -> Dict[str, Any]:
        """Crea un proyecto curricular"""
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            nombre_limpio = nombre_proyecto.strip()
            if self.existe_nombre(nombre_limpio):
                return {'success': False, 'error': f'Ya existe un proyecto curricular con el nombre: {nombre_limpio}'}

            query = """
                INSERT INTO PROYECTOS_CURRICULARES (nombre_proyecto)
                VALUES (%s)
            """
            self.cursor.execute(query, (nombre_limpio,))
            self.connection.commit()
            id_proyecto = self.cursor.lastrowid

            while self.cursor.nextset():
                pass

            return {
                'success': True,
                'message': f'Proyecto curricular "{nombre_limpio}" creado correctamente',
                'data': {
                    'id_proyecto': id_proyecto,
                    'nombre_proyecto': nombre_limpio
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando proyecto curricular: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar(self, id_proyecto: int, nombre_proyecto: str) -> Dict[str, Any]:
        """Actualiza el nombre de un proyecto curricular"""
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto_actual = self._obtener_por_id_conexion_abierta(id_proyecto)
            if not proyecto_actual:
                return {'success': False, 'error': f'No existe un proyecto curricular con ID: {id_proyecto}'}

            nombre_limpio = nombre_proyecto.strip()
            if self.existe_nombre(nombre_limpio, excluir_id=id_proyecto):
                return {'success': False, 'error': f'Ya existe un proyecto curricular con el nombre: {nombre_limpio}'}

            query = """
                UPDATE PROYECTOS_CURRICULARES
                SET nombre_proyecto = %s
                WHERE id_proyecto = %s
            """
            self.cursor.execute(query, (nombre_limpio, id_proyecto))
            self.connection.commit()

            while self.cursor.nextset():
                pass

            return {
                'success': True,
                'message': f'Proyecto curricular {id_proyecto} actualizado correctamente',
                'data': {
                    'id_proyecto': id_proyecto,
                    'nombre_proyecto': nombre_limpio
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando proyecto curricular {id_proyecto}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar(self, id_proyecto: int) -> Dict[str, Any]:
        """Elimina un proyecto curricular si no tiene grupos asociados"""
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_conexion_abierta(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto curricular con ID: {id_proyecto}'}

            asociaciones = self.contar_asociaciones(id_proyecto)
            total_asociaciones = asociaciones['grupos_principales'] + asociaciones['grupos_adicionales']
            if total_asociaciones > 0:
                return {
                    'success': False,
                    'error': 'No se puede eliminar el proyecto porque tiene grupos asociados',
                    'asociaciones': asociaciones
                }

            query = "DELETE FROM PROYECTOS_CURRICULARES WHERE id_proyecto = %s"
            self.cursor.execute(query, (id_proyecto,))
            self.connection.commit()

            while self.cursor.nextset():
                pass

            return {
                'success': True,
                'message': f'Proyecto curricular "{proyecto["nombre_proyecto"]}" eliminado correctamente',
                'id_proyecto': id_proyecto,
                'nombre_proyecto': proyecto['nombre_proyecto']
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando proyecto curricular {id_proyecto}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def contar_asociaciones(self, id_proyecto: int) -> Dict[str, int]:
        """Cuenta grupos asociados al proyecto como principal o adicional"""
        self.cursor.execute(
            "SELECT COUNT(*) AS total FROM GRUPOINVESTIGACION WHERE id_proyecto = %s",
            (id_proyecto,)
        )
        principales = self.cursor.fetchone()
        while self.cursor.nextset():
            pass

        self.cursor.execute(
            "SELECT COUNT(*) AS total FROM PROYECTOS_GRUPO WHERE id_proyecto = %s",
            (id_proyecto,)
        )
        adicionales = self.cursor.fetchone()
        while self.cursor.nextset():
            pass

        return {
            'grupos_principales': principales['total'] if principales else 0,
            'grupos_adicionales': adicionales['total'] if adicionales else 0
        }

    def _obtener_por_id_conexion_abierta(self, id_proyecto: int) -> Optional[Dict[str, Any]]:
        query = """
            SELECT id_proyecto, nombre_proyecto, imagen
            FROM PROYECTOS_CURRICULARES
            WHERE id_proyecto = %s
        """
        self.cursor.execute(query, (id_proyecto,))
        resultado = self.cursor.fetchone()
        while self.cursor.nextset():
            pass
        return resultado

    def guardar_imagen(self, id_proyecto: int, nombre_archivo: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            query = """
                UPDATE PROYECTOS_CURRICULARES
                SET imagen = %s
                WHERE id_proyecto = %s
            """
            self.cursor.execute(query, (nombre_archivo, id_proyecto))
            self.connection.commit()

            while self.cursor.nextset():
                pass

            return {'success': True, 'imagen': nombre_archivo}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar_imagen(self, id_proyecto: int) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            query = """
                UPDATE PROYECTOS_CURRICULARES
                SET imagen = NULL
                WHERE id_proyecto = %s
            """
            self.cursor.execute(query, (id_proyecto,))
            self.connection.commit()

            while self.cursor.nextset():
                pass

            return {'success': True}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()


def obtener_todos():
    proyecto = GuardarProyecto()
    return proyecto.obtener_todos()


def obtener_por_id(id_proyecto: int):
    proyecto = GuardarProyecto()
    return proyecto.obtener_por_id(id_proyecto)


def crear(nombre_proyecto: str):
    proyecto = GuardarProyecto()
    return proyecto.crear(nombre_proyecto)


def actualizar(id_proyecto: int, nombre_proyecto: str):
    proyecto = GuardarProyecto()
    return proyecto.actualizar(id_proyecto, nombre_proyecto)


def eliminar(id_proyecto: int):
    proyecto = GuardarProyecto()
    return proyecto.eliminar(id_proyecto)


def guardar_imagen(id_proyecto: int, nombre_archivo: str):
    proyecto = GuardarProyecto()
    return proyecto.guardar_imagen(id_proyecto, nombre_archivo)


def eliminar_imagen(id_proyecto: int):
    proyecto = GuardarProyecto()
    return proyecto.eliminar_imagen(id_proyecto)
