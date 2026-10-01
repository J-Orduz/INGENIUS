"""Adaptadores de persistencia."""

from typing import Any, Dict, List, Optional

class MySQLTiposProductoRepository:
    def listar(self) -> List[Dict[str, Any]]:
        from backend.catalogos.infrastructure.adapters import guardar_tipos as db
        return db.obtener_tipos_productos()

    def obtener(self, id_tipo: str) -> Optional[Dict[str, Any]]:
        from backend.catalogos.infrastructure.adapters import guardar_tipos as db
        return db.obtener_tipo_producto_por_id(id_tipo)

    def crear(self, nombre: str) -> Dict[str, Any]:
        from backend.catalogos.infrastructure.adapters import guardar_tipos as db
        return db.crear_tipo_producto(nombre)

    def actualizar(self, id_tipo: str, nombre: str) -> Dict[str, Any]:
        from backend.catalogos.infrastructure.adapters import guardar_tipos as db
        return db.actualizar_tipo_producto(id_tipo, nombre)

    def eliminar(self, id_tipo: str) -> Dict[str, Any]:
        from backend.catalogos.infrastructure.adapters import guardar_tipos as db
        return db.eliminar_tipo_producto(id_tipo)


class MySQLTiposNovedadRepository:
    def listar(self) -> List[Dict[str, Any]]:
        from backend.novedades.infrastructure.adapters import guardar_novedad as db
        return db.obtener_tipos_novedad()

    def obtener(self, id_tipo: str) -> Optional[Dict[str, Any]]:
        from backend.novedades.infrastructure.adapters import guardar_novedad as db
        return db.obtener_tipo_novedad_por_id(id_tipo)

    def crear(self, nombre: str) -> Dict[str, Any]:
        from backend.novedades.infrastructure.adapters import guardar_novedad as db
        return db.crear_tipo_novedad(nombre)

    def actualizar(self, id_tipo: str, nombre: str) -> Dict[str, Any]:
        from backend.novedades.infrastructure.adapters import guardar_novedad as db
        return db.actualizar_tipo_novedad(id_tipo, nombre)

    def eliminar(self, id_tipo: str) -> Dict[str, Any]:
        from backend.novedades.infrastructure.adapters import guardar_novedad as db
        return db.eliminar_tipo_novedad(id_tipo)
