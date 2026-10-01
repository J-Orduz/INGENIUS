from dataclasses import dataclass

ESTADOS_VALIDOS = frozenset({"VIGENTE", "CANCELADO", "FINALIZADO", "SUSPENDIDO", "CRITICO", "PROCESO DE FINALIZACION"})

@dataclass(frozen=True)
class CodigoProyecto:
    value: str
