# INGENIUS — Sistema de Gestión y Análisis de la Investigación (UIFI)

**INGENIUS** es una aplicación de escritorio para Windows que centraliza, consulta, analiza y gestiona los productos de investigación de la **Unidad de Investigación de la Facultad de Ingeniería (UIFI)** de la Universidad Distrital Francisco José de Caldas. Reúne en un solo lugar la productividad académica, el Cuadro Maestro, la clasificación editorial ISSN, los grupos de investigación, los semilleros y los proyectos de investigación (vigentes y curriculares), con autenticación institucional y distribución como instalador.

## ¿Por qué se creó?

Históricamente la información de la UIFI estaba **dispersa**: hojas de cálculo por grupo, PDFs de revistas, listados de Publindex, fichas de proyectos en formatos distintos y datos de GrupLAC descargados a mano. Consultar un indicador o actualizar el Cuadro Maestro obligaba a cruzar archivos de forma manual, con riesgo de errores, datos duplicados y versiones desactualizadas. INGENIUS nace para resolver ese problema:

- **Una sola base de datos** (esquema `Investigacion` en MySQL) con integridad referencial entre grupos, personas, proyectos y productos.
- **Una sola fuente de verdad** para los indicadores de productividad y el Cuadro Maestro.
- **Un solo punto de acceso** para la Unidad de Investigación, en lugar de herramientas sueltas por persona.

## ¿Cómo ayuda su implementación en la UIFI?

La adopción de INGENIUS en la Unidad de Investigación se traduce directamente en **reducción de tiempos** en las tareas cotidianas:

| Proceso | Antes (manual) | Con INGENIUS |
|---|---|---|
| Actualizar la producción de un grupo | Descargar y depurar productos de GrupLAC uno por uno | Web scraping masivo por URL que solo agrega lo nuevo, sin duplicar |
| Consultar productividad y gráficos | Cruzar hojas de cálculo y filtrar a mano | Consulta con filtros combinados y gráficos en segundos |
| Clasificar artículos por ISSN | Mirar los listados de Publindex manualmente | Clasificación automática a partir del ISSN y reclasificación masiva |
| Preparar el Cuadro Maestro | Compilarlo periodo a periodo desde cero | Generación automática por proyecto y rango de años, exportable a Excel |
| Dar seguimiento a proyectos | Recordar fechas de cierre e informes a mano | Alertas automáticas por correo (30 días antes) y campana de notificaciones |
| Entregar indicadores a la Facultad | Semanas de consolidación manual | Exportación directa a Excel desde el módulo consultado |

Además, el sistema incorpora **ayuda guiada** (21 recorridos paso a paso según el rol), **roles de acceso** (INVITADO, ADMIN, SUPERADMIN) y **configuración visual** (paleta e imágenes), de modo que los usuarios de la Facultad puedan adoptarlo sin conocimientos técnicos.

## Proceso de elaboración

El sistema fue desarrollado durante la **monitoría realizada en la Unidad de Investigación de la Facultad de Ingeniería en el año 2026**, por el estudiante Juan David Orduz Sastoque. El proceso partió de la observación directa de los flujos de trabajo de la Unidad (necesidades reales de consulta, actualización y reporte), siguió con el rediseño del modelo de datos y la reconstrucción del software sobre una arquitectura moderna (hexagonal + vertical slicing en el backend, React + Electron en el frontend), y culminó con el empaquetado como aplicación instalable para la estación de trabajo de la Facultad. La evolución se documenta en los [manuales y la documentación técnica](Manuales/) del repositorio (versiones V1.0 y V2.0).

## Stack tecnológico

