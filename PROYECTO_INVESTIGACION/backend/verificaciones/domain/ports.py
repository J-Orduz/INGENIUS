from typing import Dict, Optional, Protocol
from backend.verificaciones.domain.entities import Verificacion


class VerificacionRepository(Protocol):
    """Puerto de salida. Lo implementa infrastructure/adapters."""

    def registrar(self, verificacion: Verificacion) -> Verificacion: ...
    def obtener_ultima(self, fuente: str) -> Optional[Verificacion]: ...
    def obtener_resumen_revistas(self) -> Dict[str, Optional[Verificacion]]: ...
