"""Entidades de configuración visual: paleta de colores y catálogo de imágenes.

La paleta es el único punto de verdad de los colores de la aplicación:
las variables CSS de `ui/src/styles/variables.css` (:root) y estos valores
deben coincidir; el Admin solo genera "sobrescrituras" que el front aplica
en tiempo de ejecución con document.documentElement.style.setProperty.
"""

import re
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

# Variables CSS que forman la paleta, agrupadas para la UI.
# (variable, valor original, etiqueta visible)
PALETA_GRUPOS: List[Tuple[str, List[Tuple[str, str, str]]]] = [
    (
        "Colores principales",
        [
            ("--primary-color", "#0069d2", "Primario"),
            ("--secondary-color", "#ff5100", "Secundario"),
            ("--accent-color", "#e6f2ff", "Acento"),
        ],
    ),
    (
        "Colores de texto",
        [
            ("--text-dark", "#333333", "Texto oscuro"),
            ("--text-light", "#666666", "Texto claro"),
            ("--text-white", "#ffffff", "Texto blanco"),
        ],
    ),
    (
        "Colores de fondo",
        [
            ("--bg-light", "#f5f7fa", "Fondo claro"),
            ("--bg-white", "#ffffff", "Fondo blanco"),
            ("--bg-gray", "#e9ecef", "Fondo gris"),
        ],
    ),
]

# Diccionario plano variable -> valor original (respaldo al restablecer).
PALETA_ORIGINAL: Dict[str, str] = {
    variable: valor
    for _grupo, pares in PALETA_GRUPOS
    for variable, valor, _etiqueta in pares
}

