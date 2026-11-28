import os
import re
from typing import Any, Dict, List, Optional
from backend.shared.infrastructure.database.mysql_connection import get_connection


def _normalizar_nombre(texto: Any) -> str:
    """Normaliza un nombre para comparar sin tildes, mayúsculas ni espacios repetidos."""
    t = str(texto or "").replace("\xa0", " ").strip().lower()
    t = t.translate(str.maketrans("áéíóúüñàèìòù", "aeiouunaeiou"))
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return " ".join(t.split())


def _clave_coincidencia(texto: Any) -> str:
    """Como _normalizar_nombre pero sin espacios: el PDF a veces trae las palabras
    pegadas ("Infraestructurasresilientes") y debe coincidir con
    "Infraestructuras resilientes" de la base de datos."""
    return _normalizar_nombre(texto).replace(" ", "")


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
                    p.fecha_aprob_cierre_comite,
                    p.num_acta_cierre,
                    p.valor_total,
                    p.resumen,
                    p.problema_investigacion,
                    p.pregunta_problema,
                    p.objetivo_general,
                    p.tipo_proyecto_id,
                    tp.nombre_tipo AS nombre_tipo_proyecto,
                    p.subtipo_proyecto_id,
                    st.nombre_subtipo AS nombre_subtipo_proyecto,
                    p.investigador_principal_id,
                    i.nombre AS nombre_investigador
                FROM PROYECTOS_INVESTIGACION p
                LEFT JOIN INVESTIGADORES i ON p.investigador_principal_id = i.id_investigador
                LEFT JOIN TIPOS_PROYECTOS_INVESTIGACION tp ON p.tipo_proyecto_id = tp.id_tipo_proyecto
                LEFT JOIN SUBTIPOS_PROYECTOS_INVESTIGACION st ON p.subtipo_proyecto_id = st.id_subtipo_proyecto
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
                    p.fecha_aprob_cierre_comite,
                    p.num_acta_cierre,
                    p.valor_total,
                    p.resumen,
                    p.problema_investigacion,
                    p.pregunta_problema,
                    p.objetivo_general,
                    p.tipo_proyecto_id,
                    tp.nombre_tipo AS nombre_tipo_proyecto,
                    p.subtipo_proyecto_id,
                    st.nombre_subtipo AS nombre_subtipo_proyecto,
                    p.investigador_principal_id,
                    i.nombre AS nombre_investigador
                FROM PROYECTOS_INVESTIGACION p
                LEFT JOIN INVESTIGADORES i ON p.investigador_principal_id = i.id_investigador
                LEFT JOIN TIPOS_PROYECTOS_INVESTIGACION tp ON p.tipo_proyecto_id = tp.id_tipo_proyecto
                LEFT JOIN SUBTIPOS_PROYECTOS_INVESTIGACION st ON p.subtipo_proyecto_id = st.id_subtipo_proyecto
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
                p.fecha_aprob_cierre_comite,
                p.num_acta_cierre,
                p.valor_total,
                p.resumen,
                p.problema_investigacion,
                p.pregunta_problema,
                p.objetivo_general,
                p.tipo_proyecto_id,
                tp.nombre_tipo AS nombre_tipo_proyecto,
                p.subtipo_proyecto_id,
                st.nombre_subtipo AS nombre_subtipo_proyecto,
                p.investigador_principal_id,
                i.nombre AS nombre_investigador
            FROM PROYECTOS_INVESTIGACION p
            LEFT JOIN INVESTIGADORES i ON p.investigador_principal_id = i.id_investigador
            LEFT JOIN TIPOS_PROYECTOS_INVESTIGACION tp ON p.tipo_proyecto_id = tp.id_tipo_proyecto
            LEFT JOIN SUBTIPOS_PROYECTOS_INVESTIGACION st ON p.subtipo_proyecto_id = st.id_subtipo_proyecto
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

    # CATÁLOGOS: TIPO / SUBTIPO DE PROYECTO (FK con solo dos opciones cada uno)
    def _buscar_tipo_proyecto(self, valor: str) -> Optional[str]:
        """Resuelve el id de TIPOS_PROYECTOS_INVESTIGACION por id, nombre o palabra clave."""
        self.cursor.execute("SELECT id_tipo_proyecto, nombre_tipo FROM TIPOS_PROYECTOS_INVESTIGACION")
        filas = self.cursor.fetchall()
        self._clear_results()
        if not filas:
            return None
        buscado = _normalizar_nombre(valor)
        for f in filas:
            if str(f["id_tipo_proyecto"]) == str(valor):
                return f["id_tipo_proyecto"]
        for f in filas:
            if _normalizar_nombre(f["nombre_tipo"]) == buscado:
                return f["id_tipo_proyecto"]
        for f in filas:
            nombre = _normalizar_nombre(f["nombre_tipo"])
            if "interno" in buscado and "interno" in nombre:
                return f["id_tipo_proyecto"]
            if "externo" in buscado and "externo" in nombre:
                return f["id_tipo_proyecto"]
        return None

    def _buscar_subtipo_proyecto(self, valor: str) -> Optional[str]:
        """Resuelve el id de SUBTIPOS_PROYECTOS_INVESTIGACION por id, nombre o palabra clave."""
        self.cursor.execute("SELECT id_subtipo_proyecto, nombre_subtipo FROM SUBTIPOS_PROYECTOS_INVESTIGACION")
        filas = self.cursor.fetchall()
        self._clear_results()
        if not filas:
            return None
        buscado = _normalizar_nombre(valor)
        for f in filas:
            if str(f["id_subtipo_proyecto"]) == str(valor):
                return f["id_subtipo_proyecto"]
        for f in filas:
            if _normalizar_nombre(f["nombre_subtipo"]) == buscado:
                return f["id_subtipo_proyecto"]
        for f in filas:
            nombre = _normalizar_nombre(f["nombre_subtipo"])
            if "especie" in buscado and "especie" in nombre:
                return f["id_subtipo_proyecto"]
            if "dinero" in buscado and "dinero" in nombre:
                return f["id_subtipo_proyecto"]
        return None

    def _resolver_tipo_subtipo(self, datos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Devuelve {'tipo_proyecto_id', 'subtipo_proyecto_id'} o un dict de error."""
        tipo_id = None
        subtipo_id = None
        if datos.get("tipo_proyecto_id"):
            tipo_id = self._buscar_tipo_proyecto(datos["tipo_proyecto_id"])
            if not tipo_id:
                return {"error": f'No existe un tipo de proyecto con ID: {datos["tipo_proyecto_id"]}'}
        elif datos.get("tipo_proyecto"):
            tipo_id = self._buscar_tipo_proyecto(datos["tipo_proyecto"])
            if not tipo_id:
                return {"error": f'No se encontro en el catalogo el tipo de proyecto: {datos["tipo_proyecto"]}'}
        if datos.get("subtipo_proyecto_id"):
            subtipo_id = self._buscar_subtipo_proyecto(datos["subtipo_proyecto_id"])
            if not subtipo_id:
                return {"error": f'No existe un subtipo de proyecto con ID: {datos["subtipo_proyecto_id"]}'}
        elif datos.get("subtipo_proyecto"):
            subtipo_id = self._buscar_subtipo_proyecto(datos["subtipo_proyecto"])
            if not subtipo_id:
                return {"error": f'No se encontro en el catalogo el subtipo de proyecto: {datos["subtipo_proyecto"]}'}
        return {"tipo_proyecto_id": tipo_id, "subtipo_proyecto_id": subtipo_id}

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

            resolucion = self._resolver_tipo_subtipo(datos)
            if resolucion.get('error'):
                return {'success': False, 'error': resolucion['error']}

            query = """
                INSERT INTO PROYECTOS_INVESTIGACION (
                    nombre_proyecto, estado, codigo, fecha_inicio, fecha_finalizacion,
                    convocatoria, fecha_aprob_cierre_comite,
                    num_acta_cierre, investigador_principal_id,
                    valor_total, resumen, problema_investigacion, pregunta_problema,
                    objetivo_general, tipo_proyecto_id, subtipo_proyecto_id
                ) VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s,
                    %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s
                )
            """
            valores = (
                nombre,
                datos.get('estado', 'VIGENTE'),
                codigo,
                datos.get('fecha_inicio'),
                datos.get('fecha_finalizacion'),
                datos.get('convocatoria'),
                datos.get('fecha_aprob_cierre_comite'),
                datos.get('num_acta_cierre'),
                datos.get('investigador_principal_id'),
                datos.get('valor_total'),
                datos.get('resumen'),
                datos.get('problema_investigacion'),
                datos.get('pregunta_problema'),
                datos.get('objetivo_general'),
                resolucion.get('tipo_proyecto_id'),
                resolucion.get('subtipo_proyecto_id'),
            )
            self.cursor.execute(query, valores)
            self.connection.commit()
            id_proyecto = self.cursor.lastrowid
            self._clear_results()

            if not id_proyecto:
                # Respaldo: si el motor no devuelve lastrowid, el código es único
                # y permite recuperar el ID recién insertado
                self.cursor.execute(
                    "SELECT id_proyecto_investigacion FROM PROYECTOS_INVESTIGACION WHERE codigo = %s",
                    (codigo,)
                )
                fila = self.cursor.fetchone()
                self._clear_results()
                if fila:
                    id_proyecto = fila['id_proyecto_investigacion']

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

            # Acepta los catálogos por id o por nombre (viene del PDF)
            if 'tipo_proyecto_id' in datos or 'tipo_proyecto' in datos or \
               'subtipo_proyecto_id' in datos or 'subtipo_proyecto' in datos:
                resolucion = self._resolver_tipo_subtipo(datos)
                if resolucion.get('error'):
                    return {'success': False, 'error': resolucion['error']}
                if resolucion.get('tipo_proyecto_id'):
                    datos['tipo_proyecto_id'] = resolucion['tipo_proyecto_id']
                if resolucion.get('subtipo_proyecto_id'):
                    datos['subtipo_proyecto_id'] = resolucion['subtipo_proyecto_id']
                datos.pop('tipo_proyecto', None)
                datos.pop('subtipo_proyecto', None)

            campos_permitidos = [
                'nombre_proyecto', 'estado', 'codigo', 'fecha_inicio', 'fecha_finalizacion',
                'convocatoria', 'fecha_aprob_cierre_comite',
                'num_acta_cierre', 'investigador_principal_id',
                'valor_total', 'resumen', 'problema_investigacion', 'pregunta_problema',
                'objetivo_general', 'tipo_proyecto_id', 'subtipo_proyecto_id'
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
            'ods': "SELECT COUNT(*) AS total FROM ODS_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
            'lineas_investigacion': "SELECT COUNT(*) AS total FROM LINEAS_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
            'financiadores': "SELECT COUNT(*) AS total FROM FINANCIADORES_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
            'impactos': "SELECT COUNT(*) AS total FROM IMPACTOS_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
            'proyectos_curriculares': "SELECT COUNT(*) AS total FROM PRO_CURRICULARES_PRO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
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
                self._clear_results()

            self.connection.commit()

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

    # CATÁLOGOS PARA EL FRONTEND (selección de ODS y líneas)

    def listar_catalogo_ods(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            self.cursor.execute(
                "SELECT id_ods, nombre_ods FROM OBJETIVOS_DESARROLLO_SOSTENIBLE ORDER BY nombre_ods"
            )
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo catalogo de ODS: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def listar_catalogo_lineas(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            self.cursor.execute(
                "SELECT id_linea_investigacion, nombre_linea_investigacion "
                "FROM LINEAS_INVESTIGACION ORDER BY nombre_linea_investigacion"
            )
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo catalogo de lineas de investigacion: {e}")
            return []
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: ODS

    def obtener_ods(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT o.id_ods, o.nombre_ods
                FROM OBJETIVOS_DESARROLLO_SOSTENIBLE o
                INNER JOIN ODS_PROYECTO_INVESTIGACION op ON o.id_ods = op.ods_id
                WHERE op.proyecto_investigacion_id = %s
                ORDER BY o.nombre_ods
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo ODS del proyecto: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def asociar_ods(self, id_proyecto: str, nombres: List[str]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            self.cursor.execute("SELECT id_ods, nombre_ods FROM OBJETIVOS_DESARROLLO_SOSTENIBLE")
            catalogo = self.cursor.fetchall()
            self._clear_results()
            indice: Dict[str, str] = {}
            for ods in catalogo:
                clave = _clave_coincidencia(ods['nombre_ods'])
                if clave:
                    indice.setdefault(clave, ods['id_ods'])

            ids: List[str] = []
            no_encontrados: List[str] = []
            for nombre in nombres:
                # el PDF trae "2 - Hambre Cero": se quita el prefijo numérico
                limpio = re.sub(r"^\s*\d+\s*[-–—.:)]+\s*", "", str(nombre)).strip()
                clave = _clave_coincidencia(limpio)
                ods_id = indice.get(clave) if clave else None
                if ods_id:
                    if ods_id not in ids:
                        ids.append(ods_id)
                elif nombre not in no_encontrados:
                    no_encontrados.append(nombre)

            self.cursor.execute(
                "DELETE FROM ODS_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if ids:
                query = """
                    INSERT INTO ODS_PROYECTO_INVESTIGACION (proyecto_investigacion_id, ods_id)
                    VALUES (%s, %s)
                """
                self.cursor.executemany(query, [(id_proyecto, oid) for oid in ids])
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'ODS asociados correctamente',
                'total': len(ids),
                'no_encontrados': no_encontrados,
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando ODS: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: LÍNEAS DE INVESTIGACIÓN

    def obtener_lineas(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT l.id_linea_investigacion, l.nombre_linea_investigacion
                FROM LINEAS_INVESTIGACION l
                INNER JOIN LINEAS_PROYECTO_INVESTIGACION lp ON l.id_linea_investigacion = lp.linea_investigacion_id
                WHERE lp.proyecto_investigacion_id = %s
                ORDER BY l.nombre_linea_investigacion
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo lineas del proyecto: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def asociar_lineas(self, id_proyecto: str, nombres: List[str]) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            self.cursor.execute("SELECT id_linea_investigacion, nombre_linea_investigacion FROM LINEAS_INVESTIGACION")
            catalogo = self.cursor.fetchall()
            self._clear_results()
            # comparación normalizando las dos partes (pueden diferir por tildes/mayúsculas)
            indice: Dict[str, str] = {}
            for linea in catalogo:
                clave = _clave_coincidencia(linea['nombre_linea_investigacion'])
                if clave:
                    indice.setdefault(clave, linea['id_linea_investigacion'])

            ids: List[str] = []
            no_encontradas: List[str] = []
            for nombre in nombres:
                clave = _clave_coincidencia(nombre)
                linea_id = indice.get(clave) if clave else None
                if linea_id:
                    if linea_id not in ids:
                        ids.append(linea_id)
                elif nombre not in no_encontradas:
                    no_encontradas.append(nombre)

            self.cursor.execute(
                "DELETE FROM LINEAS_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if ids:
                query = """
                    INSERT INTO LINEAS_PROYECTO_INVESTIGACION (proyecto_investigacion_id, linea_investigacion_id)
                    VALUES (%s, %s)
                """
                self.cursor.executemany(query, [(id_proyecto, lid) for lid in ids])
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Lineas de investigacion asociadas correctamente',
                'total': len(ids),
                'no_encontradas': no_encontradas,
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando lineas de investigacion: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: FINANCIADORES

    def obtener_financiadores(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT f.id_financiador, f.nombre_financiador, fp.dinero, fp.especie, fp.monto_total
                FROM FINANCIADORES f
                INNER JOIN FINANCIADORES_PROYECTO_INVESTIGACION fp ON f.id_financiador = fp.financiador_id
                WHERE fp.proyecto_investigacion_id = %s
                ORDER BY f.nombre_financiador
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo financiadores del proyecto: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def asociar_financiadores(
        self, id_proyecto: str, financiadores: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            self.cursor.execute("SELECT id_financiador, nombre_financiador FROM FINANCIADORES")
            catalogo = self.cursor.fetchall()
            self._clear_results()
            indice: Dict[str, str] = {}
            for fin in catalogo:
                clave = _clave_coincidencia(fin['nombre_financiador'])
                if clave:
                    indice.setdefault(clave, fin['id_financiador'])

            self.cursor.execute(
                "DELETE FROM FINANCIADORES_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            insertados = 0
            for fin in financiadores:
                nombre = str(fin.get('nombre_financiador') or fin.get('nombre') or '').strip()
                if not nombre:
                    continue
                clave = _clave_coincidencia(nombre)
                financiador_id = indice.get(clave)
                if not financiador_id:
                    # si no está registrado, se crea
                    self.cursor.execute("INSERT INTO FINANCIADORES (nombre_financiador) VALUES (%s)", (nombre,))
                    self.cursor.execute(
                        "SELECT id_financiador FROM FINANCIADORES WHERE nombre_financiador = %s LIMIT 1",
                        (nombre,)
                    )
                    fila = self.cursor.fetchone()
                    self._clear_results()
                    if not fila:
                        return {'success': False, 'error': f'No se pudo registrar el financiador: {nombre}'}
                    financiador_id = fila['id_financiador']
                    indice[clave] = financiador_id

                self.cursor.execute(
                    """
                    INSERT INTO FINANCIADORES_PROYECTO_INVESTIGACION
                        (proyecto_investigacion_id, financiador_id, dinero, especie, monto_total)
                    VALUES (%s, %s, %s, %s, %s)
                    """,
                    (
                        id_proyecto,
                        financiador_id,
                        fin.get('dinero'),
                        fin.get('especie'),
                        fin.get('monto_total'),
                    )
                )
                self._clear_results()
                insertados += 1

            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Financiadores asociados correctamente',
                'total': insertados,
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando financiadores: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    # CATÁLOGO DE FINANCIADORES (evita duplicar: la comparación es sin tildes ni espacios)

    def listar_catalogo_financiadores(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            self.cursor.execute(
                "SELECT id_financiador, nombre_financiador FROM FINANCIADORES ORDER BY nombre_financiador"
            )
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo catalogo de financiadores: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def crear_financiador(self, nombre: str) -> Dict[str, Any]:
        """Registra un financiador; si ya existe (aunque venga con otras mayúsculas
        o sin espacios), devuelve el existente en vez de duplicarlo."""
        try:
            nombre = str(nombre or "").replace("\xa0", " ").strip()
            if not nombre:
                return {'success': False, 'error': 'El nombre del financiador es obligatorio'}
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            self.cursor.execute("SELECT id_financiador, nombre_financiador FROM FINANCIADORES")
            catalogo = self.cursor.fetchall()
            self._clear_results()
            clave = _clave_coincidencia(nombre)
            if clave:
                for f in catalogo:
                    if _clave_coincidencia(f['nombre_financiador']) == clave:
                        return {
                            'success': True,
                            'creado': False,
                            'message': 'El financiador ya existe en la base de datos',
                            'data': f,
                        }

            self.cursor.execute("INSERT INTO FINANCIADORES (nombre_financiador) VALUES (%s)", (nombre,))
            self.connection.commit()
            self.cursor.execute(
                "SELECT id_financiador, nombre_financiador FROM FINANCIADORES WHERE nombre_financiador = %s LIMIT 1",
                (nombre,)
            )
            fila = self.cursor.fetchone()
            self._clear_results()
            if not fila:
                return {'success': False, 'error': 'No se pudo registrar el financiador'}
            return {
                'success': True,
                'creado': True,
                'message': 'Financiador registrado correctamente',
                'data': fila,
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error creando financiador: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: IMPACTOS (sección 13)

    def listar_catalogo_impactos(self) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            self.cursor.execute(
                "SELECT id_tipo_impacto, nombre_tipo_impacto FROM TIPOS_IMPACTO ORDER BY nombre_tipo_impacto"
            )
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo catalogo de tipos de impacto: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def obtener_impactos(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT t.id_tipo_impacto, t.nombre_tipo_impacto, i.tipo_plazo, i.justificacion
                FROM IMPACTOS_PROYECTO_INVESTIGACION i
                INNER JOIN TIPOS_IMPACTO t ON t.id_tipo_impacto = i.tipo_impacto_id
                WHERE i.proyecto_investigacion_id = %s
                ORDER BY t.nombre_tipo_impacto
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo impactos del proyecto: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def asociar_impactos(self, id_proyecto: str, impactos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Reemplaza los impactos del proyecto. El tipo se compara contra el catálogo
        TIPOS_IMPACTO normalizando tildes/mayúsculas/espacios (y aceptando contención:
        "impacto social" ⊂ "impacto social en la ejecución del proyecto"); si no está
        registrado se crea, para no perder el impacto que trae el PDF."""
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            self.cursor.execute("SELECT id_tipo_impacto, nombre_tipo_impacto FROM TIPOS_IMPACTO")
            catalogo = self.cursor.fetchall()
            self._clear_results()
            indice: Dict[str, str] = {}
            claves_catalogo: List[str] = []
            for tipo in catalogo:
                clave = _clave_coincidencia(tipo['nombre_tipo_impacto'])
                if clave:
                    indice.setdefault(clave, tipo['id_tipo_impacto'])
                    if clave not in claves_catalogo:
                        claves_catalogo.append(clave)

            filas: List[tuple] = []
            vistos: set = set()
            nuevos: List[str] = []
            for imp in impactos:
                nombre = str(
                    imp.get('tipo_impacto') or imp.get('nombre_tipo_impacto') or ''
                ).replace("\xa0", " ").strip()
                if not nombre:
                    continue
                clave = _clave_coincidencia(nombre)
                tipo_id = indice.get(clave) if clave else None
                if not tipo_id and clave and len(clave) >= 6:
                    # contención en un solo sentido, solo si el candidato es único
                    candidatos = [
                        c for c in claves_catalogo
                        if c.startswith(clave) or clave.startswith(c)
                    ]
                    if len(candidatos) == 1:
                        tipo_id = indice[candidatos[0]]
                if not tipo_id:
                    self.cursor.execute(
                        "INSERT INTO TIPOS_IMPACTO (nombre_tipo_impacto) VALUES (%s)", (nombre,)
                    )
                    self.cursor.execute(
                        "SELECT id_tipo_impacto FROM TIPOS_IMPACTO WHERE nombre_tipo_impacto = %s LIMIT 1",
                        (nombre,)
                    )
                    fila = self.cursor.fetchone()
                    self._clear_results()
                    if not fila:
                        return {'success': False, 'error': f'No se pudo registrar el tipo de impacto: {nombre}'}
                    tipo_id = fila['id_tipo_impacto']
                    if clave:
                        indice[clave] = tipo_id
                        claves_catalogo.append(clave)
                    nuevos.append(nombre)

                # el PK (proyecto, tipo) no admite filas repetidas
                if tipo_id in vistos:
                    continue
                vistos.add(tipo_id)
                filas.append((
                    id_proyecto,
                    tipo_id,
                    imp.get('tipo_plazo') or None,  # "" violaría el CHECK de la BD
                    imp.get('justificacion') or None,
                ))

            self.cursor.execute(
                "DELETE FROM IMPACTOS_PROYECTO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if filas:
                self.cursor.executemany(
                    """
                    INSERT INTO IMPACTOS_PROYECTO_INVESTIGACION
                        (proyecto_investigacion_id, tipo_impacto_id, tipo_plazo, justificacion)
                    VALUES (%s, %s, %s, %s)
                    """,
                    filas,
                )
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Impactos asociados correctamente',
                'total': len(filas),
                'tipos_nuevos': nuevos,
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando impactos: {e}")
            return {'success': False, 'error': str(e)}
        finally:
            self.cerrar_conexion()

    # ASOCIACIONES: PROYECTOS CURRICULARES

    def obtener_proyectos_curriculares(self, id_proyecto: str) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT pc.id_proyecto, pc.nombre_proyecto
                FROM PROYECTOS_CURRICULARES pc
                INNER JOIN PRO_CURRICULARES_PRO_INVESTIGACION pp ON pc.id_proyecto = pp.proyecto_curricular_id
                WHERE pp.proyecto_investigacion_id = %s
                ORDER BY pc.nombre_proyecto
            """
            self.cursor.execute(query, (id_proyecto,))
            resultados = self.cursor.fetchall()
            self._clear_results()
            return resultados
        except Exception as e:
            print(f"Error obteniendo proyectos curriculares del proyecto: {e}")
            return []
        finally:
            self.cerrar_conexion()

    def asociar_proyectos_curriculares(
        self, id_proyecto: str, proyecto_curricular_ids: List[int]
    ) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {'success': False, 'error': 'No se pudo conectar a la base de datos'}

            proyecto = self._obtener_por_id_interno(id_proyecto)
            if not proyecto:
                return {'success': False, 'error': f'No existe un proyecto de investigacion con ID: {id_proyecto}'}

            ids_validos: List[int] = []
            for pid in proyecto_curricular_ids:
                self.cursor.execute("SELECT id_proyecto FROM PROYECTOS_CURRICULARES WHERE id_proyecto = %s", (pid,))
                if not self.cursor.fetchone():
                    self._clear_results()
                    return {'success': False, 'error': f'No existe un proyecto curricular con ID: {pid}'}
                self._clear_results()
                if pid not in ids_validos:
                    ids_validos.append(pid)

            self.cursor.execute(
                "DELETE FROM PRO_CURRICULARES_PRO_INVESTIGACION WHERE proyecto_investigacion_id = %s",
                (id_proyecto,)
            )
            self._clear_results()

            if ids_validos:
                query = """
                    INSERT INTO PRO_CURRICULARES_PRO_INVESTIGACION (proyecto_investigacion_id, proyecto_curricular_id)
                    VALUES (%s, %s)
                """
                self.cursor.executemany(query, [(id_proyecto, pid) for pid in ids_validos])
            self.connection.commit()
            self._clear_results()

            return {
                'success': True,
                'message': 'Proyectos curriculares asociados correctamente',
                'total': len(ids_validos),
            }
        except Exception as e:
            if self.connection:
                self.connection.rollback()
            print(f"Error asociando proyectos curriculares: {e}")
            return {'success': False, 'error': str(e)}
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


def listar_catalogo_ods():
    pi = GuardarProyectoInvestigacion()
    return pi.listar_catalogo_ods()


def listar_catalogo_lineas():
    pi = GuardarProyectoInvestigacion()
    return pi.listar_catalogo_lineas()


def obtener_ods(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_ods(id_proyecto)


def asociar_ods(id_proyecto: str, nombres: List[str]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_ods(id_proyecto, nombres)


def obtener_lineas(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_lineas(id_proyecto)


def asociar_lineas(id_proyecto: str, nombres: List[str]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_lineas(id_proyecto, nombres)


def listar_catalogo_financiadores():
    pi = GuardarProyectoInvestigacion()
    return pi.listar_catalogo_financiadores()


def crear_financiador(nombre: str):
    pi = GuardarProyectoInvestigacion()
    return pi.crear_financiador(nombre)


def obtener_financiadores(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_financiadores(id_proyecto)


def asociar_financiadores(id_proyecto: str, financiadores: List[Dict[str, Any]]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_financiadores(id_proyecto, financiadores)


def listar_catalogo_impactos():
    pi = GuardarProyectoInvestigacion()
    return pi.listar_catalogo_impactos()


def obtener_impactos(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_impactos(id_proyecto)


def asociar_impactos(id_proyecto: str, impactos: List[Dict[str, Any]]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_impactos(id_proyecto, impactos)


def obtener_proyectos_curriculares(id_proyecto: str):
    pi = GuardarProyectoInvestigacion()
    return pi.obtener_proyectos_curriculares(id_proyecto)


def asociar_proyectos_curriculares(id_proyecto: str, proyecto_curricular_ids: List[int]):
    pi = GuardarProyectoInvestigacion()
    return pi.asociar_proyectos_curriculares(id_proyecto, proyecto_curricular_ids)