| Capa | Tecnologías |
|---|---|
| Backend | Python 3.12 · FastAPI · Uvicorn · arquitectura hexagonal con vertical slicing (17 slices, ~131 endpoints) |
| Base de datos | MySQL (esquema `Investigacion`) vía `mysql-connector-python` |
| Frontend | React 19 · TypeScript 6 · Vite 8 · CSS propio |
| Escritorio | Electron (ventana nativa + servidor HTTP local en `:5173`) |
| Autenticación | Microsoft Entra ID (OAuth 2.0 / OpenID Connect con `@azure/msal-browser`) y login local con JWT (HS256) + bcrypt |
| Análisis de datos | pandas · numpy · openpyxl / xlsxwriter (exportación a Excel) · recharts (gráficos) |
| Extracción | pyppeteer (web scraping de GrupLAC) · pdfplumber (lectura de PDF de proyectos y Publindex) |
| Alertas | API transaccional de Brevo (correos) |
| Empaquetado | PyInstaller (backend onefile) · electron-builder / NSIS (instalador Windows) |

## Estructura del repositorio

```
Python-UIFI/
├── README.md                  # Este archivo
├── docker-compose.yml         # Stack contenerizado: MySQL + backend + frontend + Workbench
├── .env.template              # Plantilla de variables de entorno (copiar a .env)
├── Manuales/                  # Manual de usuario y Documentación Técnica (PDF)
├── Excel_Generados/           # Exportaciones a Excel generadas por el sistema
├── Importar Datos BD/         # Insumos de carga inicial de la base de datos
└── PROYECTO_INVESTIGACION/    # Código fuente completo
    ├── backend/               # Backend Python (FastAPI) + Dockerfile
    ├── ui/                    # Frontend (React + Electron) + Dockerfile + nginx.conf
    ├── start_all.js           # Orquestador de desarrollo (backend + front + Electron)
    ├── backend.spec           # Especificación de PyInstaller
    └── BUILD.md               # Guía paso a paso de build e instalador
```

## Documentación

- **[README del backend](PROYECTO_INVESTIGACION/backend/README.md)** — organización por slices, arranque, variables de entorno y librerías utilizadas.
- **[Arquitectura del backend](PROYECTO_INVESTIGACION/backend/ARCHITECTURE.md)** — arquitectura hexagonal + vertical slicing, viaje de una petición y tabla de slices.
- **[README del frontend](PROYECTO_INVESTIGACION/ui/README.md)** — estructura, scripts, librerías, autenticación y capa Electron.
- **[Guía de build y despliegue](PROYECTO_INVESTIGACION/BUILD.md)** — paso a paso con comandos para generar el ejecutable y el instalador.
- **[Manuales (PDF)](Manuales/)** — Manual de usuario y Documentación Técnica.

## Despliegue

Hay dos formas de levantar INGENIUS:

| Vía | Cuándo usarla | Dónde está |
|---|---|---|
| **Docker** | Desarrollo y trabajo en equipo: levanta MySQL, backend, frontend y Workbench con un comando, sin instalar Python, Node ni MySQL a mano | [docker-compose.yml](docker-compose.yml) |
| **Instalador Windows** | Distribución a los equipos de la Facultad: genera `Ingenius Setup 2.0.0.exe` | [BUILD.md](PROYECTO_INVESTIGACION/BUILD.md) |

### Ejecutar con Docker

