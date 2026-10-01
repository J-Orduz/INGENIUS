from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from backend.shared.domain.errors import ValidationError

ESTADOS_VALIDOS = frozenset({
    "VIGENTE", "CANCELADO", "FINALIZADO", "SUSPENDIDO", "CRITICO", "PROCESO DE FINALIZACION",
})
ESTADOS_INFORME = ("PRESENTADO", "NO SE HA PRESENTADO")
CAMPOS_INFORME_ACTUALIZABLES = {"nombre_informe", "fecha_solicitud", "estado"}

def _texto(valor: Any) -> str:
    return str(valor).strip()


def validar_creacion(datos: Dict[str, Any]) -> Dict[str, Any]:
    nombre = datos.get("nombre_proyecto")
    if not nombre or not _texto(nombre):
        raise ValidationError("El nombre del proyecto de investigacion es obligatorio")
    if len(_texto(nombre)) > 700:
        raise ValidationError("El nombre del proyecto no puede superar 700 caracteres")
    codigo = datos.get("codigo")
    if not codigo or not _texto(codigo):
        raise ValidationError("El codigo del proyecto es obligatorio")
    if len(_texto(codigo)) > 20:
        raise ValidationError("El codigo no puede superar 20 caracteres")
    if not datos.get("fecha_inicio"):
        raise ValidationError("La fecha de inicio es obligatoria")
    if not datos.get("fecha_finalizacion"):
        raise ValidationError("La fecha de finalizacion es obligatoria")
    estado = datos.get("estado", "VIGENTE")
    if estado not in ESTADOS_VALIDOS:
        raise ValidationError(
            f"Estado no valido. Valores permitidos: {', '.join(sorted(ESTADOS_VALIDOS))}"
        )
    return {
        "nombre_proyecto": _texto(nombre),
        "estado": estado,
        "codigo": _texto(codigo),
        "fecha_inicio": datos["fecha_inicio"],
        "fecha_finalizacion": datos["fecha_finalizacion"],
        "convocatoria": datos.get("convocatoria"),
        "fecha_aprob_cierre_comite": datos.get("fecha_aprob_cierre_comite"),
        "num_acta_cierre": datos.get("num_acta_cierre"),
        "investigador_principal_id": datos.get("investigador_principal_id"),
    }


def validar_actualizacion(datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos:
        raise ValidationError("No se proporcionaron campos para actualizar")
    limpios = dict(datos)
    if "nombre_proyecto" in limpios:
        if not limpios["nombre_proyecto"] or not _texto(limpios["nombre_proyecto"]):
            raise ValidationError("El nombre del proyecto no puede estar vacio")
        if len(_texto(limpios["nombre_proyecto"])) > 700:
            raise ValidationError("El nombre del proyecto no puede superar 700 caracteres")
        limpios["nombre_proyecto"] = _texto(limpios["nombre_proyecto"])
    if "codigo" in limpios:
        if not limpios["codigo"] or not _texto(limpios["codigo"]):
            raise ValidationError("El codigo no puede estar vacio")
        if len(_texto(limpios["codigo"])) > 20:
            raise ValidationError("El codigo no puede superar 20 caracteres")
        limpios["codigo"] = _texto(limpios["codigo"])
    if "estado" in limpios and limpios["estado"]:
        if limpios["estado"] not in ESTADOS_VALIDOS:
            raise ValidationError(
                f"Estado no valido. Valores permitidos: {', '.join(sorted(ESTADOS_VALIDOS))}"
            )
    return limpios


def validar_informe(datos: Dict[str, Any]) -> Dict[str, Any]:
    if not datos:
        raise ValidationError("No se proporcionaron campos para actualizar")
    if "estado" in datos and datos["estado"] is not None:
        if datos["estado"] not in ESTADOS_INFORME:
            raise ValidationError("Estado no valido. Use: PRESENTADO o NO SE HA PRESENTADO")
    filtrados = {k: v for k, v in datos.items() if k in CAMPOS_INFORME_ACTUALIZABLES}
    if not filtrados:
        raise ValidationError("No se proporcionaron campos validos para actualizar")
    return filtrados


def validar_productos_esperados(productos: List[Dict[str, Any]]) -> None:
    for i, prod in enumerate(productos or []):
        if not prod.get("tipo_producto_id"):
            raise ValidationError(
                f"El producto esperado en la posicion {i + 1} no tiene tipo_producto_id"
            )
        if prod.get("cantidad") is None or int(prod.get("cantidad", 0)) < 0:
            raise ValidationError(
                f"El producto esperado en la posicion {i + 1} tiene cantidad invalida"
            )


def validar_productos_entregados(productos: List[Dict[str, Any]]) -> None:
    for i, prod in enumerate(productos or []):
        if not prod.get("tipo_producto_id"):
            raise ValidationError(
                f"El producto entregado en la posicion {i + 1} no tiene tipo_producto_id"
            )
        if not prod.get("nombre_producto") or not str(prod.get("nombre_producto", "")).strip():
            raise ValidationError(
                f"El producto entregado en la posicion {i + 1} no tiene nombre"
            )


@dataclass(frozen=True)
class ProyectoInvestigacion:
    id_proyecto_investigacion: Optional[str]
    nombre_proyecto: str
    codigo: str
    estado: str = "VIGENTE"
