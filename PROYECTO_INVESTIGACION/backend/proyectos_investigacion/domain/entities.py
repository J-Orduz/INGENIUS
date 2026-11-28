from dataclasses import dataclass
import re
from typing import Any, Dict, List, Optional
from backend.shared.domain.errors import ValidationError

ESTADOS_VALIDOS = frozenset({
    "VIGENTE", "CANCELADO", "FINALIZADO", "SUSPENDIDO", "CRITICO", "PROCESO DE FINALIZACION",
})
ESTADOS_INFORME = ("PRESENTADO", "NO SE HA PRESENTADO")
CAMPOS_INFORME_ACTUALIZABLES = {"nombre_informe", "fecha_solicitud", "estado"}

def _texto(valor: Any) -> str:
    return str(valor).strip()


def _parse_valor_total(valor: Any) -> float:
    """Acepta 50000000, 50000000.0, "50,000,000.00" o "$50,000,000.00"."""
    if isinstance(valor, str):
        t = valor.replace("$", "").replace("\xa0", " ").strip()
        t = re.sub(r"[^0-9,.\-]", "", t)
        if "," in t and "." in t:
            if t.rfind(",") > t.rfind("."):
                t = t.replace(".", "").replace(",", ".")
            else:
                t = t.replace(",", "")
        elif "," in t:
            partes = t.split(",")
            t = "".join(partes) if len(partes) > 1 and len(partes[-1]) == 3 else t.replace(",", ".")
        valor = t
    return float(valor)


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
    limpio = {
        "nombre_proyecto": _texto(nombre),
        "estado": estado,
        "codigo": _texto(codigo),
        "fecha_inicio": datos["fecha_inicio"],
        "fecha_finalizacion": datos["fecha_finalizacion"],
        "convocatoria": datos.get("convocatoria"),
        "fecha_aprob_cierre_comite": datos.get("fecha_aprob_cierre_comite"),
        "num_acta_cierre": datos.get("num_acta_cierre"),
        "investigador_principal_id": datos.get("investigador_principal_id"),
        "valor_total": datos.get("valor_total"),
        "resumen": datos.get("resumen"),
        "problema_investigacion": datos.get("problema_investigacion"),
        "pregunta_problema": datos.get("pregunta_problema"),
        "objetivo_general": datos.get("objetivo_general"),
        "tipo_proyecto_id": datos.get("tipo_proyecto_id"),
        "subtipo_proyecto_id": datos.get("subtipo_proyecto_id"),
        "tipo_proyecto": datos.get("tipo_proyecto"),
        "subtipo_proyecto": datos.get("subtipo_proyecto"),
    }
    if isinstance(limpio["valor_total"], str) and not limpio["valor_total"].strip():
        limpio["valor_total"] = None
    if limpio["valor_total"] is not None:
        try:
            limpio["valor_total"] = _parse_valor_total(limpio["valor_total"])
        except (TypeError, ValueError):
            raise ValidationError("El valor total del proyecto debe ser numerico")
        if limpio["valor_total"] < 0:
            raise ValidationError("El valor total del proyecto no puede ser negativo")
    return limpio


