"""Constantes de las estadísticas de proyectos de investigación."""

# Piso inferior para los filtros de año (año específico o rango de años).
LIMITE_ANIO_MINIMO = 1980

# Estados posibles de PROYECTOS_INVESTIGACION (CHECK de la BD) en el orden
# en que se presentan en el anillo y en la hoja de Excel.
ESTADOS_PI = [
    ("VIGENTE", "Vigente"),
    ("CANCELADO", "Cancelado"),
    ("FINALIZADO", "Finalizado"),
    ("SUSPENDIDO", "Suspendido"),
    ("CRITICO", "Crítico"),
    ("PROCESO DE FINALIZACION", "Proceso de Finalización"),
]

# Orden de presentación de los subtipos en el anillo (viñetas) y del
# desglose por tipo (Proyectos Internos / Externos).
ORDEN_SUBTIPOS = ["Recursos en Especie", "Recursos en Dinero"]
ORDEN_TIPOS = ["Proyectos Internos", "Proyectos Externos"]

# Etiquetas para proyectos sin tipo/subtipo/estado (LEFT JOIN nulo).
SIN_TIPO = "(Sin tipo)"
SIN_SUBTIPO = "(Sin subtipo)"
SIN_ESTADO = "SIN ESTADO"
