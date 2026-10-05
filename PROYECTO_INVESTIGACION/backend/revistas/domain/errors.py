from typing import Optional
from backend.shared.domain.errors import DomainError


class RevistaInvalidaError(DomainError):
    """Una fila del archivo fuente no cumple las reglas mínimas del catálogo."""


class ArchivoNoSoportadoError(DomainError):
    """La extensión del archivo subido no corresponde a un parser del slice."""


class RegistroInvalidoError(DomainError):
    """Ninguna fila del archivo fuente superó las validaciones."""


def exigir(condicion: bool, mensaje: str, error: type = RevistaInvalidaError) -> None:
    if not condicion:
        raise error(mensaje)


def texto(valor) -> Optional[str]:
    """Normaliza un valor de celda a texto limpio o None."""
    if valor is None:
        return None
    if isinstance(valor, float) and valor != valor:  # NaN
        return None
    limpio = str(valor).strip()
    return limpio or None