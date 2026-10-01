import re
from dataclasses import dataclass
from backend.shared.domain.errors import ValidationError

@dataclass(frozen=True)
class ISSN:
    """Value Object puro. Sin imports de infraestructura."""

    value: str

    def __post_init__(self) -> None:
        normalizado = self.normalizado()
        if normalizado is None:
            raise ValidationError(f"ISSN inválido: debe tener 8 caracteres. Recibido: {self.value}")

    def normalizado(self) -> str | None:
        if not self.value:
            return None
        limpio = re.sub(r"[-\s]", "", str(self.value).strip()).upper()
        if len(limpio) == 8 and re.match(r"^\d{7}[\dX]$", limpio):
            return limpio
        if len(limpio) == 9 and re.match(r"^\d{4}[\dX]{5}$", limpio):
            return limpio[:4] + limpio[5:]
        return None
