import os
import sys
from typing import Any, Dict, List, Optional

# Importar la conexion
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class GuardarSemillero:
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
                SELECT 
                    s.id_semillero,
                    s.nombre_semillero,
                    s.grupo_id,
                    g.nombre_grupo
                FROM SEMILLEROS s
                LEFT JOIN GRUPOINVESTIGACION g ON s.grupo_id = g.id_grupo
                ORDER BY s.nombre_semillero
            """
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo semilleros: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_por_id(self, id_semillero: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None

            query = """
                SELECT 
                    s.id_semillero,
                    s.nombre_semillero,
                    s.grupo_id,
                    g.nombre_grupo
                FROM SEMILLEROS s
                LEFT JOIN GRUPOINVESTIGACION g ON s.grupo_id = g.id_grupo
                WHERE s.id_semillero = %s
            """
            self.cursor.execute(query, (id_semillero,))
            resultado = self.cursor.fetchone()
            self._clear_results()
            return resultado
        except Exception as e:
            print(f"Error obteniendo semillero {id_semillero}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def existe_nombre(self, nombre_semillero: str, excluir_id: Optional[str] = None) -> bool:
        query = """
            SELECT id_semillero
            FROM SEMILLEROS
            WHERE LOWER(nombre_semillero) = LOWER(%s)
        """
        params = [nombre_semillero]

        if excluir_id is not None:
            query += " AND id_semillero <> %s"
            params.append(excluir_id)

        query += " LIMIT 1"
        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado is not None

    def _obtener_por_id_interno(self, id_semillero: str) -> Optional[Dict[str, Any]]:
        query = """
            SELECT 
                s.id_semillero,
                s.nombre_semillero,
                s.grupo_id,
                g.nombre_grupo
            FROM SEMILLEROS s
            LEFT JOIN GRUPOINVESTIGACION g ON s.grupo_id = g.id_grupo
            WHERE s.id_semillero = %s
        """
        self.cursor.execute(query, (id_semillero,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado

    def crear(self, nombre_semillero: str, grupo_id: Optional[int] = None) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            nombre_limpio = nombre_semillero.strip()
            if self.existe_nombre(nombre_limpio):
                return {'success': False, 'error': f'Ya existe un semillero con el nombre: {nombre_limpio}'}

            if grupo_id is not None:
                self.cursor.execute(
                    "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE id_grupo = %s",
                    (grupo_id,)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un grupo de investigacion con ID: {grupo_id}'}
                self._clear_results()

            query = """
                INSERT INTO SEMILLEROS (nombre_semillero, grupo_id)
                VALUES (%s, %s)
            """
            self.cursor.execute(query, (nombre_limpio, grupo_id))
            self.connection.commit()
            id_semillero = self.cursor.lastrowid
            self._clear_results()

            return {
                'success': True,
                'message': f'Semillero "{nombre_limpio}" creado correctamente',
                'data': {
                    'id_semillero': id_semillero,
                    'nombre_semillero': nombre_limpio,
                    'grupo_id': grupo_id
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando semillero: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar(self, id_semillero: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            semillero_actual = self._obtener_por_id_interno(id_semillero)
            if not semillero_actual:
                return {'success': False, 'error': f'No existe un semillero con ID: {id_semillero}'}

            if 'nombre_semillero' in datos:
                nombre_limpio = datos['nombre_semillero'].strip()
                if self.existe_nombre(nombre_limpio, excluir_id=id_semillero):
                    return {'success': False, 'error': f'Ya existe un semillero con el nombre: {nombre_limpio}'}
                datos['nombre_semillero'] = nombre_limpio

            if 'grupo_id' in datos and datos['grupo_id'] is not None:
                self.cursor.execute(
                    "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE id_grupo = %s",
                    (datos['grupo_id'],)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un grupo de investigacion con ID: {datos["grupo_id"]}'}
                self._clear_results()

            campos_permitidos = ['nombre_semillero', 'grupo_id']
            campos_a_actualizar = {k: v for k, v in datos.items() if k in campos_permitidos}
            if not campos_a_actualizar:
                return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

            set_clause = ", ".join([f"{k} = %s" for k in campos_a_actualizar.keys()])
            valores = list(campos_a_actualizar.values()) + [id_semillero]

            query = f"UPDATE SEMILLEROS SET {set_clause} WHERE id_semillero = %s"
            self.cursor.execute(query, valores)
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Semillero actualizado correctamente',
                'data': self._obtener_por_id_interno(id_semillero)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando semillero {id_semillero}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar(self, id_semillero: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            semillero = self._obtener_por_id_interno(id_semillero)
            if not semillero:
                return {'success': False, 'error': f'No existe un semillero con ID: {id_semillero}'}

            self.cursor.execute(
                "SELECT COUNT(*) AS total FROM PROYECTOSINVESTIGACIONSEMILLERO WHERE semillero_id = %s",
                (id_semillero,)
            )
            asociaciones = self.cursor.fetchone()
            self._clear_results()

            if asociaciones and asociaciones['total'] > 0:
                return {
                    'success': False,
                    'error': f'No se puede eliminar el semillero porque tiene {asociaciones["total"]} proyecto(s) de investigacion asociado(s)',
                    'asociaciones': {'proyectos_investigacion': asociaciones['total']}
                }

            query = "DELETE FROM SEMILLEROS WHERE id_semillero = %s"
            self.cursor.execute(query, (id_semillero,))
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': f'Semillero "{semillero["nombre_semillero"]}" eliminado correctamente',
                'id_semillero': id_semillero,
                'nombre_semillero': semillero['nombre_semillero']
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando semillero {id_semillero}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()


def obtener_todos():
    semillero = GuardarSemillero()
    return semillero.obtener_todos()


def obtener_por_id(id_semillero: str):
    semillero = GuardarSemillero()
    return semillero.obtener_por_id(id_semillero)


def crear(nombre_semillero: str, grupo_id: Optional[int] = None):
    semillero = GuardarSemillero()
    return semillero.crear(nombre_semillero, grupo_id)


def actualizar(id_semillero: str, datos: Dict[str, Any]):
    semillero = GuardarSemillero()
    return semillero.actualizar(id_semillero, datos)


def eliminar(id_semillero: str):
    semillero = GuardarSemillero()
    return semillero.eliminar(id_semillero)