CAMPOS_ACTUALIZABLES = {
    "nombre_proyecto", "estado", "codigo", "fecha_inicio", "fecha_finalizacion",
    "convocatoria", "fecha_aprob_cierre_comite", "num_acta_cierre",
    "investigador_principal_id", "valor_total", "resumen", "problema_investigacion",
    "pregunta_problema", "objetivo_general", "tipo_proyecto_id", "subtipo_proyecto_id",
    "tipo_proyecto", "subtipo_proyecto",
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
    limpios = {k: v for k, v in limpios.items() if k in CAMPOS_ACTUALIZABLES}
    if not limpios:
        raise ValidationError("No se proporcionaron campos validos para actualizar")
    if isinstance(limpios.get("valor_total"), str) and not str(limpios["valor_total"]).strip():
        limpios["valor_total"] = None
    if limpios.get("valor_total") is not None:
        try:
            limpios["valor_total"] = _parse_valor_total(limpios["valor_total"])
        except (TypeError, ValueError):
            raise ValidationError("El valor total del proyecto debe ser numerico")
        if limpios["valor_total"] < 0:
            raise ValidationError("El valor total del proyecto no puede ser negativo")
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


def validar_nombres_asociados(nombres: Any, etiqueta: str) -> List[str]:
    """Lista de nombres libres (ODS / líneas): lista de textos no vacíos (vacía = desvincula)."""
    if not isinstance(nombres, list):
        raise ValidationError(f"La lista de {etiqueta}s debe ser una lista")
    limpios = []
    for i, nombre in enumerate(nombres):
        if not nombre or not _texto(nombre):
            raise ValidationError(f"El {etiqueta} en la posición {i + 1} está vacío")
        if len(_texto(nombre)) > 300:
            raise ValidationError(f"El {etiqueta} en la posición {i + 1} supera 300 caracteres")
        limpios.append(_texto(nombre))
    return limpios


def validar_financiadores(financiadores: Any) -> List[Dict[str, Any]]:
    if not isinstance(financiadores, list):
        raise ValidationError("La lista de financiadores debe ser una lista")
    limpios: List[Dict[str, Any]] = []
    for i, fin in enumerate(financiadores):
        if not isinstance(fin, dict):
            raise ValidationError(f"El financiador en la posición {i + 1} no es válido")
        nombre = fin.get("nombre_financiador") or fin.get("nombre")
        if not nombre or not _texto(nombre):
            raise ValidationError(f"El financiador en la posición {i + 1} no tiene nombre")
        if len(_texto(nombre)) > 400:
            raise ValidationError(f"El financiador en la posición {i + 1} supera 400 caracteres")
        item: Dict[str, Any] = {"nombre_financiador": _texto(nombre)}
        for campo in ("dinero", "especie", "monto_total"):
            valor = fin.get(campo)
            if valor is None or (isinstance(valor, str) and not _texto(valor)):
                item[campo] = None
                continue
            try:
                item[campo] = _parse_valor_total(valor)
            except (TypeError, ValueError):
                raise ValidationError(f"El campo '{campo}' del financiador en la posición {i + 1} debe ser numérico")
            if item[campo] < 0:
                raise ValidationError(f"El campo '{campo}' del financiador en la posición {i + 1} no puede ser negativo")
        limpios.append(item)
    return limpios


# Valores permitidos por el CHECK de IMPACTOS_PROYECTO_INVESTIGACION.tipo_plazo
PLAZOS_IMPACTO = ("Corto Plazo", "Mediano Plazo", "Largo Plazo")


def _normalizar_plazo(valor: Any) -> str:
    """'MEDIANO plazo' / 'Mediano  Plazo' -> 'Mediano Plazo'; '' si no coincide."""
    t = _texto(valor).lower()
    t = t.translate(str.maketrans("áéíóúüñ", "aeiouun"))
    k = re.sub(r"[^a-z0-9]+", "", t)
    for plazo in PLAZOS_IMPACTO:
        if re.sub(r"[^a-z0-9]+", "", plazo.lower()) == k:
            return plazo
    return ""


def validar_impactos(impactos: Any) -> List[Dict[str, Any]]:
    """Filas de la sección 13: {tipo_impacto, tipo_plazo, justificacion}.

    El tipo de plazo debe ser uno de los valores del CHECK de la BD
    (vacío = sin plazo definido, se guarda como NULL).
    """
    if not isinstance(impactos, list):
        raise ValidationError("La lista de impactos debe ser una lista")
    limpios: List[Dict[str, Any]] = []
    for i, imp in enumerate(impactos):
        if not isinstance(imp, dict):
            raise ValidationError(f"El impacto en la posición {i + 1} no es válido")
        tipo = imp.get("tipo_impacto") or imp.get("nombre_tipo_impacto")
        if not tipo or not _texto(tipo):
            raise ValidationError(f"El impacto en la posición {i + 1} no tiene tipo de impacto")
        if len(_texto(tipo)) > 300:
            raise ValidationError(f"El tipo de impacto en la posición {i + 1} supera 300 caracteres")
        plazo_raw = _texto(imp.get("tipo_plazo") or "")
        if plazo_raw:
            plazo = _normalizar_plazo(plazo_raw)
            if not plazo:
                opciones = ", ".join(PLAZOS_IMPACTO)
                raise ValidationError(
                    f"El tipo_plazo del impacto en la posición {i + 1} no es válido (use: {opciones})"
                )
        else:
            plazo = ""
        limpios.append({
            "tipo_impacto": _texto(tipo),
            "tipo_plazo": plazo,
            "justificacion": _texto(imp.get("justificacion") or ""),
        })
    return limpios


def validar_proyectos_curriculares(ids: Any) -> List[int]:
    if not isinstance(ids, list):
        raise ValidationError("La lista de proyectos curriculares debe ser una lista")
    limpios: List[int] = []
    for i, pid in enumerate(ids):
        try:
            limpios.append(int(pid))
        except (TypeError, ValueError):
            raise ValidationError(f"El proyecto curricular en la posición {i + 1} debe ser un ID numérico")
    return limpios


@dataclass(frozen=True)
class ProyectoInvestigacion:
    id_proyecto_investigacion: Optional[str]
    nombre_proyecto: str
    codigo: str
    estado: str = "VIGENTE"
    valor_total: Optional[float] = None
    resumen: Optional[str] = None
    problema_investigacion: Optional[str] = None
    pregunta_problema: Optional[str] = None
    objetivo_general: Optional[str] = None
    tipo_proyecto_id: Optional[str] = None
    subtipo_proyecto_id: Optional[str] = None
