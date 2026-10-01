from dataclasses import dataclass
from typing import Optional
from backend.shared.domain.errors import ValidationError

@dataclass(frozen=True)
class ProyectoCurricular:
    id_proyecto: Optional[int]
    nombre_proyecto: str
    imagen: Optional[str] = None

    def __post_init__(self) -> None:
        NombreProyecto.validar(self.nombre_proyecto)


class NombreProyecto:
    MAX = 255

    @classmethod
    def validar(cls, valor: str | None) -> str:
        if valor is None:
            raise ValidationError("El nombre del proyecto curricular es obligatorio")
        limpio = str(valor).strip()
        if not limpio:
            raise ValidationError("El nombre del proyecto curricular no puede estar vacio")
        if len(limpio) > cls.MAX:
            raise ValidationError("El nombre del proyecto curricular no puede superar 255 caracteres")
        return limpio
