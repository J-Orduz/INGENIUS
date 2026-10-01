# Backend: cómo está organizado y cómo viaja una petición

Este backend está organizado por **temas de negocio** (cada carpeta de primer
nivel es un tema: proyectos, personas, semilleros…). Eso se llama *vertical
slicing*: todo lo de semilleros vive en `semilleros/` y no se mezcla con lo
demás. Dentro de cada tema hay siempre las mismas 3 carpetas, que son las
capas de la **arquitectura hexagonal**: `domain/` (lo que el negocio dice:
entidad + puertos que prometen sin hacer), `application/` (lo que pasa
cuando alguien hace algo: casos de uso que validan y ejecutan el flujo sin
conocer herramientas) e `infrastructure/` (el cómo: `api/` recibe el HTTP y
`adapters/` ejecuta contra MySQL, Excel, PDF o scraping). Un solo
`bootstrap/controlador.py` arma y conecta las piezas; `main.py` solo monta
los routers; `shared/` guarda lo común.

## Arranque

```bash
cd PROYECTO_INVESTIGACION
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8001
```

La conexión MySQL se lee del `.env` (`BD_HOST`, `BD_NAME`, `BD_USER`,
`BD_PASSWORD`).
Documentación interactiva: `http://127.0.0.1:8001/docs`.

## Detalle completo

El viaje de una petición, la regla de dependencias, la tabla de los
slices y los diagramas están en **[ARCHITECTURE.md](ARCHITECTURE.md)**.
