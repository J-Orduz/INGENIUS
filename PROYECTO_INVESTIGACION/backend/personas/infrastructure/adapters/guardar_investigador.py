"""Persistencia MySQL del slice."""

import os
from typing import Any, Dict, List, Optional
from backend.shared.infrastructure.database.mysql_connection import get_connection

class GuardarInvestigador:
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
                SELECT id_investigador, nombre, link_cvlac, link_google_scholar, link_orcid
                FROM INVESTIGADORES
                ORDER BY nombre
            """
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo investigadores: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_por_id(self, id_investigador: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None

            query = """
                SELECT id_investigador, nombre, link_cvlac, link_google_scholar, link_orcid
                FROM INVESTIGADORES
                WHERE id_investigador = %s
            """
            self.cursor.execute(query, (id_investigador,))
            resultado = self.cursor.fetchone()
            self._clear_results()
            return resultado
        except Exception as e:
            print(f"Error obteniendo investigador {id_investigador}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def existe_nombre(self, nombre: str, excluir_id: Optional[str] = None) -> bool:
        query = """
            SELECT id_investigador
            FROM INVESTIGADORES
            WHERE LOWER(nombre) = LOWER(%s)
        """
        params = [nombre]

        if excluir_id is not None:
            query += " AND id_investigador <> %s"
            params.append(excluir_id)

        query += " LIMIT 1"
        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado is not None

    def _obtener_por_id_interno(self, id_investigador: str) -> Optional[Dict[str, Any]]:
        query = """
            SELECT id_investigador, nombre, link_cvlac, link_google_scholar, link_orcid
            FROM INVESTIGADORES
            WHERE id_investigador = %s
        """
        self.cursor.execute(query, (id_investigador,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado

    def crear(self, nombre: str, link_cvlac: Optional[str] = None, link_google_scholar: Optional[str] = None, link_orcid: Optional[str] = None) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            nombre_limpio = nombre.strip()
            if self.existe_nombre(nombre_limpio):
                return {'success': False, 'error': f'Ya existe un investigador con el nombre: {nombre_limpio}'}

            query = "INSERT INTO INVESTIGADORES (nombre, link_cvlac, link_google_scholar, link_orcid) VALUES (%s, %s, %s, %s)"
            self.cursor.execute(query, (nombre_limpio, link_cvlac, link_google_scholar, link_orcid))
            self.connection.commit()
            id_investigador = self.cursor.lastrowid
            self._clear_results()

            return {
                'success': True,
                'message': f'Investigador "{nombre_limpio}" creado correctamente',
                'data': {
                    'id_investigador': id_investigador,
                    'nombre': nombre_limpio,
                    'link_cvlac': link_cvlac,
                    'link_google_scholar': link_google_scholar,
                    'link_orcid': link_orcid
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando investigador: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar(self, id_investigador: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            investigador = self._obtener_por_id_interno(id_investigador)
            if not investigador:
                return {'success': False, 'error': f'No existe un investigador con ID: {id_investigador}'}

            if 'nombre' in datos:
                nombre_limpio = datos['nombre'].strip()
                if self.existe_nombre(nombre_limpio, excluir_id=id_investigador):
                    return {'success': False, 'error': f'Ya existe un investigador con el nombre: {nombre_limpio}'}
                datos['nombre'] = nombre_limpio

            campos_permitidos = ['nombre', 'link_cvlac', 'link_google_scholar', 'link_orcid']
            campos_a_actualizar = {k: v for k, v in datos.items() if k in campos_permitidos}
            if not campos_a_actualizar:
                return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

            set_clause = ", ".join([f"{k} = %s" for k in campos_a_actualizar.keys()])
            valores = list(campos_a_actualizar.values()) + [id_investigador]

            query = f"UPDATE INVESTIGADORES SET {set_clause} WHERE id_investigador = %s"
            self.cursor.execute(query, valores)
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Investigador actualizado correctamente',
                'data': self._obtener_por_id_interno(id_investigador)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando investigador {id_investigador}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar(self, id_investigador: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            investigador = self._obtener_por_id_interno(id_investigador)
            if not investigador:
                return {'success': False, 'error': f'No existe un investigador con ID: {id_investigador}'}

            self.cursor.execute(
                "SELECT COUNT(*) AS total FROM PROYECTOS_INVESTIGACION WHERE investigador_principal_id = %s",
                (id_investigador,)
            )
            como_principal = self.cursor.fetchone()
            self._clear_results()

            self.cursor.execute(
                "SELECT COUNT(*) AS total FROM COINVESTIGADORES WHERE investigador_id = %s",
                (id_investigador,)
            )
            como_coinvestigador = self.cursor.fetchone()
            self._clear_results()

            total = (como_principal['total'] if como_principal else 0) + (como_coinvestigador['total'] if como_coinvestigador else 0)
            if total > 0:
                return {
                    'success': False,
                    'error': f'No se puede eliminar el investigador porque tiene {total} proyecto(s) asociado(s)',
                    'asociaciones': {
                        'como_principal': como_principal['total'] if como_principal else 0,
                        'como_coinvestigador': como_coinvestigador['total'] if como_coinvestigador else 0
                    }
                }

            query = "DELETE FROM INVESTIGADORES WHERE id_investigador = %s"
            self.cursor.execute(query, (id_investigador,))
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': f'Investigador "{investigador["nombre"]}" eliminado correctamente',
                'id_investigador': id_investigador,
                'nombre': investigador['nombre']
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando investigador {id_investigador}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()


def obtener_todos():
    investigador = GuardarInvestigador()
    return investigador.obtener_todos()


def obtener_por_id(id_investigador: str):
    investigador = GuardarInvestigador()
    return investigador.obtener_por_id(id_investigador)


def crear(nombre: str, link_cvlac: Optional[str] = None, link_google_scholar: Optional[str] = None, link_orcid: Optional[str] = None):
    investigador = GuardarInvestigador()
    return investigador.crear(nombre, link_cvlac, link_google_scholar, link_orcid)


def actualizar(id_investigador: str, datos: Dict[str, Any]):
    investigador = GuardarInvestigador()
    return investigador.actualizar(id_investigador, datos)


def eliminar(id_investigador: str):
    investigador = GuardarInvestigador()
    return investigador.eliminar(id_investigador)