Único requisito: [Docker Desktop](https://www.docker.com/products/docker-desktop/) en marcha.

Desde la raíz del proyecto:

```bash
# 1. Variables de entorno (una sola vez)
copy .env.template .env        # y completar credenciales

# 2. Levantar todo
docker compose up -d

# 3. Verificar
docker compose ps              # servicios "running" y "healthy"
```

| Servicio | URL / puerto | Contenido |
|---|---|---|
| `frontend` | http://localhost:5173 | La aplicación en el navegador |
| `backend` | http://localhost:8001/docs | API FastAPI + Swagger |
| `mysql` | localhost:3307 | Esquema `investigacion` |
| `workbench` | http://localhost:3000 | MySQL Workbench en el navegador (3101 en https) |

```bash
docker compose logs -f backend  # ver logs del backend
docker compose stop workbench   # apagar Workbench y ahorrar RAM
docker compose start workbench  # volver a levantarlo
docker compose down             # parar todo (los datos se conservan)
docker compose down -v          # parar todo y BORRAR la base de datos
```

**Base de datos — primer arranque y carga de datos:**

El compose **no crea ninguna tabla automáticamente**: `docker compose up -d`
solo levanta los servicios y deja el esquema `investigacion` **vacío**. Las
tablas las importa cada persona desde Workbench, cuando quiera.

1. **`docker compose up -d`** — MySQL arranca con el esquema
   `investigacion` creado pero **sin tablas**. El backend y el frontend
   quedan `healthy` aunque la base esté vacía (`/health` no consulta la
   BD).
2. **Importar el esquema con datos (con Workbench):**
   1. Copia tu dump completo (`.sql` con `CREATE TABLE` **e** `INSERT`s,
      tipo `mysqldump`) a la carpeta **`Importar Datos BD/`** del
      repositorio. Aparece automáticamente dentro del contenedor en
      `/import/` (montada de solo lectura; no hay que tocar volúmenes ni
      el compose).
   2. Abre **http://localhost:3000** (GUI de Workbench en el navegador).
   3. Nueva conexión: **Hostname `mysql`** (el nombre del servicio en la
      red de compose, no `localhost`), **Port `3306`** (interno; el 3307 es
      solo para salir desde Windows), **Username `root`**, **Password** la
      de `BD_PASSWORD` del `.env`. *Test Connection* → guardar.
   4. **Server → Data Import/Restore** → *Import from Self-Contained
      File* → el archivo en `/import/…` → *Default Target Schema*:
      `investigacion` → **Start Import**.
   5. Verifica: en el navegador de SQL ejecuta
      `SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='investigacion';`
      — con el dump completo salen **43 tablas**.
   > **Importa un dump completo, no `SchemaBD.sql` a secas**: ese
   > archivo es solo el esquema y sus claves foráneas apuntan a tablas que
   > se crean más adelante en el mismo archivo, por lo que Workbench
   > falla con `ERROR 1824: Failed to open the referenced table`. Usa un
   > dump con datos (p. ej. `BD-Test.sql`), que sí trae
   > `DROP TABLE` + `CREATE` + `INSERT` en el orden correcto.
   > Si la importación queda a medias, vacía el esquema
   > (`DROP SCHEMA investigacion; CREATE SCHEMA investigacion;`) y vuelve
   > a importar.
3. **Empezar a usar la app:** abre **http://localhost:5173** e inicia
   sesión con **Microsoft** (cuenta institucional del directorio Entra ID;
   el primer inicio crea el usuario con rol `INVITADO`) o con un usuario
   local si tu dump incluye la tabla `usuarios`. El SUPERADMIN viene en
   el dump entregado a la Unidad de Investigación.

> Los puertos **5173** y **8001** son fijos: 5173 es la Redirect URI
> registrada en Microsoft Entra ID. Si ya tiene procesos en esos puertos
> (Vite o uvicorn corriendo en desarrollo nativo), detenga esos procesos antes
> de levantar el stack Docker.

### Ejecutar sin Docker (desarrollo nativo)

Requisitos: **Python 3.12** + `pip`, **Node.js 22+** + `npm`, **MySQL 8** con
las credenciales del `.env`. Para iniciar sesión con Microsoft hace falta una
cuenta institucional habilitada en el directorio Entra ID de la Universidad o una cuenta personal de Microsoft.

```bash
# 1. Variables de entorno (raíz del repositorio)
copy .env.template .env      # y completar credenciales

# 2. Backend
cd PROYECTO_INVESTIGACION
pip install -r requirements.txt
python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8001

# 3. Frontend (otra terminal)
cd PROYECTO_INVESTIGACION/ui
npm install
npm run dev                   # Vite en http://localhost:5173 a modo de sitio web
npm start                     # Corre con Electron a modo de aplicación
```

Documentación interactiva del backend con Swagger: `http://127.0.0.1:8001/docs`.

Para generar la aplicación instalable, consulta la **[guía de build](PROYECTO_INVESTIGACION/BUILD.md)**.

---

**Autor:** Juan David Orduz Sastoque ([@J-Orduz](https://github.com/J-Orduz)) · Unidad de Investigación — Facultad de Ingeniería, Universidad Distrital Francisco José de Caldas · 2026
