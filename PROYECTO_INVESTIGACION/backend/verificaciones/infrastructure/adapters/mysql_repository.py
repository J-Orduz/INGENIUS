from datetime import date, datetime
from typing import Dict, Optional
from backend.shared.domain.errors import ValidationError
from backend.shared.infrastructure.database.mysql_connection import get_connection
from backend.verificaciones.domain.entities import (
    FUENTE_REVISTAS_HOMOLOGADAS,
    FUENTE_REVISTAS_NACIONALES,
    FUENTES_VERIFICACION,
    Verificacion,
)


class MySQLVerificacionRepository:
    def registrar(self, verificacion: Verificacion) -> Verificacion:
        connection, cursor = self._conectar()
        try:
            cursor.execute(
                "INSERT INTO VERIFICACIONES (nombre_verificacion, fecha_verificacion) "
                "VALUES (%s, CURDATE()) "
                "ON DUPLICATE KEY UPDATE fecha_verificacion = CURDATE()",
                (verificacion.nombre_archivo,),
            )
            cursor.execute(
                "SELECT id_verificacion, nombre_verificacion, fecha_verificacion "
                "FROM VERIFICACIONES WHERE nombre_verificacion = %s",
                (verificacion.nombre_archivo,),
            )
            fila = cursor.fetchone()
            if fila is None:
                raise RuntimeError("No se pudo leer la verificación registrada")
            self._cerrar(connection, cursor, commit=True)
            return Verificacion(
                fuente=verificacion.fuente,
                nombre_archivo=fila["nombre_verificacion"],
                id_verificacion=fila["id_verificacion"],
                fecha_verificacion=self._convertir_fecha(fila["fecha_verificacion"]),
            )
        except Exception:
            self._cerrar(connection, cursor, commit=False)
            raise

    def registrar_version(self, fuente: str, nombre_archivo: str) -> dict:
        return self.registrar(Verificacion(fuente=fuente, nombre_archivo=nombre_archivo)).to_dict()

    def registrar_version_nacional(self, nombre_archivo: str) -> dict:
        """Método que consume el slice `revistas` tras sincronizar nacionales."""
        return self.registrar_version(FUENTE_REVISTAS_NACIONALES, nombre_archivo)

    def registrar_version_homologada(self, nombre_archivo: str) -> dict:
        """Método que consume el slice `revistas` tras sincronizar homologadas."""
        return self.registrar_version(FUENTE_REVISTAS_HOMOLOGADAS, nombre_archivo)

    def obtener_ultima(self, fuente: str) -> Optional[Verificacion]:
        extension = self._extension_fuente(fuente)
        connection, cursor = self._conectar()
        try:
            cursor.execute(
                "SELECT id_verificacion, nombre_verificacion, fecha_verificacion "
                "FROM VERIFICACIONES "
                "WHERE LOWER(nombre_verificacion) LIKE %s "
                "ORDER BY fecha_verificacion DESC, id_verificacion DESC "
                "LIMIT 1",
                (f"%{extension}",),
            )
            fila = cursor.fetchone()
            if fila is None:
                return None
            return Verificacion(
                fuente=fuente,
                nombre_archivo=fila["nombre_verificacion"],
                id_verificacion=fila["id_verificacion"],
                fecha_verificacion=self._convertir_fecha(fila["fecha_verificacion"]),
            )
        finally:
            self._cerrar(connection, cursor, commit=False)

    def obtener_resumen_revistas(self) -> Dict[str, Optional[Verificacion]]:
        return {
            FUENTE_REVISTAS_NACIONALES: self.obtener_ultima(FUENTE_REVISTAS_NACIONALES),
            FUENTE_REVISTAS_HOMOLOGADAS: self.obtener_ultima(FUENTE_REVISTAS_HOMOLOGADAS),
        }

    def _conectar(self):
        connection = get_connection()
        if not connection:
            raise RuntimeError("No se pudo conectar a la base de datos")
        return connection, connection.cursor(dictionary=True)

    @staticmethod
    def _cerrar(connection, cursor, commit: bool) -> None:
        try:
            if commit:
                connection.commit()
            else:
                connection.rollback()
        except Exception:
            pass
        finally:
            try:
                if cursor is not None:
                    cursor.close()
            finally:
                if connection is not None:
                    connection.close()

    @staticmethod
    def _extension_fuente(fuente: str) -> str:
        try:
            return FUENTES_VERIFICACION[fuente]["extension"]
        except KeyError:
            raise ValidationError(
                f"Fuente de verificación inválida: {fuente}. "
                f"Fuentes válidas: {', '.join(sorted(FUENTES_VERIFICACION))}"
            )

    @staticmethod
    def _convertir_fecha(valor) -> Optional[date]:
        if valor is None:
            return None
        if isinstance(valor, datetime):
            return valor.date()
        if isinstance(valor, date):
            return valor
        return date.fromisoformat(str(valor))
