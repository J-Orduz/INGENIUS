import os
from dataclasses import dataclass
from datetime import date
from typing import Dict, Optional

from backend.shared.domain.errors import ValidationError

FUENTE_REVISTAS_NACIONALES = "revistas_nacionales"
FUENTE_REVISTAS_HOMOLOGADAS = "revistas_homologadas"
LONGITUD_MAXIMA_NOMBRE = 200

FUENTES_VERIFICACION = {
    FUENTE_REVISTAS_NACIONALES: {
        "etiqueta": "Revistas nacionales",
        "extension": ".csv",
    },
    FUENTE_REVISTAS_HOMOLOGADAS: {
        "etiqueta": "Revistas homologadas",
        "extension": ".pdf",
    },
}


@dataclass(frozen=True)
class Verificacion:
    """Último archivo válido registrado para una fuente.
    La tabla `VERIFICACIONES` no tiene columna de fuente. La fuente se deriva
    de la extensión del archivo: `.csv` para nacionales y `.pdf` para
    homologadas. Esa correspondencia vive aquí, en el dominio, para que el
    resto del sistema no la duplique.
    """

    fuente: str
    nombre_archivo: str
    id_verificacion: Optional[int] = None
    fecha_verificacion: Optional[date] = None

    def __post_init__(self) -> None:
        if self.fuente not in FUENTES_VERIFICACION:
            raise ValidationError(
                f"Fuente de verificación inválida: {self.fuente}. "
                f"Fuentes válidas: {', '.join(sorted(FUENTES_VERIFICACION))}"
            )
        nombre = str(self.nombre_archivo or "").strip()
        if not nombre:
            raise ValidationError("El nombre del archivo es obligatorio")
        if len(nombre) > LONGITUD_MAXIMA_NOMBRE:
            raise ValidationError(
                "El nombre del archivo supera los 200 caracteres "
                "permitidos por la tabla VERIFICACIONES"
            )
        if "/" in nombre or "\\" in nombre or ".." in nombre:
            raise ValidationError(
                "El nombre del archivo debe ser el nombre base, sin rutas"
            )
        extension_esperada = FUENTES_VERIFICACION[self.fuente]["extension"]
        extension = os.path.splitext(nombre)[1].lower()
        if extension != extension_esperada:
            raise ValidationError(
                f"La fuente {self.fuente} requiere un archivo {extension_esperada}. "
                f"Recibido: {nombre}"
            )
        object.__setattr__(self, "nombre_archivo", nombre)

    def to_dict(self) -> Dict[str, Optional[str]]:
        return {
            "id_verificacion": self.id_verificacion,
            "fuente": self.fuente,
            "etiqueta": FUENTES_VERIFICACION[self.fuente]["etiqueta"],
            "nombre_archivo": self.nombre_archivo,
            "fecha_verificacion": (
                self.fecha_verificacion.isoformat()
                if self.fecha_verificacion is not None
                else None
            ),
        }
