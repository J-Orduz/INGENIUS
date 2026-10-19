import re
from dataclasses import dataclass
from backend.shared.domain.errors import ValidationError


@dataclass(frozen=True)
class ISSN:
    """Value Object compartido. Sin imports de infraestructura. Normaliza a 8 caracteres sin guion (formato de la columna
    `issn.issn_normalizado`). Acepta el formato interno `25901234` y el impreso `2590-1234`."""

    value: str

    def __post_init__(self) -> None:
        if self.normalizado() is None:
            raise ValidationError(
                f"ISSN inválido: debe tener 8 caracteres. Recibido: {self.value}"
            )

    def normalizado(self) -> str | None:
        if not self.value:
            return None
        limpio = re.sub(r"[-\s]", "", str(self.value).strip()).upper()
        if len(limpio) == 8 and re.match(r"^\d{7}[\dX]$", limpio):
            return limpio
        if len(limpio) == 9 and re.match(r"^\d{4}[\dX]{5}$", limpio):
            return limpio[:4] + limpio[5:]
        return None

    @staticmethod
    def intentar(value) -> "ISSN | None":
        """Construye el VO devolviendo None en lugar de lanzar, para usos
        tolerantes a fallo (importación masiva, búsqueda por nombre)."""
        if value is None:
            return None
        try:
            return ISSN(str(value))
        except (ValidationError, TypeError):
            return None


# Países que GrupLAC antepone al nombre de la revista en la celda de la hoja.
PAISES_REVISTA = {
    "alemania", "argentina", "australia", "belgica", "bolivia", "brasil",
    "canada", "chile", "china", "colombia", "corea", "costa rica", "cuba",
    "dinamarca", "ecuador", "egipto", "el salvador", "espana", "estados unidos",
    "europa", "filipinas", "finlandia", "francia", "grecia", "holanda",
    "honduras", "hungria", "india", "indonesia", "inglesa", "irlanda",
    "israel", "italia", "japones", "malasia", "marruecos", "mexico",
    "nueva zelanda", "nigeria", "noruega", "paises bajos", "holanda", "panama", "paraguay", "peru", "polonia", "portugal",
    "reino unido", "republica dominicana", "rusia", "sudafrica", "suecia",
    "suiza", "taiwan", "turquia", "ucrania", "uruguay", "venezuela",
    "vietnam", "espaa", "republica checa", "serbia", "croacia", "islandia",
    "irlanda", "malta", "chipre", "estonia", "letonia", "lituania",
    "eslovenia", "eslovaquia", "bulgaria", "belarus", "moldavia",
    "azerbaiyan", "kazajstan", "georgia", "armenia", "etiopia", "kenia",
    "ghana", "senegal", "camerun", "tanzania", "uganda", "zimbabue",
    "namibia", "botsuana", "mauricio", "tunez", "argelia", "marruecos",
}

_RE_ESPACIOS = re.compile(r"\s+")
_RE_SEPARADORES_FUERA = re.compile(r"[^0-9A-Za-z]+")


@dataclass(frozen=True)
class NombreRevista:
    """Nombre canónico de una revista. `desde_texto_crudo` limpia el formato que entrega GrupLAC y
    `clave` produce la clave de comparación sin acentos ni puntuación, que es la que se usa para resolver por nombre."""

    value: str

    @staticmethod
    def desde_texto_crudo(texto) -> "NombreRevista":
        crudo = "" if texto is None else str(texto)
        # 1. Recortar a partir del ISSN/ISBN.
        corte = re.search(r"(?:ISSN|ISBN)", crudo, re.IGNORECASE)
        if corte and corte.start() > 0:
            crudo = crudo[: corte.start()]
        # 2. Quitar el prefijo de país ("Paises Bajos, " / ", " inicial).
        partes = [p.strip() for p in crudo.split(",")]
        while partes and not partes[0]:
            partes.pop(0)
        if len(partes) > 1 and _sin_acentos(partes[0]).lower().strip() in PAISES_REVISTA:
            partes.pop(0)
        crudo = " ".join(p for p in partes if p)
        # 3. Quitar comas sueltas y colapsar espacios.
        crudo = re.sub(r"\s*,\s*", " ", crudo)
        crudo = _RE_ESPACIOS.sub(" ", crudo).strip(" ,;-")
        return NombreRevista(crudo)

    def clave(self) -> str:
        """Clave insensible a acentos, mayúsculas y puntuación."""
        base = _sin_acentos(self.value).lower()
        base = re.sub(r"\bthe\b", " ", base)
        base = _RE_SEPARADORES_FUERA.sub(" ", base)
        return _RE_ESPACIOS.sub(" ", base).strip()

    def truncado(self, limite: int = 300) -> str:
        return self.value[:limite]

    def __str__(self) -> str:  # pragma: no cover - conveniencia
        return self.value


def _sin_acentos(texto: str) -> str:
    try:
        from unidecode import unidecode
    except ImportError:  # pragma: no cover - fallback sin dependencia
        import unicodedata

        normalizado = unicodedata.normalize("NFKD", texto)
        return "".join(c for c in normalizado if not unicodedata.combining(c))
    return unidecode(texto)