"""Adaptador de persistencia."""

class MySQLNovedadRepository:
    def listar_por_proyecto(self, id_proyecto: str):
        from backend.novedades.infrastructure.adapters import guardar_novedad
        return guardar_novedad.obtener_novedades_por_proyecto(id_proyecto)

    def obtener(self, id_novedad: str):
        from backend.novedades.infrastructure.adapters import guardar_novedad
        return guardar_novedad.obtener_novedad_por_id(id_novedad)

    def crear(self, datos: dict):
        from backend.novedades.infrastructure.adapters import guardar_novedad
        return guardar_novedad.crear_novedad(datos)

    def actualizar(self, id_novedad: str, datos: dict):
        from backend.novedades.infrastructure.adapters import guardar_novedad
        return guardar_novedad.actualizar_novedad(id_novedad, datos)

    def eliminar(self, id_novedad: str):
        from backend.novedades.infrastructure.adapters import guardar_novedad
        return guardar_novedad.eliminar_novedad(id_novedad)
