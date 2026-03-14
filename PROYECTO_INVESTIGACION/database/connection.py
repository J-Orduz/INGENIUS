import mysql.connector
from mysql.connector import Error

def get_connection():
    """Establece y retorna una conexión a la base de datos MySQL"""
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='Investigacion',
            user='root',
            password='123456'
        )
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error al conectar a MySQL: {e}")
        return None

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