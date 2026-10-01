"""Adaptador de persistencia."""

class MySQLSemilleroRepository:
    def listar(self):
        from backend.semilleros.infrastructure.adapters import guardar_semillero
        return guardar_semillero.obtener_todos()

    def obtener(self, id_semillero: str):
        from backend.semilleros.infrastructure.adapters import guardar_semillero
        return guardar_semillero.obtener_por_id(id_semillero)

    def crear(self, nombre_semillero: str, grupo_id=None):
        from backend.semilleros.infrastructure.adapters import guardar_semillero
        return guardar_semillero.crear(nombre_semillero, grupo_id)

    def actualizar(self, id_semillero: str, datos: dict):
        from backend.semilleros.infrastructure.adapters import guardar_semillero
        return guardar_semillero.actualizar(id_semillero, datos)

    def eliminar(self, id_semillero: str):
        from backend.semilleros.infrastructure.adapters import guardar_semillero
        return guardar_semillero.eliminar(id_semillero)
