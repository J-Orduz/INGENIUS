import os
import sys
from typing import Any, Dict, List, Optional

# Importar la conexion
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.connection import get_connection


class GuardarProyectoInvestigacion:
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

    # CRUD PRINCIPAL

    def obtener_todos(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []

            query = """
                SELECT 
                    p.id_proyecto_investigacion,
                    p.nombre_proyecto,
                    p.estado,
                    p.codigo,
                    p.fecha_inicio,
                    p.fecha_finalizacion,
                    p.convocatoria,
                    p.fecha_aprob_consejo,
                    p.num_acta_consejo,
                    p.fecha_aprob_comite,
                    p.num_acta_comite,
                    p.fecha_aprob_cierre_comite,
                    p.num_acta_cierre,
                    p.investigador_principal_id,
                    i.nombre AS nombre_investigador
                FROM PROYECTOS_INVESTIGACION p
                LEFT JOIN INVESTIGADORES i ON p.investigador_principal_id = i.id_investigador
                ORDER BY p.nombre_proyecto
            """
            self.cursor.execute(query)
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo proyectos de investigacion: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_por_id(self, id_proyecto: str) -> Optional[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return None

            query = """
                SELECT 
                    p.id_proyecto_investigacion,
                    p.nombre_proyecto,
                    p.estado,
                    p.codigo,
                    p.fecha_inicio,
                    p.fecha_finalizacion,
                    p.convocatoria,
                    p.fecha_aprob_consejo,
                    p.num_acta_consejo,
                    p.fecha_aprob_comite,
                    p.num_acta_comite,
                    p.fecha_aprob_cierre_comite,
                    p.num_acta_cierre,
                    p.investigador_principal_id,
                    i.nombre AS nombre_investigador
                FROM PROYECTOS_INVESTIGACION p
                LEFT JOIN INVESTIGADORES i ON p.investigador_principal_id = i.id_investigador
                WHERE p.id_proyecto_investigacion = %s
            """
            self.cursor.execute(query, (id_proyecto,))
            resultado = self.cursor.fetchone()
            self._clear_results()
            return resultado
        except Exception as e:
            print(f"Error obteniendo proyecto de investigacion {id_proyecto}: {e}")
            return None
        finally:
            self.cerrar_conexion()

    def _obtener_por_id_interno(self, id_proyecto: str) -> Optional[Dict[str, Any]]:
        query = """
            SELECT 
                p.id_proyecto_investigacion,
                p.nombre_proyecto,
                p.estado,
                p.codigo,
                p.fecha_inicio,
                p.fecha_finalizacion,
                p.convocatoria,
                p.fecha_aprob_consejo,
                p.num_acta_consejo,
                p.fecha_aprob_comite,
                p.num_acta_comite,
                p.fecha_aprob_cierre_comite,
                p.num_acta_cierre,
                p.investigador_principal_id,
                i.nombre AS nombre_investigador
            FROM PROYECTOS_INVESTIGACION p
            LEFT JOIN INVESTIGADORES i ON p.investigador_principal_id = i.id_investigador
            WHERE p.id_proyecto_investigacion = %s
        """
        self.cursor.execute(query, (id_proyecto,))
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado

    def existe_nombre(self, nombre_proyecto: str, excluir_id: Optional[str] = None) -> bool:
        query = """
            SELECT id_proyecto_investigacion
            FROM PROYECTOS_INVESTIGACION
            WHERE LOWER(nombre_proyecto) = LOWER(%s)
        """
        params = [nombre_proyecto]

        if excluir_id is not None:
            query += " AND id_proyecto_investigacion <> %s"
            params.append(excluir_id)

        query += " LIMIT 1"
        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado is not None

    def existe_codigo(self, codigo: str, excluir_id: Optional[str] = None) -> bool:
        query = """
            SELECT id_proyecto_investigacion
            FROM PROYECTOS_INVESTIGACION
            WHERE LOWER(codigo) = LOWER(%s)
        """
        params = [codigo]

        if excluir_id is not None:
            query += " AND id_proyecto_investigacion <> %s"
            params.append(excluir_id)

        query += " LIMIT 1"
        self.cursor.execute(query, params)
        resultado = self.cursor.fetchone()
        self._clear_results()
        return resultado is not None

    def crear(self, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            nombre = datos.get('nombre_proyecto', '').strip()
            codigo = datos.get('codigo', '').strip()

            if self.existe_nombre(nombre):
                return {'success': False, 'error': f'Ya existe un proyecto de investigacion con el nombre: {nombre}'}
            if self.existe_codigo(codigo):
                return {'success': False, 'error': f'Ya existe un proyecto de investigacion con el codigo: {codigo}'}

            if datos.get('investigador_principal_id'):
                self.cursor.execute(
                    "SELECT id_investigador FROM INVESTIGADORES WHERE id_investigador = %s",
                    (datos['investigador_principal_id'],)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un investigador con ID: {datos["investigador_principal_id"]}'}
                self._clear_results()

            query = """
                INSERT INTO PROYECTOS_INVESTIGACION (
                    nombre_proyecto, estado, codigo, fecha_inicio, fecha_finalizacion,
                    convocatoria, fecha_aprob_consejo, num_acta_consejo,
                    fecha_aprob_comite, num_acta_comite, fecha_aprob_cierre_comite,
                    num_acta_cierre, investigador_principal_id
                ) VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s,
                    %s, %s, %s,
                    %s, %s
                )
            """
            valores = (
                nombre,
                datos.get('estado', 'VIGENTE'),
                codigo,
                datos.get('fecha_inicio'),
                datos.get('fecha_finalizacion'),
                datos.get('convocatoria'),
                datos.get('fecha_aprob_consejo'),
                datos.get('num_acta_consejo'),
                datos.get('fecha_aprob_comite'),
                datos.get('num_acta_comite'),
                datos.get('fecha_aprob_cierre_comite'),
                datos.get('num_acta_cierre'),
                datos.get('investigador_principal_id')
            )
            self.cursor.execute(query, valores)
            self.connection.commit()
            id_proyecto = self.cursor.lastrowid
            self._clear_results()

            return {
                'success': True,
                'message': f'Proyecto de investigacion "{nombre}" creado correctamente',
                'data': {
                    'id_proyecto_investigacion': id_proyecto,
                    'nombre_proyecto': nombre,
                    'codigo': codigo
                }
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando proyecto de investigacion: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def actualizar(self, id_proyecto: str, datos: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto_actual = self._obtener_por_id_interno(id_proyecto)
            if not proyecto_actual:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            if 'nombre_proyecto' in datos:
                nombre = datos['nombre_proyecto'].strip()
                if self.existe_nombre(nombre, excluir_id=id_proyecto):
                    return {'success': False, 'error': f'Ya existe un proyecto de investigacion con el nombre: {nombre}'}
                datos['nombre_proyecto'] = nombre

            if 'codigo' in datos:
                codigo = datos['codigo'].strip()
                if self.existe_codigo(codigo, excluir_id=id_proyecto):
                    return {'success': False, 'error': f'Ya existe un proyecto de investigacion con el codigo: {codigo}'}
                datos['codigo'] = codigo

            if 'investigador_principal_id' in datos and datos['investigador_principal_id']:
                self.cursor.execute(
                    "SELECT id_investigador FROM INVESTIGADORES WHERE id_investigador = %s",
                    (datos['investigador_principal_id'],)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un investigador con ID: {datos["investigador_principal_id"]}'}
                self._clear_results()

            campos_permitidos = [
                'nombre_proyecto', 'estado', 'codigo', 'fecha_inicio', 'fecha_finalizacion',
                'convocatoria', 'fecha_aprob_consejo', 'num_acta_consejo',
                'fecha_aprob_comite', 'num_acta_comite', 'fecha_aprob_cierre_comite',
                'num_acta_cierre', 'investigador_principal_id'
            ]

            campos_a_actualizar = {k: v for k, v in datos.items() if k in campos_permitidos and v is not None}
            if not campos_a_actualizar:
                return {'success': False, 'error': 'No se proporcionaron campos validos para actualizar'}

            set_clause = ", ".join([f"{k} = %s" for k in campos_a_actualizar.keys()])
            valores = list(campos_a_actualizar.values()) + [id_proyecto]

            query = f"UPDATE PROYECTOS_INVESTIGACION SET {set_clause} WHERE id_proyecto_investigacion = %s"
            self.cursor.execute(query, valores)
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Proyecto de investigacion actualizado correctamente',
                'data': self._obtener_por_id_interno(id_proyecto)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error actualizando proyecto de investigacion {id_proyecto}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def eliminar(self, id_proyecto: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            asociaciones = self.contar_asociaciones(id_proyecto)
            total = sum(asociaciones.values())
            if total > 0:
                return {
                    'success': False,
                    'error': 'No se puede eliminar el proyecto porque tiene registros asociados',
                    'asociaciones': asociaciones
                }

            query = "DELETE FROM PROYECTOS_INVESTIGACION WHERE id_proyecto_investigacion = %s"
            self.cursor.execute(query, (id_proyecto,))
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': f'Proyecto de investigacion "{proyecto["nombre_proyecto"]}" eliminado correctamente',
                'id_proyecto_investigacion': id_proyecto,
                'nombre_proyecto': proyecto['nombre_proyecto']
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error eliminando proyecto de investigacion {id_proyecto}: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def contar_asociaciones(self, id_proyecto: str) -> Dict[str, int]:
        tablas = {
            'coinvestigadores': "SELECT COUNT(*) AS total FROM COINVESTIGADORES WHERE proyecto_investigacion_id = %s",
            'estudiantes': "SELECT COUNT(*) AS total FROM ESTUDIANTESPROYECTO WHERE proyecto_investigacion_id = %s",
            'semilleros': "SELECT COUNT(*) AS total FROM PROYECTOSINVESTIGACIONSEMILLERO WHERE proyecto_investigacion_id = %s",
            'grupos': "SELECT COUNT(*) AS total FROM PROYECTOSINVESTIGACIONGRUPO WHERE proyecto_investigacion_id = %s",
            'informes': "SELECT COUNT(*) AS total FROM INFORMES_PARCIALES WHERE proyecto_investigacion_id = %s",
            'productos_esperados': "SELECT COUNT(*) AS total FROM PRODUCTOS_ESPERADOS WHERE proyecto_investigacion_id = %s",
            'productos_entregados': "SELECT COUNT(*) AS total FROM PRODUCTOS_ENTREGADOS WHERE proyecto_investigacion_id = %s",
            'novedades': "SELECT COUNT(*) AS total FROM NOVEDADES_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
        }

        resultados = {}
        for nombre, query in tablas.items():
            self.cursor.execute(query, (id_proyecto,))
            row = self.cursor.fetchone()
            self._clear_results()
            resultados[nombre] = row['total'] if row else 0

        return resultados

    # ASOCIACIONES: SEMILLEROS

    def asociar_semilleros(self, id_proyecto: str, semillero_ids: List[str]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            for sid in semillero_ids:
                self.cursor.execute(
                    "SELECT id_semillero FROM SEMILLEROS WHERE id_semillero = %s",
                    (sid,)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un semillero con ID: {sid}'}
                self._clear_results()

            self.cursor.execute(
                "DELETE FROM PROYECTOSINVESTIGACIONSEMILLERO WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if semillero_ids:
                valores = [(id_proyecto, sid) for sid in semillero_ids]
                query = """
                    INSERT INTO PROYECTOSINVESTIGACIONSEMILLERO (proyecto_investigacion_id, semillero_id)
                    VALUES (%s, %s)
                """
                self.cursor.executemany(query, valores)
                self.connection.commit()
                self._clear_results()

            return {
                'success': True,
                'message': f'Semilleros asociados correctamente al proyecto',
                'total': len(semillero_ids)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando semilleros: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def obtener_semilleros(self, id_proyecto: str) -> List[Dict[str, Any]]:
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
                INNER JOIN PROYECTOSINVESTIGACIONSEMILLERO pis ON s.id_semillero = pis.semillero_id
                LEFT JOIN GRUPOINVESTIGACION g ON s.grupo_id = g.id_grupo
                WHERE pis.proyecto_investigacion_id = %s
                ORDER BY s.nombre_semillero
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo semilleros del proyecto: {e}")
            return []
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: COINVESTIGADORES

    def asociar_coinvestigadores(self, id_proyecto: str, investigador_ids: List[str]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            for iid in investigador_ids:
                self.cursor.execute(
                    "SELECT id_investigador FROM INVESTIGADORES WHERE id_investigador = %s",
                    (iid,)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un investigador con ID: {iid}'}
                self._clear_results()

            self.cursor.execute(
                "DELETE FROM COINVESTIGADORES WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if investigador_ids:
                valores = [(iid, id_proyecto) for iid in investigador_ids]
                query = """
                    INSERT INTO COINVESTIGADORES (investigador_id, proyecto_investigacion_id)
                    VALUES (%s, %s)
                """
                self.cursor.executemany(query, valores)
                self.connection.commit()
                self._clear_results()

            return {
                'success': True,
                'message': 'Coinvestigadores asociados correctamente',
                'total': len(investigador_ids)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando coinvestigadores: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def obtener_coinvestigadores(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []

            query = """
                SELECT 
                    i.id_investigador,
                    i.nombre,
                    i.link_cvlac
                FROM INVESTIGADORES i
                INNER JOIN COINVESTIGADORES c ON i.id_investigador = c.investigador_id
                WHERE c.proyecto_investigacion_id = %s
                ORDER BY i.nombre
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo coinvestigadores: {e}")
            return []
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: ESTUDIANTES

    def asociar_estudiantes(self, id_proyecto: str, estudiante_ids: List[str]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            for eid in estudiante_ids:
                self.cursor.execute(
                    "SELECT id_estudiante FROM ESTUDIANTES WHERE id_estudiante = %s",
                    (eid,)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un estudiante con ID: {eid}'}
                self._clear_results()

            self.cursor.execute(
                "DELETE FROM ESTUDIANTESPROYECTO WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if estudiante_ids:
                valores = [(eid, id_proyecto) for eid in estudiante_ids]
                query = """
                    INSERT INTO ESTUDIANTESPROYECTO (estudiante_id, proyecto_investigacion_id)
                    VALUES (%s, %s)
                """
                self.cursor.executemany(query, valores)
                self.connection.commit()
                self._clear_results()

            return {
                'success': True,
                'message': 'Estudiantes asociados correctamente',
                'total': len(estudiante_ids)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando estudiantes: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def obtener_estudiantes(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []

            query = """
                SELECT 
                    e.id_estudiante,
                    e.nombre_estudiante
                FROM ESTUDIANTES e
                INNER JOIN ESTUDIANTESPROYECTO ep ON e.id_estudiante = ep.estudiante_id
                WHERE ep.proyecto_investigacion_id = %s
                ORDER BY e.nombre_estudiante
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo estudiantes: {e}")
            return []
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: GRUPOS 

    def asociar_grupos(self, id_proyecto: str, grupo_ids: List[int]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            for gid in grupo_ids:
                self.cursor.execute(
                    "SELECT id_grupo FROM GRUPOINVESTIGACION WHERE id_grupo = %s",
                    (gid,)
                )
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un grupo de investigacion con ID: {gid}'}
                self._clear_results()

            self.cursor.execute(
                "DELETE FROM PROYECTOSINVESTIGACIONGRUPO WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if grupo_ids:
                valores = [(gid, id_proyecto) for gid in grupo_ids]
                query = """
                    INSERT INTO PROYECTOSINVESTIGACIONGRUPO (grupo_id, proyecto_investigacion_id)
                    VALUES (%s, %s)
                """
                self.cursor.executemany(query, valores)
                self.connection.commit()
                self._clear_results()

            return {
                'success': True,
                'message': 'Grupos asociados correctamente',
                'total': len(grupo_ids)
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando grupos: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    def obtener_grupos(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []

            query = """
                SELECT 
                    g.id_grupo,
                    g.nombre_grupo,
                    g.cod_minciencias,
                    g.sigla
                FROM GRUPOINVESTIGACION g
                INNER JOIN PROYECTOSINVESTIGACIONGRUPO pig ON g.id_grupo = pig.grupo_id
                WHERE pig.proyecto_investigacion_id = %s
                ORDER BY g.nombre_grupo
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo grupos: {e}")
            return []
        finally:
            self.cerrar_conexion()


def obtener_todos():
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_todos()


def obtener_por_id(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_por_id(id_proyecto)


def crear(datos: Dict[str, Any]):
    pi = GuardarProyectoInvestigacion()
    return pi.crear(datos)


def actualizar(id_proyecto: str, datos: Dict[str, Any]):
    pi = GuardarProyectoInvestigacion()
    return pi.actualizar(id_proyecto, datos)


def eliminar(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.eliminar(id_proyecto)


def asociar_semilleros(id_proyecto: str, semillero_ids: List[str]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_semilleros(id_proyecto, semillero_ids)


def obtener_semilleros(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_semilleros(id_proyecto)


def asociar_coinvestigadores(id_proyecto: str, investigador_ids: List[str]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_coinvestigadores(id_proyecto, investigador_ids)


def obtener_coinvestigadores(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_coinvestigadores(id_proyecto)


def asociar_estudiantes(id_proyecto: str, estudiante_ids: List[str]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_estudiantes(id_proyecto, estudiante_ids)


def obtener_estudiantes(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_estudiantes(id_proyecto)


def asociar_grupos(id_proyecto: str, grupo_ids: List[int]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_grupos(id_proyecto, grupo_ids)


def obtener_grupos(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_grupos(id_proyecto)
