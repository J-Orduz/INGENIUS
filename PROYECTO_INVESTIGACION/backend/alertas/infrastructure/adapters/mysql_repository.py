"""Adaptador de persistencia del slice alertas (delega en guardar_alertas)."""

from typing import Any, Dict, List, Optional
from backend.alertas.infrastructure.adapters import guardar_alertas


class MySQLAlertaRepository:
    def sincronizar(self, id_proyecto: str, deseadas: List[Dict[str, Any]]) -> Dict[str, Any]:
        return guardar_alertas.sincronizar(id_proyecto, deseadas)

    def listar(
        self,
        estado: Optional[str] = None,
        tipo_alerta: Optional[str] = None,
        dias: Optional[int] = None,
        enviadas_dias: Optional[int] = None,
        limite: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        return guardar_alertas.listar(estado, tipo_alerta, dias, enviadas_dias, limite)

    def pendientes_por_vencer(self, dias: int) -> List[Dict[str, Any]]:
        return guardar_alertas.pendientes_por_vencer(dias)

    def marcar_enviada(self, id_alerta: str) -> Dict[str, Any]:
        return guardar_alertas.marcar_enviada(id_alerta)
