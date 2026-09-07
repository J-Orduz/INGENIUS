import os
import sys
import datetime
from typing import Any, Dict, List, Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class GuardarNovedad:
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

    # TIPOS DE NOVEDAD

    def _obtener_tipo_novedad_interno(self, id_tipo: str) -> Optional[Dict[str, Any]]:
        query = "SELECT id_tipo_novedad, nombre_tipo_novedad FROM TIPOS_NOVEDAD WHERE id_tipo_novedad = %s"
        self.cursor.execute(query, (id_tipo,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado

    def obtener_tipos_novedad(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = "SELECT id_tipo_novedad, nombre_tipo_novedad FROM TIPOS_NOVEDAD ORDER BY nombre_tipo_novedad"
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo tipos de novedad: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_tipo_novedad_por_id(self, id_tipo: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None
            return self._obtener_tipo_novedad_interno(id_tipo)
        except Exception as e:
            print(f"Error obteniendo tipo de novedad {id_tipo}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def existe_nombre_tipo_novedad(self, nombre: str, excluir_id: Optional[str] = None) -> bool:
        query = "SELECT id_tipo_novedad FROM TIPOS_NOVEDAD WHERE LOWER(nombre_tipo_novedad) = LOWER(%s)"
        params = [nombre]
        if excluir_id is not None:
            query += " AND id_tipo_novedad <> %s"
            params.append(excluir_id)
        query += " LIMIT 1"
        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado is not None

    def crear_tipo_novedad(self, nombre_tipo_novedad: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}
            nombre_limpio = nombre_tipo_novedad.strip()
            if self.existe_nombre_tipo_novedad(nombre_limpio):
                return {'success': False, 'error': f'Ya existe un tipo de novedad con el nombre: {nombre_limpio}'}
            self.cursor.execute("SELECT UUID() AS uuid")
            row_uuid = self.cursor.fetchone()
            self._clear_results()
            id_tipo = row_uuid['uuid']
            query = "INSERT INTO TIPOS_NOVEDAD (id_tipo_novedad, nombre_tipo_novedad) VALUES (%s, %s)"
            self.cursor.execute(query, (id_tipo, nombre_limpio))
            self.connection.commit()
            self._clear_results()
            return {
                'success': True,
                'message': f'Tipo de novedad "{nombre_limpio}" creado correctamente',
                'data': {'id_tipo_novedad': id_tipo, 'nombre_tipo_novedad': nombre_limpio}
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando tipo de novedad: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar_tipo_novedad(self, id_tipo: str, nombre_tipo_novedad: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}
            tipo = self._obtener_tipo_novedad_interno(id_tipo)
            if not tipo:
                return {'success': False, 'error': f'No existe un tipo de novedad con ID: {id_tipo}'}
            nombre_limpio = nombre_tipo_novedad.strip()
            if self.existe_nombre_tipo_novedad(nombre_limpio, excluir_id=id_tipo):
                return {'success': False, 'error': f'Ya existe un tipo de novedad con el nombre: {nombre_limpio}'}
            query = "UPDATE TIPOS_NOVEDAD SET nombre_tipo_novedad = %s WHERE id_tipo_novedad = %s"
            self.cursor.execute(query, (nombre_limpio, id_tipo))
            self.connection.commit()
            self._clear_results()
            return {'success': True, 'message': 'Tipo de novedad actualizado correctamente', 'data': {'id_tipo_novedad': id_tipo, 'nombre_tipo_novedad': nombre_limpio}}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando tipo de novedad {id_tipo}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar_tipo_novedad(self, id_tipo: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}
            tipo = self._obtener_tipo_novedad_interno(id_tipo)
            if not tipo:
                return {'success': False, 'error': f'No existe un tipo de novedad con ID: {id_tipo}'}

            self.cursor.execute("SELECT COUNT(*) AS total FROM NOVEDADES_PROYECTO_INVESTIGACION WHERE tipo_novedad_id = %s", (id_tipo,))
            asociaciones = self.cursor.fetchone()
            self._clear_results()

            if asociaciones and asociaciones['total'] > 0:
                return {
                    'success': False,
                    'error': f'No se puede eliminar el tipo de novedad porque tiene {asociaciones["total"]} novedad(es) asociada(s)',
                    'asociaciones': {'novedades': asociaciones['total']}
                }

            query = "DELETE FROM TIPOS_NOVEDAD WHERE id_tipo_novedad = %s"
            self.cursor.execute(query, (id_tipo,))
            self.connection.commit()
            self._clear_results()
            return {'success': True, 'message': f'Tipo de novedad "{tipo["nombre_tipo_novedad"]}" eliminado correctamente', 'id_tipo_novedad': id_tipo}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando tipo de novedad {id_tipo}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    @staticmethod
    def _formato_fecha(fecha):
        if fecha is None:
            return None
        if isinstance(fecha, datetime.datetime):
            return fecha.strftime('%Y-%m-%d %H:%M:%S')
        return str(fecha)

    # NOVEDADES

    def _obtener_novedad_interna(self, id_novedad: str) -> Optional[Dict[str, Any]]:
        query = """
            SELECT n.id_novedad, n.fecha_novedad, n.motivo, n.descripcion,
                   n.proyecto_investigacion_id, n.tipo_novedad_id,
                   n.fecha_aprob_consejo, n.num_acta_consejo,
                   n.fecha_aprob_comite, n.num_acta_comite,
                   t.nombre_tipo_novedad
            FROM NOVEDADES_PROYECTO_INVESTIGACION n
            INNER JOIN TIPOS_NOVEDAD t ON n.tipo_novedad_id = t.id_tipo_novedad
            WHERE n.id_novedad = %s
        """
        self.cursor.execute(query, (id_novedad,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        if resultado:
            resultado['fecha_novedad'] = self._formato_fecha(resultado.get('fecha_novedad'))
        return resultado

    def obtener_novedades_por_proyecto(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT n.id_novedad, n.fecha_novedad, n.motivo, n.descripcion,
                       n.proyecto_investigacion_id, n.tipo_novedad_id,
                       n.fecha_aprob_consejo, n.num_acta_consejo,
                       n.fecha_aprob_comite, n.num_acta_comite,
                       t.nombre_tipo_novedad
                FROM NOVEDADES_PROYECTO_INVESTIGACION n
                INNER JOIN TIPOS_NOVEDAD t ON n.tipo_novedad_id = t.id_tipo_novedad
                WHERE n.proyecto_investigacion_id = %s
                ORDER BY n.fecha_novedad DESC
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            for r in resultados:
                r['fecha_novedad'] = self._formato_fecha(r.get('fecha_novedad'))
            return resultados
        except Exception as e:
            print(f"Error obteniendo novedades: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_novedad_por_id(self, id_novedad: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None
            return self._obtener_novedad_interna(id_novedad)
        except Exception as e:
            print(f"Error obteniendo novedad {id_novedad}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def crear_novedad(self, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            id_proyecto = datos.get('proyecto_investigacion_id')
            id_tipo = datos.get('tipo_novedad_id')

            self.cursor.execute("SELECT id_proyecto_investigacion FROM PROYECTOS_INVESTIGACION WHERE id_proyecto_investigacion = %s", (id_proyecto,))
            if not self.cursor.fetchone():
                self._clear_results()
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}
            self._clear_results()

            tipo = self._obtener_tipo_novedad_interno(id_tipo)
            if not tipo:
                return {'success': False, 'error': f'No existe un tipo de novedad con ID: {id_tipo}'}

            self.cursor.execute("SELECT UUID() AS uuid")
            id_novedad = self.cursor.fetchone()['uuid']

            query = """
                INSERT INTO NOVEDADES_PROYECTO_INVESTIGACION (
                    motivo, descripcion, proyecto_investigacion_id, tipo_novedad_id,
                    fecha_aprob_consejo, num_acta_consejo, fecha_aprob_comite, num_acta_comite
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            valores = (
                datos.get('motivo'),
                datos.get('descripcion'),
                id_proyecto,
                id_tipo,
                datos.get('fecha_aprob_consejo'),
                datos.get('num_acta_consejo'),
                datos.get('fecha_aprob_comite'),
                datos.get('num_acta_comite')
            )
            self.cursor.execute(query, valores)
            self.connection.commit()

            return {
                'success': True,
                'message': 'Novedad creada correctamente',
                'data': self._obtener_novedad_interna(id_novedad)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando novedad: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar_novedad(self, id_novedad: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            novedad = self._obtener_novedad_interna(id_novedad)
            if not novedad:
                return {'success': False, 'error': f'No existe una novedad con ID: {id_novedad}'}

            if 'tipo_novedad_id' in datos:
                tipo = self._obtener_tipo_novedad_interno(datos['tipo_novedad_id'])
                if not tipo:
                    return {'success': False, 'error': f'No existe un tipo de novedad con ID: {datos["tipo_novedad_id"]}'}

            campos_permitidos = ['motivo', 'descripcion', 'tipo_novedad_id', 'fecha_aprob_consejo', 'num_acta_consejo', 'fecha_aprob_comite', 'num_acta_comite']
            campos_a_actualizar = {k: v for k, v in datos.items() if k in campos_permitidos}
            if not campos_a_actualizar:
                return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

            set_clause = ", ".join([f"{k} = %s" for k in campos_a_actualizar.keys()])
            valores = list(campos_a_actualizar.values()) + [id_novedad]

            query = f"UPDATE NOVEDADES_PROYECTO_INVESTIGACION SET {set_clause} WHERE id_novedad = %s"
            self.cursor.execute(query, valores)
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Novedad actualizada correctamente',
                'data': self._obtener_novedad_interna(id_novedad)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando novedad {id_novedad}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar_novedad(self, id_novedad: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            novedad = self._obtener_novedad_interna(id_novedad)
            if not novedad:
                return {'success': False, 'error': f'No existe una novedad con ID: {id_novedad}'}

            query = "DELETE FROM NOVEDADES_PROYECTO_INVESTIGACION WHERE id_novedad = %s"
            self.cursor.execute(query, (id_novedad,))
            self.connection.commit()
            self._clear_results()

            return {'success': True, 'message': 'Novedad eliminada correctamente', 'id_novedad': id_novedad}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando novedad {id_novedad}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()


# FUNCIONES PLACEHOLDER

def obtener_tipos_novedad():
    n = GuardarNovedad()
    return n.obtener_tipos_novedad()

def obtener_tipo_novedad_por_id(id_tipo: str):
    n = GuardarNovedad()
    return n.obtener_tipo_novedad_por_id(id_tipo)

def crear_tipo_novedad(nombre_tipo_novedad: str):
    n = GuardarNovedad()
    return n.crear_tipo_novedad(nombre_tipo_novedad)

def actualizar_tipo_novedad(id_tipo: str, nombre_tipo_novedad: str):
    n = GuardarNovedad()
    return n.actualizar_tipo_novedad(id_tipo, nombre_tipo_novedad)

def eliminar_tipo_novedad(id_tipo: str):
    n = GuardarNovedad()
    return n.eliminar_tipo_novedad(id_tipo)

def obtener_novedades_por_proyecto(id_proyecto: str):
    n = GuardarNovedad()
    return n.obtener_novedades_por_proyecto(id_proyecto)

def obtener_novedad_por_id(id_novedad: str):
    n = GuardarNovedad()
    return n.obtener_novedad_por_id(id_novedad)

def crear_novedad(datos: Dict[str, Any]):
    n = GuardarNovedad()
    return n.crear_novedad(datos)

def actualizar_novedad(id_novedad: str, datos: Dict[str, Any]):
    n = GuardarNovedad()
    return n.actualizar_novedad(id_novedad, datos)

def eliminar_novedad(id_novedad: str):
    n = GuardarNovedad()
    return n.eliminar_novedad(id_novedad)
