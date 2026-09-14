import os
import sys
from typing import Any, Dict, List, Optional
from datetime import datetime
from dateutil.relativedelta import relativedelta

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


def _normalizar_fecha_ymd(fecha):
    """Normaliza una fecha a 'AAAA-MM-DD'.

    Acepta objetos date/datetime y textos con '-' o '/' (con o sin hora).
    Así el cálculo de informes funciona igual al crear o al modificar fechas,
    sin importar el formato con el que llegue la fecha.
    """
    if fecha is None:
        return None
    if isinstance(fecha, datetime):
        return fecha.strftime('%Y-%m-%d')
    try:
        from datetime import date as _date
        if isinstance(fecha, _date):
            return fecha.strftime('%Y-%m-%d')
    except Exception:
        pass
    texto = str(fecha).strip().split(' ')[0].replace('/', '-')
    return texto


class GuardarInformeParcial:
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

    def _obtener_por_id_interno(self, id_informe: str) -> Optional[Dict[str, Any]]:
        query = """
            SELECT id_informe, nombre_informe, fecha_solicitud, estado, proyecto_investigacion_id
            FROM INFORMES_PARCIALES
            WHERE id_informe = %s
        """
        self.cursor.execute(query, (id_informe,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado

    def obtener_por_proyecto(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []

            query = """
                SELECT id_informe, nombre_informe, fecha_solicitud, estado, proyecto_investigacion_id
                FROM INFORMES_PARCIALES
                WHERE proyecto_investigacion_id = %s
                ORDER BY fecha_solicitud
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo informes parciales: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_por_id(self, id_informe: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None
            return self._obtener_por_id_interno(id_informe)
        except Exception as e:
            print(f"Error obteniendo informe {id_informe}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def crear(self, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            query = """
                INSERT INTO INFORMES_PARCIALES (nombre_informe, fecha_solicitud, estado, proyecto_investigacion_id)
                VALUES (%s, %s, %s, %s)
            """
            valores = (
                datos.get('nombre_informe'),
                datos.get('fecha_solicitud'),
                datos.get('estado', 'NO SE HA PRESENTADO'),
                datos.get('proyecto_investigacion_id')
            )
            self.cursor.execute(query, valores)
            self.connection.commit()
            id_informe = self.cursor.lastrowid
            self._clear_results()

            return {
                'success': True,
                'data': {
                    'id_informe': id_informe,
                    'nombre_informe': datos.get('nombre_informe'),
                    'fecha_solicitud': datos.get('fecha_solicitud'),
                    'estado': datos.get('estado', 'NO SE HA PRESENTADO'),
                    'proyecto_investigacion_id': datos.get('proyecto_investigacion_id')
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando informe parcial: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar(self, id_informe: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            informe = self._obtener_por_id_interno(id_informe)
            if not informe:
                return {'success': False, 'error': f'No existe un informe con ID: {id_informe}'}

            campos_permitidos = ['nombre_informe', 'fecha_solicitud', 'estado']
            campos_a_actualizar = {k: v for k, v in datos.items() if k in campos_permitidos}
            if not campos_a_actualizar:
                return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

            set_clause = ", ".join([f"{k} = %s" for k in campos_a_actualizar.keys()])
            valores = list(campos_a_actualizar.values()) + [id_informe]

            query = f"UPDATE INFORMES_PARCIALES SET {set_clause} WHERE id_informe = %s"
            self.cursor.execute(query, valores)
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Informe parcial actualizado correctamente',
                'data': self._obtener_por_id_interno(id_informe)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando informe {id_informe}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar(self, id_informe: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            informe = self._obtener_por_id_interno(id_informe)
            if not informe:
                return {'success': False, 'error': f'No existe un informe con ID: {id_informe}'}

            query = "DELETE FROM INFORMES_PARCIALES WHERE id_informe = %s"
            self.cursor.execute(query, (id_informe,))
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': f'Informe "{informe["nombre_informe"]}" eliminado correctamente',
                'id_informe': id_informe
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando informe {id_informe}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar_por_proyecto(self, id_proyecto: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            query = "DELETE FROM INFORMES_PARCIALES WHERE proyecto_investigacion_id = %s"
            self.cursor.execute(query, (id_proyecto,))
            self.connection.commit()
            self._clear_results()

            return {'success': True}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando informes del proyecto: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def sincronizar_por_fechas(self, id_proyecto: str, fecha_inicio: str, fecha_finalizacion: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            inicio = datetime.strptime(_normalizar_fecha_ymd(fecha_inicio), '%Y-%m-%d')
            fin = datetime.strptime(_normalizar_fecha_ymd(fecha_finalizacion), '%Y-%m-%d')

            if fin <= inicio:
                query = "DELETE FROM INFORMES_PARCIALES WHERE proyecto_investigacion_id = %s"
                self.cursor.execute(query, (id_proyecto,))
                self.connection.commit()
                self._clear_results()
                return {'success': True, 'informes_creados': 0, 'informes_eliminados': 'todos'}

            meses_totales = (fin.year - inicio.year) * 12 + (fin.month - inicio.month)
            num_informes = meses_totales // 6

            # Respaldo: conservar los PRESENTADO por nombre antes de regenerar,
            # para que una prórroga no les devuelva el estado a NO SE HA PRESENTADO
            presentados = set()
            try:
                self.cursor.execute(
                    "SELECT nombre_informe FROM INFORMES_PARCIALES "
                    "WHERE proyecto_investigacion_id = %s AND estado = 'PRESENTADO'",
                    (id_proyecto,)
                )
                for r in (self.cursor.fetchall() or []):
                    presentados.add(r['nombre_informe'])
                self._clear_results()
            except Exception:
                presentados = set()

            query_eliminar = "DELETE FROM INFORMES_PARCIALES WHERE proyecto_investigacion_id = %s"
            self.cursor.execute(query_eliminar, (id_proyecto,))
            self._clear_results()

            if num_informes > 0:
                query_insertar = """
                    INSERT INTO INFORMES_PARCIALES (nombre_informe, fecha_solicitud, estado, proyecto_investigacion_id)
                    VALUES (%s, %s, %s, %s)
                """
                for i in range(1, num_informes + 1):
                    fecha_solicitud = inicio + relativedelta(months=i * 6)
                    if fecha_solicitud > fin:
                        fecha_solicitud = fin
                    nombre_informe = f'INFORME PARCIAL {i}'
                    valores = (
                        nombre_informe,
                        fecha_solicitud.strftime('%Y-%m-%d'),
                        'PRESENTADO' if nombre_informe in presentados else 'NO SE HA PRESENTADO',
                        id_proyecto
                    )
                    self.cursor.execute(query_insertar, valores)

            self.connection.commit()
            self._clear_results()

            return {'success': True, 'informes_creados': num_informes}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error sincronizando informes: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()


def obtener_por_proyecto(id_proyecto: str):
    informe = GuardarInformeParcial()
    return informe.obtener_por_proyecto(id_proyecto)


def obtener_por_id(id_informe: str):
    informe = GuardarInformeParcial()
    return informe.obtener_por_id(id_informe)


def crear(datos: Dict[str, Any]):
    informe = GuardarInformeParcial()
    return informe.crear(datos)


def actualizar(id_informe: str, datos: Dict[str, Any]):
    informe = GuardarInformeParcial()
    return informe.actualizar(id_informe, datos)


def eliminar(id_informe: str):
    informe = GuardarInformeParcial()
    return informe.eliminar(id_informe)


def eliminar_por_proyecto(id_proyecto: str):
    informe = GuardarInformeParcial()
    return informe.eliminar_por_proyecto(id_proyecto)


def sincronizar_por_fechas(id_proyecto: str, fecha_inicio: str, fecha_finalizacion: str):
    informe = GuardarInformeParcial()
    return informe.sincronizar_por_fechas(id_proyecto, fecha_inicio, fecha_finalizacion)
