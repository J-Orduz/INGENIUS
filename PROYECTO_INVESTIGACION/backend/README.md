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

Son **17 slices** que suman **129 endpoints operativos** (más `GET /` y
`GET /health` del adaptador legacy ≈ 131 operaciones), todos documentados
en Swagger.

## Arranque

```bash
cd PROYECTO_INVESTIGACION
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8001
```

La conexión MySQL se lee del `.env` (`BD_HOST`, `BD_NAME`, `BD_USER`,
`BD_PASSWORD`).
Documentación interactiva: `http://127.0.0.1:8001/docs`.

## Ejecutar con Docker

Desde la **raíz** del repositorio (donde está el `docker-compose.yml`):

```bash
docker compose up -d backend      # solo el backend (levanta MySQL antes)
docker compose up -d              # todo el stack
```

Detalles del contenedor (ver [`backend/Dockerfile`](Dockerfile)):

- Instala **Chromium** para que `pyppeteer` pueda hacer el scraping de
  GrupLAC (variable `CHROME_EXECUTABLE_PATH=/usr/bin/chromium`).
- Copia `ui/public` al `/app/ui/public`, que es la carpeta que
  `shared/infrastructure/files.py` usa en modo desarrollo para las imágenes.
- **No lleva el `.env` dentro de la imagen**: lo inyecta el compose con
  `env_file`, y además sobreescribe `BD_HOST=mysql` (dentro de la red de
  compose el host se llama `mysql`, no `localhost`).
- Los Excel exportados salen a `Excel_Generados/` del repositorio, montado
  en `/data/excel`.
- Endpoint de vida: `GET /health`.

## Variables de entorno (`.env` en la raíz del repositorio)

| Variable | Para qué sirve |
|---|---|
| `BD_HOST`, `BD_NAME`, `BD_USER`, `BD_PASSWORD` | Conexión al esquema `Investigacion` de MySQL |
| `JWT_SECRET` | Firma de los tokens JWT (HS256); si falta, se usa un secreto de desarrollo con advertencia |
| `AZURE_CLIENT_ID`, `AZURE_TENANT_ID` | Aplicación registrada en Microsoft Entra ID para el login institucional |
| `BREVO_API_KEY`, `BREVO_SENDER`, `BREVO_DESTINATARIO` | Envío de correos de alertas por la API de Brevo |
| `CHROME_EXECUTABLE_PATH` | Ruta de Chrome/Chromium que usa pyppeteer para el scraping de GrupLAC |
| `EXCEL_GENERADOS_DIR` | Carpeta de salida de los archivos Excel exportados |

La plantilla completa está en [`.env.template`](../../.env.template). En
desarrollo se lee con `python-dotenv` (`bootstrap/settings.py`); en el
ejecutable compilado el `.env` viaja incrustado (ver
[BUILD.md](../BUILD.md)).

## Librerías utilizadas

| Librería | Versión | En qué la usamos |
|---|---|---|
| `fastapi` | 0.104.1 | Framework web: define routers, endpoints y la documentación `/docs` |
| `uvicorn[standard]` | 0.24.0 | Servidor ASGI que ejecuta la aplicación FastAPI |
| `mysql-connector-python` | 8.2.0 | Conexión y ejecución de consultas SQL contra MySQL |
| `pandas` | 2.1.3 | Manipulación de resultados: productividad, Cuadro Maestro, estadísticas y parseo de CSV de Publindex |
| `numpy` | 1.26.2 | Apoyo numérico en el extractor de GrupLAC |
| `unidecode` | 1.3.0 | Normalización de títulos (sin tildes ni símbolos) al guardar productos y comparar nombres |
| `openpyxl` | 3.11.0 | Lectura de los archivos Excel de carga masiva de productos |
| `xlsxwriter` | 3.1.9 | Escritura de los archivos Excel de exportación (Cuadro Maestro, productividad) |
| `pyppeteer` | 1.0.2 | Web scraping con Chromium headless para extraer productos de las páginas de GrupLAC |
| `pdfplumber` | 0.11.10 | Lectura de PDF: extracción de fichas de proyectos y del índice nacional de revistas de Publindex |
| `python-multipart` | 0.0.6 | Procesamiento de subida de archivos en formularios (imágenes, fotos de usuario) |
| `PyJWT` | 2.15.1 | Emisión y verificación de los tokens JWT propios (HS256, 8 h) y validación de firmas de Microsoft |
| `bcrypt` | 5.0.0 | Hash con sal de las contraseñas de las cuentas locales |
| `httpx` | 0.28.1 | Consultas a Microsoft Entra ID (OpenID discovery + JWKS) para validar el `id_token` |
| `keyring` | 25.7.0 | Almacenamiento de la caché MSAL en el Credential Manager del sistema operativo |
| `python-dotenv` | 1.2.2 | Lectura del archivo `.env` (`bootstrap/settings.py`), en desarrollo y en el ejecutable empaquetado |
| `Pillow` | 13.0.0 | Manipulación de imágenes de la aplicación (redimensionar y validar al reemplazarlas desde Configuración) |
| `python-dateutil` | 2.9.0.post0 | Fechas relativas de los informes parciales (`dateutil.relativedelta`) |

## Autenticación y control de acceso (resumen)

Dos modalidades de login: **Microsoft Entra ID** (OAuth 2.0 / OpenID Connect
con MSAL) y **cuenta local** (JWT de 8 horas dado que es una aplicación de escritorio). Un middleware global
(`auth/infrastructure/api/guards.py`) valida el token de cualquier petición
autenticada y aplica la tabla `RUTAS_PROTEGIDAS`: exportaciones a Excel y
mutaciones del apartado Actualizar requieren rol **ADMIN** o **SUPERADMIN**;
la gestión de usuarios, solo **SUPERADMIN**; las lecturas son públicas para
que el rol **INVITADO** pueda consultar sin token.

## Detalle completo

El viaje de una petición, la regla de dependencias, la tabla de los
slices y los diagramas están en **[ARCHITECTURE.md](ARCHITECTURE.md)**.
El paso a paso para compilar el backend y generar el instalador está en
**[BUILD.md](../BUILD.md)**.
