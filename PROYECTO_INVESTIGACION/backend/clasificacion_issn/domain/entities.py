from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Revista:
    nombre: str
    tipo: str  # 'Nacional' | 'Internacional'
    clasificacion: str
    revista_id: Optional[int] = None
    anio_vigencia: Optional[int] = None
    fecha_vigencia: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "nombre": self.nombre,
            "tipo": self.tipo,
            "revista_id": self.revista_id,
            "clasificacion": self.clasificacion,
            "anio_vigencia": self.anio_vigencia,
            "fecha_vigencia": self.fecha_vigencia,
        }