# Acepta #rgb y #rrggbb.
COLOR_HEX_RE = re.compile(r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")

# Categorías de imágenes administrables.
CATEGORIA_GENERAL = "general"
CATEGORIA_ICONO = "icono"
CATEGORIAS_VALIDAS = (CATEGORIA_GENERAL, CATEGORIA_ICONO)


@dataclass(frozen=True)
class ImagenApp:
    """Imagen administrable desde la página de Configuración.

    Se guarda SIEMPRE con este mismo nombre en ui/public para que las
    referencias del código (./fondo.png, ./Artículo.png, ...) sigan
    funcionando sin cambios.
    - similar_a: archivo de referencia para sugerir tamaño cuando la
      imagen aún no existe (los iconos Modificacion* pendientes).
    """

    nombre: str
    categoria: str
    descripcion: str
    similar_a: Optional[str] = None


# Catálogo completo (nombres reales usados por el código del front).
IMAGENES: List[ImagenApp] = [
    # Imágenes generales
    ImagenApp("fondo.png", CATEGORIA_GENERAL, "Fondo general de la aplicación"),
    ImagenApp("logo_ud.png", CATEGORIA_GENERAL, "Logo de la Universidad Distrital"),
    ImagenApp("logo_UIFI.png", CATEGORIA_GENERAL, "Logo de la UIFI (se usa también en el login)"),
    ImagenApp("LogoUIFIPagWeb.png", CATEGORIA_GENERAL, "Logo UIFI para la página web"),
    ImagenApp("SICIUD.png", CATEGORIA_GENERAL, "Logo de SICIUD"),
    ImagenApp("SIGUD.png", CATEGORIA_GENERAL, "Logo de SIGUD"),
    # Íconos de UI
    # Íconos del dashboard de Configuración (500×500)
    ImagenApp("PaletaColores.png", CATEGORIA_ICONO, "Ícono de Paleta de Colores (Configuración)"),
    ImagenApp("ImagenesGenerales.png", CATEGORIA_ICONO, "Ícono de Imágenes generales (Configuración)"),
    ImagenApp("IconosGUI.png", CATEGORIA_ICONO, "Ícono de Íconos de Interfaz (Configuración)"),
    ImagenApp("ImagenesPC.png", CATEGORIA_ICONO, "Ícono de Imágenes Proyectos Curriculares (Configuración)"),
    ImagenApp("GestionUsuarios.png", CATEGORIA_ICONO, "Ícono de Gestión de Usuarios (Configuración)"),
    ImagenApp("Artículo.png", CATEGORIA_ICONO, "Artículos (productos)"),
    ImagenApp("CapLibro.png", CATEGORIA_ICONO, "Capítulos de libro"),
    ImagenApp("CargarArchivo.png", CATEGORIA_ICONO, "Cargar archivo"),
    ImagenApp("Clasificacion.png", CATEGORIA_ICONO, "Clasificación"),
    ImagenApp("Consultar.png", CATEGORIA_ICONO, "Consultar"),
    ImagenApp("Convenciones.png", CATEGORIA_ICONO, "Convenciones"),
    ImagenApp("EjemploISSN.png", CATEGORIA_ICONO, "Ejemplo de ISSN"),
    ImagenApp("EliminarGrupo.png", CATEGORIA_ICONO, "Eliminar"),
    ImagenApp("Eventos.png", CATEGORIA_ICONO, "Eventos"),
    ImagenApp("Excel.png", CATEGORIA_ICONO, "Exportar a Excel"),
    ImagenApp("FiltroBusqueda.png", CATEGORIA_ICONO, "Filtro de búsqueda"),
    ImagenApp("ISSN.png", CATEGORIA_ICONO, "ISSN"),
    ImagenApp("Libro.png", CATEGORIA_ICONO, "Libros"),
    ImagenApp("LimpiarFiltro.png", CATEGORIA_ICONO, "Limpiar filtro"),
    ImagenApp("Link.png", CATEGORIA_ICONO, "Enlaces"),
    ImagenApp("Lupa.png", CATEGORIA_ICONO, "Lupa / búsqueda"),
    ImagenApp("Modificacion.png", CATEGORIA_ICONO, "Modificación (genérico)"),
    ImagenApp("ModificacionP.png", CATEGORIA_ICONO, "Modificación de Productos"),
    ImagenApp("ModificacionR.png", CATEGORIA_ICONO, "Modificación de Revistas"),
    ImagenApp(
        "ModificacionPR.png",
        CATEGORIA_ICONO,
        "Modificación de Proyectos Curriculares (aún no existe)",
        similar_a="Modificacion.png",
    ),
    ImagenApp(
        "ModificacionS.png",
        CATEGORIA_ICONO,
        "Modificación de Semilleros (aún no existe)",
        similar_a="Modificacion.png",
    ),
    ImagenApp(
        "ModificacionI.png",
        CATEGORIA_ICONO,
        "Modificación de Investigadores (aún no existe)",
        similar_a="Modificacion.png",
    ),
    ImagenApp(
        "ModificacionPI.png",
        CATEGORIA_ICONO,
        "Modificación de Proyectos de Investigación (aún no existe)",
        similar_a="Modificacion.png",
    ),
    ImagenApp("PalabrasClave.png", CATEGORIA_ICONO, "Palabras clave"),
    ImagenApp("Prototipo.png", CATEGORIA_ICONO, "Prototipos"),
    ImagenApp("ResumenFiltro.png", CATEGORIA_ICONO, "Resumen del filtro"),
    ImagenApp("ResumenProductos.png", CATEGORIA_ICONO, "Resumen de productos"),
    ImagenApp("Software.png", CATEGORIA_ICONO, "Software"),
    ImagenApp("TDirigidos.png", CATEGORIA_ICONO, "Trabajos dirigidos"),
    ImagenApp("Tproductos.png", CATEGORIA_ICONO, "Tipos de productos"),
    ImagenApp("VerGrafico.png", CATEGORIA_ICONO, "Ver gráfico"),
]

IMAGENES_POR_NOMBRE: Dict[str, ImagenApp] = {i.nombre: i for i in IMAGENES}


def es_color_hex(valor: str) -> bool:
    return isinstance(valor, str) and bool(COLOR_HEX_RE.match(valor.strip()))
