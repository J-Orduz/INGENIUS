"""Adaptador de persistencia de usuarios del slice auth (MySQL)."""

import uuid
from typing import List, Optional

import mysql.connector
from mysql.connector import IntegrityError

from backend.auth.domain.entities import Usuario
from backend.auth.domain.errors import UsuarioDuplicado
from backend.shared.infrastructure.database.mysql_connection import get_connection



def _fila_a_usuario(fila: dict) -> Usuario:
    return Usuario(
        id_usuario=str(fila["id_usuario"]),
        username=fila["username"],
        email=fila["email"],
        password_hash=fila.get("password_hash"),
        rol=fila["rol"],
        origen=fila["origen"],
        foto_url=fila.get("foto_url"),
    )


class MySQLUsuarioRepository:
    
    def _conexion(self):
        connection = get_connection()
        if not connection:
            raise RuntimeError("No hay conexión con la base de datos")
        return connection

    def buscar_por_username(self, username: str) -> Optional[Usuario]:
        connection = self._conexion()
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM usuarios WHERE username = %s", (username,))
            fila = cursor.fetchone()
            return _fila_a_usuario(fila) if fila else None
        finally:
            cursor.close()
            connection.close()

    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        connection = self._conexion()
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM usuarios WHERE email = %s", (email,))
            fila = cursor.fetchone()
            return _fila_a_usuario(fila) if fila else None
        finally:
            cursor.close()
            connection.close()

    def buscar_por_id(self, id_usuario: str) -> Optional[Usuario]:
        connection = self._conexion()
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM usuarios WHERE id_usuario = %s", (id_usuario,))
            fila = cursor.fetchone()
            return _fila_a_usuario(fila) if fila else None
        finally:
            cursor.close()
            connection.close()

    def crear(
        self,
        username: str,
        email: Optional[str],
        password_hash: Optional[str],
        rol: str,
        origen: str,
        foto_url: Optional[str] = None,
    ) -> Usuario:
        # PK UUID (VARCHAR(36)) generada en Python: el lastrowid de MySQL no
        # aplica con claves de tipo texto, aunque la columna tenga DEFAULT(UUID()).
        id_usuario = str(uuid.uuid4())
        connection = self._conexion()
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "INSERT INTO usuarios (id_usuario, username, email, password_hash, rol, origen, foto_url)"
                " VALUES (%s, %s, %s, %s, %s, %s, %s)",
                (id_usuario, username, email, password_hash, rol, origen, foto_url),
            )
            connection.commit()
        except IntegrityError:
            connection.rollback()
            raise UsuarioDuplicado("Ya existe un usuario con ese nombre o correo")
        finally:
            cursor.close()
            connection.close()

        usuario = self.buscar_por_id(id_usuario)
        if usuario is None:
            raise RuntimeError("No se pudo recuperar el usuario recién creado")
        return usuario

    def listar(self) -> List[Usuario]:
        connection = self._conexion()
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute("SELECT * FROM usuarios ORDER BY username")
            return [_fila_a_usuario(f) for f in cursor.fetchall() or []]
        finally:
            cursor.close()
            connection.close()

    def actualizar_rol(self, id_usuario: str, rol: str) -> None:
        connection = self._conexion()
        cursor = connection.cursor()
        try:
            cursor.execute("UPDATE usuarios SET rol = %s WHERE id_usuario = %s", (rol, id_usuario))
            connection.commit()
        finally:
            cursor.close()
            connection.close()

    def actualizar_password(self, id_usuario: str, password_hash: str) -> None:
        connection = self._conexion()
        cursor = connection.cursor()
        try:
            cursor.execute(
                "UPDATE usuarios SET password_hash = %s WHERE id_usuario = %s",
                (password_hash, id_usuario),
            )
            connection.commit()
        finally:
            cursor.close()
            connection.close()

    def actualizar_foto(self, id_usuario: str, foto_url: Optional[str]) -> None:
        connection = self._conexion()
        cursor = connection.cursor()
        try:
            cursor.execute(
                "UPDATE usuarios SET foto_url = %s WHERE id_usuario = %s",
                (foto_url, id_usuario),
            )
            connection.commit()
        finally:
            cursor.close()
            connection.close()

    def eliminar(self, id_usuario: str) -> None:
        connection = self._conexion()
        cursor = connection.cursor()
        try:
            cursor.execute("DELETE FROM usuarios WHERE id_usuario = %s", (id_usuario,))
            connection.commit()
        finally:
            cursor.close()
            connection.close()
