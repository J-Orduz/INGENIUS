# Backend de INGENIUS — FastAPI (hexagonal + vertical slicing)
#
# El .env NO se copia a la imagen: se inyecta en tiempo de ejecución con
# `env_file` desde el docker-compose de la raíz (nada de secretos en la
# imagen).
FROM python:3.12-slim

# Chromium real para pyppeteer (web scraping de GrupLAC en el módulo de
# Actualización de productos) + fuentes para que los gráficos/PDF rendericen.
RUN apt-get update && apt-get install -y --no-install-recommends \
        chromium \
        fonts-liberation \
        fonts-noto-color-emoji \
        ca-certificates \
        curl \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    CHROME_EXECUTABLE_PATH=/usr/bin/chromium \
    EXCEL_GENERADOS_DIR=/data/excel

WORKDIR /app

# Dependencias en una capa aparte para que el caché sobreviva a cambios de código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Código + imágenes públicas del front (files.py las lee en modo desarrollo)
COPY backend/ ./backend/
COPY ui/public/ ./ui/public/

# Carpeta de salida de los Excel exportados (se monta desde el compose)
RUN mkdir -p /data/excel

EXPOSE 8001

# /health no toca la BD, así que sirve como sonda de vida
HEALTHCHECK --interval=15s --timeout=5s --start-period=45s --retries=5 \
    CMD curl -fsS http://127.0.0.1:8001/health || exit 1

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8001"]
