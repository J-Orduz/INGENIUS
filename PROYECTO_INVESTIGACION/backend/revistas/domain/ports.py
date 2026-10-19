from typing import Protocol

class RegistradorVersionesRevistas(Protocol):
    """Puerto de salida para registrar el archivo fuente de cada sincronización.
    Lo implementa `infrastructure/adapters` del slice `verificaciones`. Se declara aquí porque 
    el caso de uso de sincronización lo necesita, pero el adaptador concreto se inyecta en `bootstrap/controlador.py`."""

    def registrar_version_nacional(self, nombre_archivo: str) -> dict: ...
    def registrar_version_homologada(self, nombre_archivo: str) -> dict: ...
