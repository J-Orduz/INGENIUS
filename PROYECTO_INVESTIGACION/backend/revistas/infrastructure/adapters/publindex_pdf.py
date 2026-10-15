"""Adaptador de entrada: listados PDF de revistas homologadas (Publindex).
https://scienti.minciencias.gov.co/publindex/#/revistasPublindex/historico"""

import os
import re
from datetime import date
from typing import Dict, List, Optional, Tuple

from backend.revistas.domain.entities import (
    CLASIFICACIONES,
    RegistroVigencia,
    RevistaHomologadaRegistro,
    ResultadoParseo,
)
from backend.shared.domain.value_objects import ISSN

PATRON_FILA = re.compile(r"^\d+$")
PATRON_CATEGORIA_PDF = re.compile(r"^(A[1-3]|B|C)$")
PATRON_ISSN = re.compile(r"^\d{4}-\d{3}[\dX]$")

MESES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6,
    "julio": 7, "agosto": 8, "septiembre": 9, "setiembre": 9, "octubre": 10,
    "noviembre": 11, "diciembre": 12,
}

TIPO_UNO_POR_DEFECTO = "1"
PDF_TIPO_UNO = "Listado Revistas Extranjeras Homologadas Vigencia 2018.pdf"


def _ultimo_dia(anio: int, mes: int) -> date:
    """Último día del mes (la vigencia del PDF llega a granularidad de mes)."""
    import calendar

    return date(anio, mes, calendar.monthrange(anio, mes)[1])


