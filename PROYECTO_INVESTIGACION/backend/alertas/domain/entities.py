"""Reglas de negocio del módulo de alertas (fechas de finalización de proyectose informes parciales)."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Any, Dict, List, Optional
from backend.shared.domain.errors import ValidationError

TIPO_FINALIZACION = "FINALIZACION_PROYECTO"
TIPO_INFORME = "SOLICITUD_INFORME"
TIPOS_VALIDOS = (TIPO_FINALIZACION, TIPO_INFORME)

ESTADO_PENDIENTE = "PENDIENTE"
ESTADO_ENVIADA = "ENVIADA"
ESTADOS_VALIDOS = (ESTADO_PENDIENTE, ESTADO_ENVIADA)

# Nombre fijo de la alerta de finalización (los informes usan su propio nombre).
NOMBRE_ALERTA_FINALIZACION = "FINALIZACION PROYECTO"

# Ventana por defecto (en días) que usa el verificador para enviar alertas.
DIAS_VENTANA_PREDETERMINADO = 30

# Límite máximo de caracteres del asunto del correo. El nombre del proyecto
# puede llegar a 700 caracteres y rompería el límite de la API de correo.
LIMITE_ASUNTO = 250


def acotar_asunto(asunto: str) -> str:
    """Limita el asunto a LIMITE_ASUNTO caracteres, cortando por palabra
    completa y agregando '…' cuando se trunca."""
    texto = str(asunto or "")
    if len(texto) <= LIMITE_ASUNTO:
        return texto
    limite = LIMITE_ASUNTO - 1  # deja lugar para el '…'
    cortado = texto[:limite]
    # Corta en el último espacio para no partir una palabra a la mitad.
    espacio = cortado.rfind(" ")
    if espacio > 0:
        cortado = cortado[:espacio]
    return cortado.rstrip() + "…"


def normalizar_fecha_ymd(fecha: Any) -> Optional[str]:
    """Normaliza una fecha a 'AAAA-MM-DD' (acepta date, datetime o texto)."""
    if fecha is None:
        return None
    if isinstance(fecha, datetime):
        return fecha.strftime("%Y-%m-%d")
    if isinstance(fecha, date):
        return fecha.strftime("%Y-%m-%d")
    texto = str(fecha).strip().split(" ")[0].replace("/", "-")
    return texto or None


@dataclass(frozen=True)
class Alerta:
    """Representación mínima de una alerta (la persistencia usa dicts)."""

    tipo_alerta: str
    nombre_alerta: str
    fecha_programada: str
    estado: str = ESTADO_PENDIENTE
    proyecto_investigacion_id: Optional[str] = None
    id_alerta: Optional[str] = None

    def __post_init__(self) -> None:
        if self.tipo_alerta not in TIPOS_VALIDOS:
            raise ValidationError(
                f"Tipo de alerta no valido. Valores permitidos: {', '.join(TIPOS_VALIDOS)}"
            )
        if self.estado not in ESTADOS_VALIDOS:
            raise ValidationError(
                f"Estado de alerta no valido. Valores permitidos: {', '.join(ESTADOS_VALIDOS)}"
            )
        if not self.nombre_alerta or not str(self.nombre_alerta).strip():
            raise ValidationError("El nombre de la alerta es obligatorio")
        if not self.fecha_programada:
            raise ValidationError("La fecha programada de la alerta es obligatoria")


def alertas_deseadas(
    fecha_finalizacion: Any,
    informes: Optional[List[Dict[str, Any]]],
    id_proyecto: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Construye la lista de alertas que deben existir para un proyecto.

    - Una alerta de FINALIZACION_PROYECTO en la fecha de finalización.
    - Una alerta de SOLICITUD_INFORME por cada informe parcial (fecha de solicitud).

    Devuelve dicts con las claves que espera la persistencia:
    tipo_alerta, nombre_alerta, fecha_programada, proyecto_investigacion_id.
    """
    deseadas: List[Dict[str, Any]] = []

    fecha_fin = normalizar_fecha_ymd(fecha_finalizacion)
    if fecha_fin:
        deseadas.append(
            {
                "tipo_alerta": TIPO_FINALIZACION,
                "nombre_alerta": NOMBRE_ALERTA_FINALIZACION,
                "fecha_programada": fecha_fin,
                "proyecto_investigacion_id": id_proyecto,
            }
        )

    for informe in informes or []:
        nombre = str(informe.get("nombre_informe") or "").strip()
        fecha = normalizar_fecha_ymd(informe.get("fecha_solicitud"))
        if not nombre or not fecha:
            continue
        deseadas.append(
            {
                "tipo_alerta": TIPO_INFORME,
                "nombre_alerta": nombre,
                "fecha_programada": fecha,
                "proyecto_investigacion_id": id_proyecto,
            }
        )

    return deseadas
