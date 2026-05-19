import mysql.connector
from mysql.connector import Error
import os
from dotenv import load_dotenv

def get_connection():
    """Establece y retorna una conexión a la base de datos MySQL"""
    # Carga las variables desde el archivo .env
    load_dotenv()
    try:
        connection = mysql.connector.connect(
            host=os.getenv('BD_HOST'),
            database=os.getenv('BD_NAME'),
            user=os.getenv('BD_USER'),
            password=os.getenv('BD_PASSWORD'),
            autocommit=False,
            consume_results=True,
            use_pure=True
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error al conectar a MySQL: {e}")
        return None

def clear_cursor_results(cursor):
    """Limpia todos los resultados pendientes en el cursor"""
    try:
        while cursor.nextset():
            pass
    except:
        pass

def test_connection():
    """Función para probar la conexión"""
    connection = get_connection()
    if connection:
        print("Conexión exitosa a MySQL")
        connection.close()
        return True
    else:
        print("Error de conexión a MySQL")
        return False