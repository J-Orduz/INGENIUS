from dataclasses import dataclass
from typing import Optional
from backend.shared.domain.errors import ValidationError

def _validar_nombre(valor: str | None, campo: str, maximo: int) -> str:
    if valor is None:
        raise ValidationError(f"El nombre del {campo} es obligatorio")
    limpio = str(valor).strip()
    if not limpio:
        raise ValidationError(f"El nombre del {campo} no puede estar vacio")
    if len(limpio) > maximo:
        raise ValidationError(f"El nombre del {campo} no puede superar {maximo} caracteres")
    return limpio


@dataclass(frozen=True)
class Investigador:
    id_investigador: Optional[str]
    nombre: str
    link_cvlac: Optional[str] = None
    link_google_scholar: Optional[str] = None
    link_orcid: Optional[str] = None

    def __post_init__(self) -> None:
        _validar_nombre(self.nombre, "investigador", 300)


@dataclass(frozen=True)
class Estudiante:
    id_estudiante: Optional[str]
    nombre_estudiante: str

    def __post_init__(self) -> None:
        _validar_nombre(self.nombre_estudiante, "estudiante", 300)
