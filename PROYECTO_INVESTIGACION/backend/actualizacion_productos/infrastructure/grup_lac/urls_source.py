"""Fuente de URLs para el modo batch. Solo infrastructure la usa."""

import os

def leer_urls_txt() -> list[str]:
    aqui = os.path.dirname(os.path.abspath(__file__))
    candidatos = [
        os.path.join(aqui, "urls.txt"),
    ]
    for ruta in candidatos:
        if os.path.exists(ruta):
            try:
                with open(ruta, "r", encoding="utf-8") as fh:
                    urls = [u.strip() for u in fh.readlines() if u.strip()]
                print(f"Se encontraron {len(urls)} URLs en {ruta}")
                return urls
            except Exception as error:
                print(f"Error al leer urls.txt: {error}")
                return []
    print("INFO: No se encuentra urls.txt (normal en producción). Las URLs vienen del frontend.")
    return []
