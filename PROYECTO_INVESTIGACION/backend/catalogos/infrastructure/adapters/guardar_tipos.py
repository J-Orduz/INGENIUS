"""Persistencia MySQL del slice (trasladada desde database/guardar_productos_proyectos_investigacion.py sin cambios de logica)."""

from typing import Any, Dict, List, Optional
from backend.shared.infrastructure.database.mysql_connection import get_connection

class GuardarProductosProyectosInvestigacion:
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

    # TIPOS DE PRODUCTOS
    def _obtener_tipo_producto_interno(self, id_tipo: str) -> Optional[Dict[str, Any]]:
        query = "SELECT id_tipo_producto, nombre_tipo_producto FROM TIPOS_PRODUCTOS WHERE id_tipo_producto = %s"
        self.cursor.execute(query, (id_tipo,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado

    def obtener_tipos_productos(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = "SELECT id_tipo_producto, nombre_tipo_producto FROM TIPOS_PRODUCTOS ORDER BY nombre_tipo_producto"
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo tipos de productos: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_tipo_producto_por_id(self, id_tipo: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None
            query = "SELECT id_tipo_producto, nombre_tipo_producto FROM TIPOS_PRODUCTOS WHERE id_tipo_producto = %s"
            self.cursor.execute(query, (id_tipo,))
            resultado = self.cursor.fetchone()
            self._clear_results()
            return resultado
        except Exception as e:
            print(f"Error obteniendo tipo de producto {id_tipo}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def existe_nombre_tipo(self, nombre: str, excluir_id: Optional[str] = None) -> bool:
        query = "SELECT id_tipo_producto FROM TIPOS_PRODUCTOS WHERE LOWER(nombre_tipo_producto) = LOWER(%s)"
        params = [nombre]
        if excluir_id is not None:
            query += " AND id_tipo_producto <> %s"
            params.append(excluir_id)
        query += " LIMIT 1"
        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado is not None

    def crear_tipo_producto(self, nombre_tipo_producto: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}
            nombre_limpio = nombre_tipo_producto.strip()
            if self.existe_nombre_tipo(nombre_limpio):
                return {'success': False, 'error': f'Ya existe un tipo de producto con el nombre: {nombre_limpio}'}
            query = "INSERT INTO TIPOS_PRODUCTOS (nombre_tipo_producto) VALUES (%s)"
            self.cursor.execute(query, (nombre_limpio,))
            self.connection.commit()
            id_tipo = self.cursor.lastrowid
            self._clear_results()
            return {
                'success': True,
                'message': f'Tipo de producto "{nombre_limpio}" creado correctamente',
                'data': {'id_tipo_producto': id_tipo, 'nombre_tipo_producto': nombre_limpio}
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando tipo de producto: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar_tipo_producto(self, id_tipo: str, nombre_tipo_producto: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}
            tipo = self._obtener_tipo_producto_interno(id_tipo)
            if not tipo:
                return {'success': False, 'error': f'No existe un tipo de producto con ID: {id_tipo}'}
            nombre_limpio = nombre_tipo_producto.strip()
            if self.existe_nombre_tipo(nombre_limpio, excluir_id=id_tipo):
                return {'success': False, 'error': f'Ya existe un tipo de producto con el nombre: {nombre_limpio}'}
            query = "UPDATE TIPOS_PRODUCTOS SET nombre_tipo_producto = %s WHERE id_tipo_producto = %s"
            self.cursor.execute(query, (nombre_limpio, id_tipo))
            self.connection.commit()
            self._clear_results()
            return {'success': True, 'message': 'Tipo de producto actualizado correctamente', 'data': {'id_tipo_producto': id_tipo, 'nombre_tipo_producto': nombre_limpio}}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando tipo de producto {id_tipo}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar_tipo_producto(self, id_tipo: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}
            tipo = self._obtener_tipo_producto_interno(id_tipo)
            if not tipo:
                return {'success': False, 'error': f'No existe un tipo de producto con ID: {id_tipo}'}

            self.cursor.execute("SELECT COUNT(*) AS total FROM PRODUCTOS_ESPERADOS WHERE tipo_producto_id = %s", (id_tipo,))
            esperados = self.cursor.fetchone()
            self._clear_results()

            self.cursor.execute("SELECT COUNT(*) AS total FROM PRODUCTOS_ENTREGADOS WHERE tipo_producto_id = %s", (id_tipo,))
            entregados = self.cursor.fetchone()
            self._clear_results()

            total = (esperados['total'] if esperados else 0) + (entregados['total'] if entregados else 0)
            if total > 0:
                return {
                    'success': False,
                    'error': f'No se puede eliminar el tipo de producto porque tiene {total} registro(s) asociado(s)',
                    'asociaciones': {'productos_esperados': esperados['total'] if esperados else 0, 'productos_entregados': entregados['total'] if entregados else 0}
                }

            query = "DELETE FROM TIPOS_PRODUCTOS WHERE id_tipo_producto = %s"
            self.cursor.execute(query, (id_tipo,))
            self.connection.commit()
            self._clear_results()
            return {'success': True, 'message': f'Tipo de producto "{tipo["nombre_tipo_producto"]}" eliminado correctamente', 'id_tipo_producto': id_tipo}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando tipo de producto {id_tipo}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    # PRODUCTOS ESPERADOS
    def obtener_productos_esperados(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT pe.tipo_producto_id, pe.cantidad, tp.nombre_tipo_producto
                FROM PRODUCTOS_ESPERADOS pe
                INNER JOIN TIPOS_PRODUCTOS tp ON pe.tipo_producto_id = tp.id_tipo_producto
                WHERE pe.proyecto_investigacion_id = %s
                ORDER BY tp.nombre_tipo_producto
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo productos esperados: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def guardar_productos_esperados(self, id_proyecto: str, productos: List[Dict[str, Any]]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            self.cursor.execute("DELETE FROM PRODUCTOS_ESPERADOS WHERE proyecto_investigacion_id = %s", (id_proyecto,))
            self._clear_results()

            if productos:
                query = """
                    INSERT INTO PRODUCTOS_ESPERADOS (proyecto_investigacion_id, tipo_producto_id, cantidad)
                    VALUES (%s, %s, %s)
                """
                for prod in productos:
                    tipo_id = prod.get('tipo_producto_id')
                    cantidad = prod.get('cantidad', 0)

                    self.cursor.execute("SELECT id_tipo_producto FROM TIPOS_PRODUCTOS WHERE id_tipo_producto = %s", (tipo_id,))
                    if not self.cursor.fetchone():
                        self._clear_results()
                        return {'success': False, 'error': f'No existe un tipo de producto con ID: {tipo_id}'}
                    self._clear_results()

                    self.cursor.execute(query, (id_proyecto, tipo_id, cantidad))

            self.connection.commit()
            self._clear_results()
            return {'success': True, 'message': 'Productos esperados actualizados correctamente', 'total': len(productos)}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error guardando productos esperados: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    # PRODUCTOS ENTREGADOS

    def obtener_productos_entregados(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT pe.tipo_producto_id, pe.nombre_producto, tp.nombre_tipo_producto
                FROM PRODUCTOS_ENTREGADOS pe
                INNER JOIN TIPOS_PRODUCTOS tp ON pe.tipo_producto_id = tp.id_tipo_producto
                WHERE pe.proyecto_investigacion_id = %s
                ORDER BY tp.nombre_tipo_producto, pe.nombre_producto
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo productos entregados: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def guardar_productos_entregados(self, id_proyecto: str, productos: List[Dict[str, Any]]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            self.cursor.execute("DELETE FROM PRODUCTOS_ENTREGADOS WHERE proyecto_investigacion_id = %s", (id_proyecto,))
            self._clear_results()

            if productos:
                query = """
                    INSERT INTO PRODUCTOS_ENTREGADOS (proyecto_investigacion_id, tipo_producto_id, nombre_producto)
                    VALUES (%s, %s, %s)
                """
                for prod in productos:
                    tipo_id = prod.get('tipo_producto_id')
                    nombre = prod.get('nombre_producto', '').strip()

                    self.cursor.execute("SELECT id_tipo_producto FROM TIPOS_PRODUCTOS WHERE id_tipo_producto = %s", (tipo_id,))
                    if not self.cursor.fetchone():
                        self._clear_results()
                        return {'success': False, 'error': f'No existe un tipo de producto con ID: {tipo_id}'}
                    self._clear_results()

                    if not nombre:
                        return {'success': False, 'error': 'El nombre del producto entregado es obligatorio'}

                    self.cursor.execute(query, (id_proyecto, tipo_id, nombre))

            self.connection.commit()
            self._clear_results()
            return {'success': True, 'message': 'Productos entregados actualizados correctamente', 'total': len(productos)}
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error guardando productos entregados: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()


def obtener_tipos_productos():
    p = GuardarProductosProyectosInvestigacion()
    return p.obtener_tipos_productos()

def obtener_tipo_producto_por_id(id_tipo: str):
    p = GuardarProductosProyectosInvestigacion()
    return p.obtener_tipo_producto_por_id(id_tipo)

def crear_tipo_producto(nombre_tipo_producto: str):
    p = GuardarProductosProyectosInvestigacion()
    return p.crear_tipo_producto(nombre_tipo_producto)

def actualizar_tipo_producto(id_tipo: str, nombre_tipo_producto: str):
    p = GuardarProductosProyectosInvestigacion()
    return p.actualizar_tipo_producto(id_tipo, nombre_tipo_producto)

def eliminar_tipo_producto(id_tipo: str):
    p = GuardarProductosProyectosInvestigacion()
    return p.eliminar_tipo_producto(id_tipo)

def obtener_productos_esperados(id_proyecto: str):
    p = GuardarProductosProyectosInvestigacion()
    return p.obtener_productos_esperados(id_proyecto)

def guardar_productos_esperados(id_proyecto: str, productos: List[Dict[str, Any]]):
    p = GuardarProductosProyectosInvestigacion()
    return p.guardar_productos_esperados(id_proyecto, productos)

def obtener_productos_entregados(id_proyecto: str):
    p = GuardarProductosProyectosInvestigacion()
    return p.obtener_productos_entregados(id_proyecto)

def guardar_productos_entregados(id_proyecto: str, productos: List[Dict[str, Any]]):
    p = GuardarProductosProyectosInvestigacion()
    return p.guardar_productos_entregados(id_proyecto, productos)
