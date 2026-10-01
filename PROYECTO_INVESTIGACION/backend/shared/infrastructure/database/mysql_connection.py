"""Adaptador MySQL compartido."""

import mysql.connector
from mysql.connector import Error
from backend.bootstrap.settings import mysql_settings

def get_connection():
    settings = mysql_settings()
    try:
        connection = mysql.connector.connect(
            host=settings.host,
            database=settings.database,
            user=settings.user,
            password=settings.password,
            autocommit=False,
            consume_results=True,
            use_pure=True,
            get_warnings=False,
        )
        return connection if connection.is_connected() else None
    except Error as error:
        print(f"Error al conectar a MySQL: {error}")
        return None


def test_connection() -> bool:
    connection = get_connection()
    if not connection:
        print("Error de conexión a MySQL")
        return False
    connection.close()
    print("Conexión exitosa a MySQL")
    return True


def clear_cursor_results(cursor) -> None:
    """Consume resultados pendientes, conservando el comportamiento histórico."""
    try:
        while cursor.nextset():
            pass
    except Exception:
        pass
