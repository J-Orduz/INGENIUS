"""Adaptador MySQL de la tabla ALERTAS (sincronización, consulta y marcado)."""

import uuid
from typing import Any, Dict, List, Optional
from backend.alertas.domain.entities import normalizar_fecha_ymd
from backend.shared.infrastructure.database.mysql_connection import get_connection


class GuardarAlerta:
    def __init__(self):
        self.connection = None
        self.cursor = None

    def conectar_bd(self) -> bool:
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

    def _existentes_por_proyecto(self, id_proyecto: str) -> Dict[tuple, Dict[str, Any]]:
        query = """
            SELECT id_alerta, tipo_alerta, estado, nombre_alerta, fecha_programada
            FROM ALERTAS
            WHERE proyecto_investigacion_id = %s
        """
        self.cursor.execute(query, (id_proyecto,))
        filas = self.cursor.fetchall() or []
        self._clear_results()
        indice: Dict[tuple, Dict[str, Any]] = {}
        for fila in filas:
            clave = (fila["tipo_alerta"], fila["nombre_alerta"])
            indice[clave] = fila
        return indice

    def sincronizar(self, id_proyecto: str, deseadas: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Concilia las alertas reales del proyecto con la lista de deseadas.

        - Crea las que faltan (PENDIENTE).
        - Actualiza fecha_programada de las que cambiaron y las vuelve a PENDIENTE
          (así, si ya estaban ENVIADA, se reenvían en la nueva ventana).
        - Elimina las que ya no aplican.
        """
        try:
            if not self.conectar_bd():
                return {"success": False, "error": "No hay conexion a la base de datos"}

            existentes = self._existentes_por_proyecto(id_proyecto)
            claves_deseadas = set()
            creadas = 0
            actualizadas = 0
            eliminadas = 0

            for deseada in deseadas:
                clave = (deseada["tipo_alerta"], deseada["nombre_alerta"])
                claves_deseadas.add(clave)
                fecha = deseada["fecha_programada"]

                if clave in existentes:
                    existente = existentes[clave]
                    fecha_existente = normalizar_fecha_ymd(existente["fecha_programada"])
                    if fecha_existente != fecha:
                        self.cursor.execute(
                            """
                            UPDATE ALERTAS
                            SET fecha_programada = %s, estado = 'PENDIENTE'
                            WHERE id_alerta = %s
                            """,
                            (fecha, existente["id_alerta"]),
                        )
                        actualizadas += 1
                else:
                    id_alerta = str(uuid.uuid4())
                    self.cursor.execute(
                        """
                        INSERT INTO ALERTAS
                            (id_alerta, tipo_alerta, estado, nombre_alerta,
                             fecha_programada, proyecto_investigacion_id)
                        VALUES (%s, %s, 'PENDIENTE', %s, %s, %s)
                        """,
                        (
                            id_alerta,
                            deseada["tipo_alerta"],
                            deseada["nombre_alerta"],
                            fecha,
                            id_proyecto,
                        ),
                    )
                    creadas += 1

            for clave, existente in existentes.items():
                if clave not in claves_deseadas:
                    self.cursor.execute(
                        "DELETE FROM ALERTAS WHERE id_alerta = %s",
                        (existente["id_alerta"],),
                    )
                    eliminadas += 1

            self.connection.commit()
            return {
                "success": True,
                "creadas": creadas,
                "actualizadas": actualizadas,
                "eliminadas": eliminadas,
            }
        except Exception as error:
            try:
                if self.connection:
                    self.connection.rollback()
            except Exception:
                pass
            return {"success": False, "error": str(error)}
        finally:
            self.cerrar_conexion()

    def listar(
        self,
        estado: Optional[str] = None,
        tipo_alerta: Optional[str] = None,
        dias: Optional[int] = None,
        enviadas_dias: Optional[int] = None,
        limite: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []

            conditions: List[str] = []
            params: List[Any] = []

            if estado:
                conditions.append("a.estado = %s")
                params.append(estado)
            if tipo_alerta:
                conditions.append("a.tipo_alerta = %s")
                params.append(tipo_alerta)
            if dias is not None:
                # Alertas con fecha programada dentro de los próximos 'dias' días (o ya vencidas).
                conditions.append("a.fecha_programada <= DATE_ADD(CURDATE(), INTERVAL %s DAY)")
                params.append(int(dias))
            if enviadas_dias is not None:
                # Alertas enviadas en los últimos 'enviadas_dias' días (según actualizado_at).
                conditions.append(
                    "a.estado = 'ENVIADA' AND a.actualizado_at >= DATE_SUB(NOW(), INTERVAL %s DAY)"
                )
                params.append(int(enviadas_dias))

            where = f"WHERE {' AND '.join(conditions)}" if conditions else ""
            query = f"""
                SELECT
                    a.id_alerta, a.tipo_alerta, a.estado, a.nombre_alerta,
                    a.fecha_programada, a.created_at, a.actualizado_at,
                    a.proyecto_investigacion_id,
                    p.nombre_proyecto, p.codigo
                FROM ALERTAS a
                LEFT JOIN PROYECTOS_INVESTIGACION p
                    ON a.proyecto_investigacion_id = p.id_proyecto_investigacion
                {where}
                ORDER BY a.fecha_programada DESC
            """
            if limite:
                query += " LIMIT %s"
                params.append(int(limite))

            self.cursor.execute(query, params)
            filas = self.cursor.fetchall() or []
            self._clear_results()
            return filas
        except Exception as error:
            print(f"Error listando alertas: {error}")
            return []
        finally:
            self.cerrar_conexion()

    def pendientes_por_vencer(self, dias: int) -> List[Dict[str, Any]]:
        try:
            if not self.conectar_bd():
                return []
            query = """
                SELECT
                    a.id_alerta, a.tipo_alerta, a.estado, a.nombre_alerta,
                    a.fecha_programada, a.proyecto_investigacion_id,
                    p.nombre_proyecto, p.codigo
                FROM ALERTAS a
                LEFT JOIN PROYECTOS_INVESTIGACION p
                    ON a.proyecto_investigacion_id = p.id_proyecto_investigacion
                WHERE a.estado = 'PENDIENTE'
                  AND a.fecha_programada <= DATE_ADD(CURDATE(), INTERVAL %s DAY)
                ORDER BY a.fecha_programada
            """
            self.cursor.execute(query, (int(dias),))
            filas = self.cursor.fetchall() or []
            self._clear_results()
            return filas
        except Exception as error:
            print(f"Error obteniendo alertas pendientes: {error}")
            return []
        finally:
            self.cerrar_conexion()

    def marcar_enviada(self, id_alerta: str) -> Dict[str, Any]:
        try:
            if not self.conectar_bd():
                return {"success": False, "error": "No hay conexion a la base de datos"}
            self.cursor.execute(
                "UPDATE ALERTAS SET estado = 'ENVIADA' WHERE id_alerta = %s",
                (id_alerta,),
            )
            self.connection.commit()
            return {"success": True}
        except Exception as error:
            try:
                if self.connection:
                    self.connection.rollback()
            except Exception:
                pass
            return {"success": False, "error": str(error)}
        finally:
            self.cerrar_conexion()



def sincronizar(id_proyecto: str, deseadas: List[Dict[str, Any]]) -> Dict[str, Any]:
    return GuardarAlerta().sincronizar(id_proyecto, deseadas)


def listar(
    estado: Optional[str] = None,
    tipo_alerta: Optional[str] = None,
    dias: Optional[int] = None,
    enviadas_dias: Optional[int] = None,
    limite: Optional[int] = None,
) -> List[Dict[str, Any]]:
    return GuardarAlerta().listar(estado, tipo_alerta, dias, enviadas_dias, limite)


def pendientes_por_vencer(dias: int) -> List[Dict[str, Any]]:
    return GuardarAlerta().pendientes_por_vencer(dias)


def marcar_enviada(id_alerta: str) -> Dict[str, Any]:
    return GuardarAlerta().marcar_enviada(id_alerta)
