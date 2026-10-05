"""Adaptador de entrada: Índice Nacional de Revistas (CSV descargado del sitio 
https://www.datos.gov.co/Ciencia-Tecnolog-a-e-Innovaci-n/Revistas-Indexadas-ndice-Nacional-Publindex/mwmn-inyg/about_data)."""

from typing import Dict, List, Tuple

from backend.revistas.domain.entities import (
    CLASIFICACIONES,
    TIPOS_ISSN,
    RevistaNacionalRegistro,
    ResultadoParseo,
)
from backend.shared.domain.value_objects import ISSN

COLUMNAS = {
    "TXT_ISSN_P": "P",
    "TXT_ISSN_E": "E",
    "TXT_ISSN_L": "L",
}
COLUMNA_NOMBRE = "NME_REVISTA_IN"
COLUMNA_ANIO = "NRO_ANO"
COLUMNA_CATEGORIA = "ID_CLAS_REV"

ANIO_MINIMO = 1800
ANIO_MAXIMO = 2100


class IndiceNacionalCSVParser:
    """Traduce el CSV del Índice Nacional a registros de dominio."""

    def parse(self, ruta: str) -> ResultadoParseo:
        import pandas as pd

        df = pd.read_csv(ruta, sep=",", encoding="utf-8")
        faltantes = [
            columna
            for columna in [COLUMNA_NOMBRE, COLUMNA_ANIO, COLUMNA_CATEGORIA, *COLUMNAS]
            if columna not in df.columns
        ]
        if faltantes:
            raise ValueError(
                f"El CSV no contiene las columnas esperadas: {', '.join(faltantes)}"
            )

        resultado = ResultadoParseo()
        # agrupa por clave de nombre para no crear una revista por cada fila
        agrupado: Dict[str, List[dict]] = {}
        nombres: Dict[str, str] = {}

        for _, fila in df.iterrows():
            resultado.filas_leidas += 1
            registro = self._fila_a_registro(fila, resultado)
            if registro is None:
                continue
            resultado.filas_validas += 1
            clave = registro["clave"]
            agrupado.setdefault(clave, []).append(registro)
            nombres.setdefault(clave, registro["nombre"])

        resultado.registros = [
            self._consolidar(nombres[clave], filas) for clave, filas in agrupado.items()
        ]
        return resultado

    # Una fila
    def _fila_a_registro(self, fila, resultado: ResultadoParseo) -> dict:
        from backend.shared.domain.value_objects import NombreRevista

        nombre_bruto = fila.get(COLUMNA_NOMBRE)
        if nombre_bruto is None or str(nombre_bruto).strip() in ("", "nan"):
            resultado.descartar("nombre vacio")
            return None

        nombre_vo = NombreRevista(str(nombre_bruto).strip())
        nombre = nombre_vo.truncado()
        if not nombre:
            resultado.descartar("nombre vacio")
            return None

        categoria = str(fila.get(COLUMNA_CATEGORIA, "") or "").strip()
        if categoria not in CLASIFICACIONES:
            resultado.descartar(f"categoria invalida: {categoria or 'vacia'}")
            return None

        anio = self._anio(fila.get(COLUMNA_ANIO))
        if anio is None or not (ANIO_MINIMO <= anio <= ANIO_MAXIMO):
            resultado.descartar(f"anio invalido: {fila.get(COLUMNA_ANIO)}")
            return None

        issns: List[Tuple[str, str]] = []
        invalidos = 0
        for columna, tipo in COLUMNAS.items():
            valor = fila.get(columna)
            if valor is None or str(valor).strip() in ("", "nan"):
                continue
            vo = ISSN.intentar(valor)
            if vo is None:
                invalidos += 1
                continue
            issns.append((vo.normalizado(), tipo))

        if invalidos:
            resultado.descartar(f"issn invalido ({invalidos})")
            return None
        if not issns:
            resultado.descartar("sin issn")
            return None

        return {
            "nombre": nombre,
            "clave": nombre_vo.clave(),
            "anio": anio,
            "clasificacion": categoria,
            "issns": issns,
        }

    # Una revista
    @staticmethod
    def _consolidar(nombre: str, filas: List[dict]) -> RevistaNacionalRegistro:
        issns: Dict[str, str] = {}
        publicaciones: Dict[int, str] = {}
        for fila in filas:
            for issn, tipo in fila["issns"]:
                issns.setdefault(issn, tipo)
            # El índice nacional lista un año por fila; si se repite, gana el último valor recibido (el archivo viene ordenado por año).
            publicaciones[fila["anio"]] = fila["clasificacion"]
        return RevistaNacionalRegistro(
            nombre=nombre,
            issns=tuple(sorted(issns.items())),
            publicaciones=tuple(sorted(publicaciones.items())),
        )

    @staticmethod
    def _anio(valor) -> int:
        """El CSV trae NRO_ANO como numérico decimal en algunas filas ("2021.0"), por eso se acepta float."""
        if valor is None:
            return 0
        if isinstance(valor, float) and valor != valor:  # NaN
            return 0
        try:
            return int(float(str(valor).strip()))
        except (TypeError, ValueError):
            return 0