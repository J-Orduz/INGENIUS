from dataclasses import dataclass
from typing import Optional
from backend.shared.domain.errors import ValidationError

@dataclass(frozen=True)
class Semillero:
    id_semillero: Optional[str]
    nombre_semillero: str
    grupo_id: Optional[int] = None

    def __post_init__(self) -> None:
        NombreSemillero.validar(self.nombre_semillero)


class NombreSemillero:
    @classmethod
    def validar(cls, valor: str | None) -> str:
        if valor is None:
            raise ValidationError("El nombre del semillero es obligatorio")
        limpio = str(valor).strip()
        if not limpio:
            raise ValidationError("El nombre del semillero no puede estar vacio")
        if len(limpio) > 500:
            raise ValidationError("El nombre del semillero no puede superar 500 caracteres")
        return limpio
