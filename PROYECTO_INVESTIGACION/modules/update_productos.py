import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def actualizar_productos(urls):
    """
    Actualiza productos de uno o varios grupos de investigación desde sus URLs de GrupLAC
    
    Args:
        urls: Lista de URLs o string con una URL
    
    Returns:
        Diccionario con resultados por cada URL procesada
    """
    if isinstance(urls, str):
        urls = [urls]
    
    from modules.extractor import actualizar_productos as extractor_actualizar
    resultados = extractor_actualizar(urls)
    
    return resultados