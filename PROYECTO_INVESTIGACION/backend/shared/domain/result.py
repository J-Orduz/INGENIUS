from dataclasses import dataclass
from typing import Generic, Optional, TypeVar

T = TypeVar("T")

@dataclass(frozen=True)
class Result(Generic[T]):
    success: bool
    data: Optional[T] = None
    error: Optional[str] = None

    @classmethod
    def ok(cls, data: Optional[T] = None) -> "Result[T]":
        return cls(success=True, data=data)

    @classmethod
    def fail(cls, error: str) -> "Result[T]":
        return cls(success=False, error=error)

    def to_legacy(self) -> dict:
        """Contrato histórico {'success', 'data'|'error', ...} sin cambiar comportamiento."""
        if self.success:
            return {"success": True, "data": self.data}
        return {"success": False, "error": self.error}