class PublindexPDFParser:
    """Traduce los PDF de homologadas a registros de dominio."""

    def parse(
        self,
        ruta: str,
        tipo: Optional[str] = None,
        nombre_original: Optional[str] = None,
    ) -> ResultadoParseo:
        import pdfplumber

        if tipo is None:
            # La API guarda la subida en un archivo temporal. El nombre original
            # conserva la pista del layout y debe usarse para esa detección.
            nombre_archivo = os.path.basename(nombre_original or str(ruta)).strip()
            tipo = TIPO_UNO_POR_DEFECTO if nombre_archivo == PDF_TIPO_UNO else "2"

        resultado = ResultadoParseo()
        filas: List[List[Optional[str]]] = []
        with pdfplumber.open(ruta) as pdf:
            for pagina in pdf.pages:
                for tabla in pagina.extract_tables():
                    filas.extend(tabla)

        registros: Dict[str, RevistaHomologadaRegistro] = {}
        for fila in filas:
            if not self._es_registro(fila):
                continue
            resultado.filas_leidas += 1
            registro = self._fila_a_registro(fila, tipo, resultado)
            if registro is None:
                continue
            resultado.filas_validas += 1
            clave = registro.clave()
            previo = registros.get(clave)
            registros[clave] = self._fusionar(previo, registro, resultado)

        resultado.registros = list(registros.values())
        return resultado

    # Layout
    @staticmethod
    def _es_registro(fila) -> bool:
        if not fila or fila[0] is None:
            return False
        return bool(PATRON_FILA.match(str(fila[0]).strip()))

    @staticmethod
    def _separar_categoria(nombre: str, categoria: str) -> Tuple[str, str]:
        """Recupera el fragmento del nombre que pdfplumber deja en la celda CATEGORIA.

        En el listado 2018 aparecen celdas como `"C Berlin"`: la letra inicial
        es la clasificación y el resto pertenece al nombre de la revista. Sin
        esta separación, la fila completa se descartaba como inválida.
        """
        texto = str(categoria).strip()
        coincidencia = re.match(r"^(A[1-3]|B|C)\b\s*(.*)$", texto, re.DOTALL)
        if not coincidencia:
            return nombre, texto
        resto = re.sub(r"\s+", " ", coincidencia.group(2)).strip()
        if resto:
            nombre = re.sub(r"\s+", " ", f"{nombre} {resto}").strip()
        return nombre, coincidencia.group(1)

    def _fila_a_registro(self, fila, tipo: str, resultado: ResultadoParseo):
        if str(tipo) == "1":
            nombre, issns, categoria, vigencia = self._layout_tipo_uno(fila)
        else:
            nombre, issns, categoria, vigencia = self._layout_tipo_dos(fila)
        nombre, categoria = self._separar_categoria(nombre, categoria)

        if not nombre:
            resultado.descartar("nombre vacio")
            return None

        categoria = categoria.strip()
        if not PATRON_CATEGORIA_PDF.match(categoria):
            resultado.descartar(f"categoria invalida: {categoria or 'vacia'}")
            return None
        if categoria not in CLASIFICACIONES:
            # A3 existe en el PDF pero no en el enum de MySQL.
            resultado.descartar(f"categoria no soportada por la BD: {categoria}")
            return None

        registro_vigencia = self._parsear_vigencia(vigencia, categoria)
        if registro_vigencia is None or not registro_vigencia.valido():
            resultado.descartar(f"vigencia invalida: {vigencia.strip()!r}")
            return None

        issns_normalizados = self._parsear_issns(issns)
        if not issns_normalizados:
            resultado.descartar("issn invalido o ausente")
            return None

        return RevistaHomologadaRegistro(
            nombre=nombre,
            issns=tuple((valor, None) for valor in issns_normalizados),
            vigencias=(registro_vigencia,),
        )

    @staticmethod
    def _layout_tipo_uno(fila) -> Tuple[str, str, str, str]:
        """El listado 2018 corta la fila en varias líneas y el nombre de la
        revista se reparte entre las columnas."""
        nombre = str(fila[1])
        issn = str(fila[2])
        categoria = str(fila[3])
        vigencia = str(fila[4])

        if "\n" in issn:
            partes = issn.split("\n")
            issn = partes[0]
            if issn.endswith(";"):
                issn += partes[1]
            else:
                nombre = f"{nombre} {partes[1]}".strip()
        if "\n" in categoria:
            partes = categoria.split("\n")
            categoria = partes[0]
            nombre = f"{nombre} {partes[1]}".strip()
        if "\n" in vigencia:
            partes = vigencia.split("\n")
            vigencia = partes[0]
            nombre = f"{nombre} {partes[1]}".strip()

        return (
            nombre.replace("\n", " ").strip(),
            issn.replace("\n", "").strip().upper(),
            categoria,
            vigencia,
        )

    @staticmethod
    def _layout_tipo_dos(fila) -> Tuple[str, str, str, str]:
        return (
            str(fila[1]).replace("\n", " ").strip(),
            str(fila[2]).replace("\n", "").strip().upper(),
            str(fila[3]),
            str(fila[4]),
        )

    # Validaciones
    @staticmethod
    def _parsear_issns(issn_texto: str) -> List[str]:
        """El PDF concatena varios ISSN separados por ';'."""
        encontrados: List[str] = []
        for parte in str(issn_texto).split(";"):
            parte = parte.strip().upper()
            if not parte:
                continue
            if PATRON_ISSN.match(parte):
                vo = ISSN.intentar(parte)
                if vo:
                    encontrados.append(vo.normalizado())
                continue
            # Formato interno sin guion.
            vo = ISSN.intentar(parte)
            if vo:
                encontrados.append(vo.normalizado())
        # Sin duplicados y en orden estable.
        return list(dict.fromkeys(encontrados))

    @staticmethod
    def _parsear_vigencia(vigencia: str, categoria: str) -> Optional[RegistroVigencia]:
        if not vigencia or not isinstance(vigencia, str):
            return None
        texto = re.sub(r"[–—−]", "-", vigencia.strip())
        texto = re.sub(r"\s+", " ", texto)
        partes = [p.strip() for p in re.split(r"\s*-\s*", texto) if p.strip()]
        if not partes or len(partes) > 2:
            return None

        def _mes_anio(parte: str) -> Tuple[Optional[int], Optional[int]]:
            solo_anio = re.match(r"^(\d{4})$", parte)
            if solo_anio:
                return None, int(solo_anio.group(1))
            con_mes = re.match(
                r"^([A-Za-zÁÉÍÓÚáéíóúÑñ]+)\s*(\d{4})?$", parte
            )
            if not con_mes:
                return None, None
            mes = MESES.get(con_mes.group(1).lower())
            anio = int(con_mes.group(2)) if con_mes.group(2) else None
            return mes, anio

        if len(partes) == 1:
            mes, anio = _mes_anio(partes[0])
            if anio is None:
                return None
            if mes is None:
                return RegistroVigencia(
                    date(anio, 1, 1), _ultimo_dia(anio, 12), categoria
                )
            return RegistroVigencia(
                date(anio, mes, 1), _ultimo_dia(anio, mes), categoria
            )

        inicio_mes, inicio_anio = _mes_anio(partes[0])
        fin_mes, fin_anio = _mes_anio(partes[1])
        if inicio_anio is None and fin_anio is None:
            return None
        if inicio_anio is None:
            inicio_anio = fin_anio
        if fin_anio is None:
            fin_anio = inicio_anio
        fecha_inicio = date(inicio_anio, inicio_mes or 1, 1)
        fecha_fin = _ultimo_dia(fin_anio, fin_mes or 12)
        if fecha_fin < fecha_inicio:
            fecha_inicio, fecha_fin = fecha_fin, fecha_inicio
        return RegistroVigencia(fecha_inicio, fecha_fin, categoria)

    # Deduplicación dentro del lote
    @staticmethod
    def _fusionar(
        previo: Optional[RevistaHomologadaRegistro],
        nuevo: RevistaHomologadaRegistro,
        resultado: Optional[ResultadoParseo] = None,
    ) -> RevistaHomologadaRegistro:
        if previo is None:
            return nuevo
        issns: Dict[str, Optional[str]] = dict(previo.issns)
        for issn, tipo in nuevo.issns:
            issns.setdefault(issn, tipo)
        vigencias = list(previo.vigencias)
        for vigencia in nuevo.vigencias:
            if vigencia in vigencias:
                continue
            # El listado puede repetir el mismo periodo con categorias
            # distintas (p. ej. A2 y C para 2018). Se conserva la primera y
            # se reporta el conflicto en lugar de duplicar la vigencia.
            solapado = next(
                (
                    otra
                    for otra in vigencias
                    if otra.fecha_inicial == vigencia.fecha_inicial
                    and otra.fecha_final == vigencia.fecha_final
                ),
                None,
            )
            if solapado is not None:
                if (
                    resultado is not None
                    and solapado.clasificacion != vigencia.clasificacion
                ):
                    resultado.conflictos.append({
                        "revista": previo.nombre,
                        "fecha_inicial": str(solapado.fecha_inicial),
                        "fecha_final": str(solapado.fecha_final),
                        "categorias": [solapado.clasificacion, vigencia.clasificacion],
                    })
                continue
            vigencias.append(vigencia)
        return RevistaHomologadaRegistro(
            nombre=previo.nombre,
            issns=tuple(sorted(issns.items())),
            vigencias=tuple(vigencias),
        )