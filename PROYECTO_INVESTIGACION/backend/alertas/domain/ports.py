from typing import Any, Dict, List, Optional, Protocol


class AlertaRepository(Protocol):
    """Persistencia de la tabla ALERTAS."""

    def sincronizar(
        self, id_proyecto: str, deseadas: List[Dict[str, Any]]
    ) -> Dict[str, Any]: ...
    def listar(
        self,
        estado: Optional[str] = None,
        tipo_alerta: Optional[str] = None,
        dias: Optional[int] = None,
        enviadas_dias: Optional[int] = None,
        limite: Optional[int] = None,
    ) -> List[Dict[str, Any]]: ...
    def pendientes_por_vencer(self, dias: int) -> List[Dict[str, Any]]: ...
    def marcar_enviada(self, id_alerta: str) -> Dict[str, Any]: ...


class MailSender(Protocol):
    """Puerto de salida para el envío de correos (API de Brevo en infraestructura)."""

    def enviar(self, asunto: str, cuerpo: str) -> Dict[str, Any]: ...
