class DomainError(Exception):
    """Error de una regla de negocio, independiente de HTTP."""


class NotFoundError(DomainError):
    """La entidad solicitada no existe."""


class ValidationError(DomainError):
    """Un valor de dominio o un input de caso de uso es inválido."""
