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

El sistema fue desarrollado durante la **monitoría realizada en la Unidad de Investigación de la Facultad de Ingeniería en el año 2026**, por Juan David Orduz Sastoque. El proceso partió de la observación directa de los flujos de trabajo de la Unidad (necesidades reales de consulta, actualización y reporte), siguió con el rediseño del modelo de datos y la reconstrucción del software sobre una arquitectura moderna (hexagonal + vertical slicing en el backend, React + Electron en el frontend), y culminó con el empaquetado como aplicación instalable para las estaciones de trabajo de la Facultad. La evolución se documenta en los [manuales y la documentación técnica](Manuales/) del repositorio (versiones V1.0 y V2.x).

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
├── .env.template              # Plantilla de variables de entorno (copiar a .env)
├── Manuales/                  # Manual de usuario y Documentación Técnica (PDF)
├── Excel_Generados/           # Exportaciones a Excel generadas por el sistema
├── Importar Datos BD/         # Insumos de carga inicial de la base de datos
└── PROYECTO_INVESTIGACION/    # Código fuente completo
    ├── backend/               # Backend Python (FastAPI)
    ├── ui/                    # Frontend (React + Electron)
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

## Requisitos

- **Windows 10/11** (sistema operativo objetivo de la distribución).
- **Python 3.12** y `pip` (backend).
- **Node.js 20+** y `npm` (frontend).
- **MySQL 8** accesible con las credenciales del archivo `.env`.
- Para iniciar sesión con Microsoft: una cuenta institucional habilitada en el directorio Entra ID de la Universidad.

## Puesta en marcha (desarrollo)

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
npm run dev                   # Vite en http://localhost:5173
```

Documentación interactiva del backend: `http://127.0.0.1:8001/docs`.

Para generar la aplicación instalable, consulta la **[guía de build](PROYECTO_INVESTIGACION/BUILD.md)**.

---

**Autor:** Juan David Orduz Sastoque ([@J-Orduz](https://github.com/J-Orduz)) · Unidad de Investigación — Facultad de Ingeniería, Universidad Distrital Francisco José de Caldas · 2026
