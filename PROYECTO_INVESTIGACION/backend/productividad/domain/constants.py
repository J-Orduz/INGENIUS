"""Constantes de dominio del slice productividad."""

CLASIFICACIONES_ARTICULO = ["A1", "A2", "B", "C", "RINI", "RNNI"]

TIPOS_PRODUCTO_VALIDOS = [
    "ARTICULOS",
    "LIBROS",
    "CAPITULOS_LIBROS",
    "SOFTWARE",
    "PROTOTIPOS",
    "TRABAJOS_DIRIGIDOS",
    "EVENTOS_CIENTIFICOS",
]

# Tipos de revista para filtrar artículos. Se resuelven con la relación
# directa ARTICULOS.revista_nacional_id / ARTICULOS.revista_homologada_id.
TIPOS_REVISTA_VALIDOS = [
    "NACIONAL",
    "HOMOLOGADA",
]

LIMITE_REVISTAS_PREDETERMINADO = 50
LIMITE_REVISTAS_MAXIMO = 200
