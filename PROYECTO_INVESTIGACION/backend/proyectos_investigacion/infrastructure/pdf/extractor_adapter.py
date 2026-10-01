"""Driving secundario: extracción de datos desde PDF (pdfplumber, sin BD)."""

from typing import Any, Dict
from backend.proyectos_investigacion.infrastructure.pdf import extractor

class PdfProyectoExtractor:
    def extraer(self, pdf_bytes: bytes) -> Dict[str, Any]:
        return extractor.extraer_proyecto_desde_pdf(pdf_bytes)
