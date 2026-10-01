from dataclasses import dataclass
from backend.shared.domain.errors import ValidationError

@dataclass(frozen=True)
class NombreCatalogo:
    value: str
    campo: str = "nombre"
    maximo: int = 200

    def __post_init__(self) -> None:
        if self.value is None:
            raise ValidationError(f"El {self.campo} es obligatorio")
        limpio = str(self.value).strip()
        if not limpio:
            raise ValidationError(f"El {self.campo} no puede estar vacio")
        if len(limpio) > self.maximo:
            raise ValidationError(f"El {self.campo} no puede superar {self.maximo} caracteres")
        object.__setattr__(self, "value", limpio)
