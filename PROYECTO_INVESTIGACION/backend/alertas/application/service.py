"""Casos de uso de alertas: sincronización con proyectos e envío de correos."""

from datetime import date
from typing import Any, Dict, List, Optional
from backend.alertas.domain import entities
from backend.alertas.domain.ports import AlertaRepository, MailSender


class AlertaService:
    def __init__(self, repository: AlertaRepository, mail_sender: MailSender):
        self.repository = repository
        self.mail_sender = mail_sender

    # Sincronización (llamada desde el slice de proyectos de investigación)
    def sincronizar_proyecto(
        self,
        id_proyecto: str,
        fecha_finalizacion: Any,
        informes: Optional[List[Dict[str, Any]]],
    ) -> Dict[str, Any]:
        """Crea/actualiza/elimina las alertas del proyecto según sus fechas."""
        deseadas = entities.alertas_deseadas(fecha_finalizacion, informes, id_proyecto)
        return self.repository.sincronizar(id_proyecto, deseadas)

    # Consultas
    def listar(
        self,
        estado: Optional[str] = None,
        tipo_alerta: Optional[str] = None,
        dias: Optional[int] = None,
        enviadas_dias: Optional[int] = None,
        limite: Optional[int] = None,
    ) -> List[Dict[str, Any]]:
        return self.repository.listar(
            estado=estado,
            tipo_alerta=tipo_alerta,
            dias=dias,
            enviadas_dias=enviadas_dias,
            limite=limite,
        )

    # Verificador + envío
    def verificar_y_enviar(self, dias: int = entities.DIAS_VENTANA_PREDETERMINADO) -> Dict[str, Any]:
        """Revisa las alertas PENDIENTE a 'dias' o menos de su fecha y envía el correo.

        Si el envío falla, la alerta permanece PENDIENTE para reintentar en la
        siguiente corrida. Si el envío sale bien, se marca ENVIADA.
        """
        try:
            pendientes = self.repository.pendientes_por_vencer(dias)
        except Exception as error:
            return {"success": False, "error": str(error)}

        enviadas = 0
        fallidas = 0
        detalles: List[Dict[str, Any]] = []

        for alerta in pendientes:
            asunto, cuerpo = self._construir_correo(alerta)
            try:
                resultado_envio = self.mail_sender.enviar(asunto, cuerpo)
            except Exception as error:
                resultado_envio = {"success": False, "error": str(error)}

            exito = bool(resultado_envio.get("success"))
            if exito:
                try:
                    self.repository.marcar_enviada(alerta["id_alerta"])
                except Exception:
                    # No revienta: la alerta quedó enviada aunque falle el marcado.
                    pass
                enviadas += 1
            else:
                fallidas += 1

            detalles.append(
                {
                    "id_alerta": alerta.get("id_alerta"),
                    "nombre_alerta": alerta.get("nombre_alerta"),
                    "proyecto": alerta.get("nombre_proyecto"),
                    "fecha_programada": str(alerta.get("fecha_programada")),
                    "enviada": exito,
                    "error": None if exito else resultado_envio.get("error"),
                }
            )

        return {
            "success": True,
            "verificadas": len(pendientes),
            "enviadas": enviadas,
            "fallidas": fallidas,
            "ventana_dias": dias,
            "detalles": detalles,
        }

    def _construir_correo(self, alerta: Dict[str, Any]):
        """Arma asunto y cuerpo del correo para una alerta."""
        nombre_alerta = alerta.get("nombre_alerta") or "ALERTA"
        proyecto = alerta.get("nombre_proyecto") or "Proyecto de investigación"
        codigo = alerta.get("codigo") or ""
        fecha = str(alerta.get("fecha_programada") or "")

        dias_restantes = None
        try:
            from datetime import datetime as _dt

            fecha_obj = _dt.strptime(fecha[:10], "%Y-%m-%d").date()
            dias_restantes = (fecha_obj - date.today()).days
        except Exception:
            dias_restantes = None

        asunto = entities.acotar_asunto(f"Alerta {nombre_alerta} - {proyecto}")

        lineas = [
            "Estimado Equipo de trabajo de la UIFI,",
            "",
            "Espero se encuentren bien,"
            "",
            "A continuación se les notifica acerca de una alerta del sistema de productividad INGENIUS.",
            "",
            f"Alerta: {nombre_alerta}",
            f"Proyecto: {proyecto}",    
        ]
        if codigo:
            lineas.append(f"Código: {codigo}")
        lineas.append(f"Fecha programada: {fecha}")
        if dias_restantes is not None:
            if dias_restantes < 0:
                lineas.append(f"Estado: vencida hace {abs(dias_restantes)} día(s).")
            elif dias_restantes == 0:
                lineas.append("Estado: la fecha es hoy.")
            else:
                lineas.append(f"Faltan {dias_restantes} día(s) para la fecha programada.")
        lineas.extend(
            [
                "",
                "Cordialmente, el quipo de desarrollo de INGENIUS.",
                "",
                "Este es un correo automático; por favor no responda a este mensaje.",
            ]
        )
        return asunto, "\n".join(lineas)
