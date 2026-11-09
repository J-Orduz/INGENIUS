"""Reglas de negocio de los filtros de estadísticas de proyectos."""

from typing import Any, Dict, Optional

from backend.estadisticas_proyectos.domain.constants import LIMITE_ANIO_MINIMO
from backend.shared.domain.errors import ValidationError


def _a_entero(valor: Any, nombre: str) -> Optional[int]:
    """Convierte un valor opcional a entero; vacío -> None."""
    if valor is None or (isinstance(valor, str) and not valor.strip()):
        return None
    try:
        return int(valor)
    except (TypeError, ValueError):
        raise ValidationError(f"{nombre} debe ser un número entero")


def validar_filtros(filtros: Any) -> Dict[str, Any]:
    """Normaliza y valida los filtros de consulta de estadísticas.

    Reglas:
    - El año específico y el rango de años (inicio/fin) son excluyentes.
    - Todo año tiene piso en LIMITE_ANIO_MINIMO (1980).
    - Si se envían año de inicio y de fin, el fin debe ser mayor que el inicio.
    - proyecto_curricular_id y grupo_id deben ser enteros positivos.
    - Solo se devuelven las claves con valor (el resto no filtra).
    """
    if filtros is None:
        filtros = {}
    if not isinstance(filtros, dict):
        raise ValidationError("Los filtros deben ser un objeto")

    anio_especifico = _a_entero(filtros.get("anio_especifico"), "El año específico")
    anio_inicio = _a_entero(filtros.get("anio_inicio"), "El año de inicio")
    anio_fin = _a_entero(filtros.get("anio_fin"), "El año de fin")

    for nombre, anio in (
        ("El año específico", anio_especifico),
        ("El año de inicio", anio_inicio),
        ("El año de fin", anio_fin),
    ):
        if anio is not None and anio < LIMITE_ANIO_MINIMO:
            raise ValidationError(f"{nombre} no puede ser menor a {LIMITE_ANIO_MINIMO}")

    if anio_especifico is not None and (anio_inicio is not None or anio_fin is not None):
        raise ValidationError(
            "El año específico no se puede combinar con el rango de años (año de inicio/fin)"
        )

    if anio_inicio is not None and anio_fin is not None and anio_fin <= anio_inicio:
        raise ValidationError("El año de fin debe ser mayor que el año de inicio")

    limpios: Dict[str, Any] = {}
    if anio_especifico is not None:
        limpios["anio_especifico"] = anio_especifico
    if anio_inicio is not None:
        limpios["anio_inicio"] = anio_inicio
    if anio_fin is not None:
        limpios["anio_fin"] = anio_fin

    for clave, nombre in (
        ("proyecto_curricular_id", "El proyecto curricular"),
        ("grupo_id", "El grupo de investigación"),
    ):
        valor = _a_entero(filtros.get(clave), nombre)
        if valor is not None:
            if valor <= 0:
                raise ValidationError(f"{nombre} debe ser un ID válido")
            limpios[clave] = valor

    return limpios
