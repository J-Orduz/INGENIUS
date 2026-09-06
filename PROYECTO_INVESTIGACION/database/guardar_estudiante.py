import os
import sys
from typing import Any, Dict, List, Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class GuardarEstudiante:
    def __init__(self):
        self.connection = None
        self.cursor = None

    def conectar_bd(self):
        self.connection = get_connection()
        if self.connection:
            self.cursor = self.connection.cursor(dictionary=True)
            return True
        return False

    def cerrar_conexion(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()

    def _clear_results(self):
        try:
            while self.cursor.nextset():
                pass
        except Exception:
            pass

    def obtener_todos(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []

            query = """
                SELECT id_estudiante, nombre_estudiante
                FROM ESTUDIANTES
                ORDER BY nombre_estudiante
            """
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo estudiantes: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_por_id(self, id_estudiante: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None

            query = """
                SELECT id_estudiante, nombre_estudiante
                FROM ESTUDIANTES
                WHERE id_estudiante = %s
            """
            self.cursor.execute(query, (id_estudiante,))
            resultado = self.cursor.fetchone()
            self._clear_results()
            return resultado
        except Exception as e:
            print(f"Error obteniendo estudiante {id_estudiante}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def existe_nombre(self, nombre_estudiante: str, excluir_id: Optional[str] = None) -> bool:
        query = """
            SELECT id_estudiante
            FROM ESTUDIANTES
            WHERE LOWER(nombre_estudiante) = LOWER(%s)
        """
        params = [nombre_estudiante]

        if excluir_id is not None:
            query += " AND id_estudiante <> %s"
            params.append(excluir_id)

        query += " LIMIT 1"
        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado is not None

    def _obtener_por_id_interno(self, id_estudiante: str) -> Optional[Dict[str, Any]]:
        query = """
            SELECT id_estudiante, nombre_estudiante
            FROM ESTUDIANTES
            WHERE id_estudiante = %s
        """
        self.cursor.execute(query, (id_estudiante,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado

    def crear(self, nombre_estudiante: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            nombre_limpio = nombre_estudiante.strip()
            if self.existe_nombre(nombre_limpio):
                return {'success': False, 'error': f'Ya existe un estudiante con el nombre: {nombre_limpio}'}

            query = "INSERT INTO ESTUDIANTES (nombre_estudiante) VALUES (%s)"
            self.cursor.execute(query, (nombre_limpio,))
            self.connection.commit()
            id_estudiante = self.cursor.lastrowid
            self._clear_results()

            return {
                'success': True,
                'message': f'Estudiante "{nombre_limpio}" creado correctamente',
                'data': {
                    'id_estudiante': id_estudiante,
                    'nombre_estudiante': nombre_limpio
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando estudiante: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar(self, id_estudiante: str, nombre_estudiante: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            estudiante = self._obtener_por_id_interno(id_estudiante)
            if not estudiante:
                return {'success': False, 'error': f'No existe un estudiante con ID: {id_estudiante}'}

            nombre_limpio = nombre_estudiante.strip()
            if self.existe_nombre(nombre_limpio, excluir_id=id_estudiante):
                return {'success': False, 'error': f'Ya existe un estudiante con el nombre: {nombre_limpio}'}

            query = "UPDATE ESTUDIANTES SET nombre_estudiante = %s WHERE id_estudiante = %s"
            self.cursor.execute(query, (nombre_limpio, id_estudiante))
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Estudiante actualizado correctamente',
                'data': {
                    'id_estudiante': id_estudiante,
                    'nombre_estudiante': nombre_limpio
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando estudiante {id_estudiante}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar(self, id_estudiante: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            estudiante = self._obtener_por_id_interno(id_estudiante)
            if not estudiante:
                return {'success': False, 'error': f'No existe un estudiante con ID: {id_estudiante}'}

            self.cursor.execute(
                "SELECT COUNT(*) AS total FROM ESTUDIANTESPROYECTO WHERE estudiante_id = %s",
                (id_estudiante,)
            )
            asociaciones = self.cursor.fetchone()
            self._clear_results()

            if asociaciones and asociaciones['total'] > 0:
                return {
                    'success': False,
                    'error': f'No se puede eliminar el estudiante porque tiene {asociaciones["total"]} proyecto(s) asociado(s)',
                    'asociaciones': {'proyectos_investigacion': asociaciones['total']}
                }

            query = "DELETE FROM ESTUDIANTES WHERE id_estudiante = %s"
            self.cursor.execute(query, (id_estudiante,))
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': f'Estudiante "{estudiante["nombre_estudiante"]}" eliminado correctamente',
                'id_estudiante': id_estudiante,
                'nombre_estudiante': estudiante['nombre_estudiante']
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando estudiante {id_estudiante}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()


def obtener_todos():
    estudiante = GuardarEstudiante()
    return estudiante.obtener_todos()


def obtener_por_id(id_estudiante: str):
    estudiante = GuardarEstudiante()
    return estudiante.obtener_por_id(id_estudiante)


def crear(nombre_estudiante: str):
    estudiante = GuardarEstudiante()
    return estudiante.crear(nombre_estudiante)


def actualizar(id_estudiante: str, nombre_estudiante: str):
    estudiante = GuardarEstudiante()
    return estudiante.actualizar(id_estudiante, nombre_estudiante)


def eliminar(id_estudiante: str):
    estudiante = GuardarEstudiante()
    return estudiante.eliminar(id_estudiante)
