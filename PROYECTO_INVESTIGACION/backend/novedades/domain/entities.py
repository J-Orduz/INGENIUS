from dataclasses import dataclass
from typing import Any, Dict, Optional
from backend.shared.domain.errors import ValidationError

@dataclass(frozen=True)
class Novedad:
    proyecto_investigacion_id: str
    tipo_novedad_id: str
    motivo: Optional[str] = None
    descripcion: Optional[str] = None

    def __post_init__(self) -> None:
        if not self.proyecto_investigacion_id:
            raise ValidationError("El proyecto de investigacion es obligatorio")
        if not self.tipo_novedad_id:
            raise ValidationError("El tipo de novedad es obligatorio")


CAMPOS_ACTUALIZABLES = {
    "motivo", "descripcion", "tipo_novedad_id", "fecha_aprob_consejo",
    "num_acta_consejo", "fecha_aprob_comite", "num_acta_comite",
}


def filtrar_campos(datos: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in (datos or {}).items() if k in CAMPOS_ACTUALIZABLES}
