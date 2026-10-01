"""Adaptador MySQL. Único lugar con SQL del slice. Implementa RevistaRepository."""

from datetime import datetime
from typing import Optional
from backend.clasificacion_issn.domain.entities import Revista
from backend.shared.infrastructure.database.mysql_connection import get_connection

class MySQLRevistaRepository:
    def _conectar(self):
        connection = get_connection()
        if not connection:
            return None, None
        return connection, connection.cursor(dictionary=True)

    @staticmethod
    def _cerrar(connection, cursor) -> None:
        try:
            if cursor:
                cursor.close()
        finally:
            if connection:
                connection.close()

    def obtener_info(self, issn_normalizado: str) -> Optional[Revista]:
        connection, cursor = self._conectar()
        if not connection:
            return None
        try:
            cursor.execute(
                "SELECT i.revista_nacional_id, i.revista_homologada_id "
                "FROM ISSN i WHERE i.issn_normalizado = %s",
                (issn_normalizado,),
            )
            fila = cursor.fetchone()
            if not fila:
                return None
            if fila["revista_nacional_id"]:
                return self._info_nacional(cursor, fila["revista_nacional_id"])
            if fila["revista_homologada_id"]:
                return self._info_internacional(cursor, fila["revista_homologada_id"])
            return None
        except Exception:
            return None
        finally:
            self._cerrar(connection, cursor)

    def _info_nacional(self, cursor, revista_id: int) -> Optional[Revista]:
        cursor.execute("SELECT nombre FROM REVISTA_NACIONAL WHERE revista_nacional_id = %s", (revista_id,))
        revista = cursor.fetchone()
        if not revista:
            return None
        cursor.execute(
            "SELECT anio, clasificacion FROM PUBLICACION "
            "WHERE revista_nacional_id = %s ORDER BY anio DESC LIMIT 1",
            (revista_id,),
        )
        clasificacion = cursor.fetchone()
        return Revista(
            nombre=revista["nombre"],
            tipo="Nacional",
            revista_id=revista_id,
            clasificacion=clasificacion["clasificacion"] if clasificacion else "Sin clasificación",
            anio_vigencia=clasificacion["anio"] if clasificacion else None,
        )

    def _info_internacional(self, cursor, revista_id: int) -> Optional[Revista]:
        cursor.execute("SELECT nombre FROM REVISTA_HOMOLOGADA WHERE revista_homologada_id = %s", (revista_id,))
        revista = cursor.fetchone()
        if not revista:
            return None
        hoy = datetime.now().date()
        cursor.execute(
            "SELECT fecha_inicial, fecha_final, clasificacion FROM VIGENCIA "
            "WHERE revista_homologada_id = %s AND %s BETWEEN fecha_inicial AND fecha_final "
            "ORDER BY fecha_inicial DESC LIMIT 1",
            (revista_id, hoy),
        )
        vigencia = cursor.fetchone()
        if not vigencia:
            cursor.execute(
                "SELECT fecha_inicial, fecha_final, clasificacion FROM VIGENCIA "
                "WHERE revista_homologada_id = %s ORDER BY fecha_inicial DESC LIMIT 1",
                (revista_id,),
            )
            vigencia = cursor.fetchone()
        return Revista(
            nombre=revista["nombre"],
            tipo="Internacional",
            revista_id=revista_id,
            clasificacion=vigencia["clasificacion"] if vigencia else "Sin clasificación",
            fecha_vigencia=f"{vigencia['fecha_inicial']} - {vigencia['fecha_final']}" if vigencia else None,
        )

    def obtener_clasificacion(self, issn_normalizado: str) -> Optional[str]:
        info = self.obtener_info(issn_normalizado)
        return info.clasificacion if info else None

    def obtener_nombre(self, issn_normalizado: str) -> Optional[str]:
        info = self.obtener_info(issn_normalizado)
        return info.nombre if info else None

    def clasificar_articulo(self, issn_normalizado: str, nombre_revista: Optional[str] = None) -> dict:
        info = self.obtener_info(issn_normalizado)
        if info:
            datos = info.to_dict()
            datos.update({"encontrado": True, "metodo": "ISSN"})
            return datos
        if nombre_revista:
            connection, cursor = self._conectar()
            if connection:
                try:
                    nombre = nombre_revista.lower().strip()
                    cursor.execute(
                        "SELECT revista_nacional_id, nombre FROM REVISTA_NACIONAL "
                        "WHERE LOWER(nombre) LIKE %s LIMIT 1",
                        (f"%{nombre}%",),
                    )
                    nacional = cursor.fetchone()
                    if nacional:
                        encontrada = self._info_nacional(cursor, nacional["revista_nacional_id"])
                        if encontrada:
                            datos = encontrada.to_dict()
                            datos.update({"encontrado": True, "metodo": "Nombre (aproximado)"})
                            return datos
                    cursor.execute(
                        "SELECT revista_homologada_id, nombre FROM REVISTA_HOMOLOGADA "
                        "WHERE LOWER(nombre) LIKE %s LIMIT 1",
                        (f"%{nombre}%",),
                    )
                    homologada = cursor.fetchone()
                    if homologada:
                        encontrada = self._info_internacional(cursor, homologada["revista_homologada_id"])
                        if encontrada:
                            datos = encontrada.to_dict()
                            datos.update({"encontrado": True, "metodo": "Nombre (aproximado)"})
                            return datos
                finally:
                    self._cerrar(connection, cursor)
        return {
            "encontrado": False,
            "issn": issn_normalizado,
            "nombre": nombre_revista,
            "tipo": "No clasificada",
            "clasificacion": "Sin clasificación",
            "metodo": "No encontrado",
        }
