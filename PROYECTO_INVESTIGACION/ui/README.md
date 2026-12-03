# Frontend de INGENIUS (React + TypeScript + Electron)

Aplicación de escritorio que construye la interfaz de INGENIUS: una SPA en
**React 19 + TypeScript** compilada con **Vite**, ejecutada dentro de una
ventana nativa de **Electron**. En producción Electron no carga archivos
`file://`, sino que levanta un **servidor HTTP local en el puerto 5173**
(requisito para que el inicio de sesión con Microsoft funcione: esa es la
Redirect URI registrada en Entra ID).

## Requisitos

- Node.js 22+ y npm (en desarrollo se usa Node 24)
- Backend corriendo en `http://127.0.0.1:8001` (ver [../backend/README.md](../backend/README.md))

## Arranque (desarrollo)

```bash
cd PROYECTO_INVESTIGACION/ui
npm install
npm install tslib --save-dev    # solo la primera vez
npm run dev                     # Vite en http://localhost:5173
```

Para probar la ventana de Electron contra el servidor de Vite:

```bash
npm run electron:dev:with-vite  # Vite + Electron juntos
ó
npm start                       # desde PROYECTO_INVESTIGACION/
```

## Scripts disponibles

| Script | Qué hace |
|---|---|
| `npm run dev` | Servidor de desarrollo de Vite (`:5173`) con hot reload |
| `npm run build` | Compila: `tsc -b && vite build` → carpeta `dist/`. Debe terminar con código de salida **0** |
| `npm run lint` | Análisis estático con ESLint |
| `npm run preview` | Vista previa del build compilado |
| `npm run electron:dev` | Arranca Electron en modo desarrollo (`NODE_ENV=development`) |
| `npm run electron:build` | Arranca Electron en modo producción |
| `npm run electron:dev:with-vite` | Vite + Electron en paralelo (concurrently) equivalente a npm start|
| `npm run dist` | **Build completo + instalador**: `npm run build && electron-builder` → `release/Ingenius Setup 2.0.0.exe` |

## Ejecutar con Docker

Desde la **raíz** del repositorio (donde está el `docker-compose.yml`):

```bash
docker compose up -d frontend     # solo el frontend
docker compose up -d              # todo el stack
```

Luego abre **http://localhost:5173** en el navegador.

El [`Dockerfile`](Dockerfile) es de dos etapas:

1. **`node:24-alpine`** — `npm ci` + `npm run build` (`tsc -b && vite build`) → `dist/`.
2. **`nginx:1.27-alpine`** — sirve `dist/` con la configuración de [`nginx.conf`](nginx.conf) (SPA con *fallback* a `index.html`).

Notas importantes:

- **El puerto es 5173 a propósito**: es la Redirect URI registrada en
  Microsoft Entra ID (`http://localhost:5173`); cambiarlo rompe el login
  con Microsoft (AADSTS500111).
- **El front habla directo con `http://localhost:8001`** (valor fijo de
  `src/auth/config.ts`), no a través de nginx; por eso el compose publica
  también el puerto 8001 del backend. En el navegador, `localhost:8001`
  llega al contenedor del backend sin tocar código.
- **Electron no corre en el contenedor**: en Docker la SPA se usa desde el
  navegador. El flujo con Electron + instalador sigue siendo el de
  [../BUILD.md](../BUILD.md).
- El `.dockerignore` de la carpeta superior excluye `node_modules`, `dist`
  y `release` del contexto de build.

## Estructura

```
ui/
├── index.html              # Plantilla base de Vite
├── vite.config.ts          # Configuración de Vite (React plugin, alias)
├── package.json            # v2.0.0: scripts + configuración de electron-builder
├── icon.ico                # Icono de la aplicación y del instalador
├── electron/               # Capa de escritorio
│   ├── main.cjs            # Punto de entrada: ventana, IPC, servidor HTTP :5173 (producción), apertura del manual
│   ├── preload.cjs         # Puente seguro window.electron (selectFolder, abrirManual)
│   ├── backendManager.js   # Arranque de backend.exe y espera de /health (:8001)
│   └── backend/            # Copia de dist\backend.exe que se empaqueta en el instalador
├── public/                 # Imágenes, íconos y manuales (public/manuales/*.pdf)
└── src/
    ├── App.tsx             # Navegación por estado (currentPage) y footer
    ├── auth/               # Sesión: AuthContext, msal, sesion, apiAuth, http, tipos, config
    ├── components/         # Navbar, Ayuda (21 tours), CampanaAlertas, TablaResultados, UpdateCard, …
    ├── pages/              # 23 vistas: Home, Login, Productividad, CuadroMaestro, Clasificador,
    │                       #   Grupos, ProyectosInvestigacion, EstadisticasProyectos, Actualiza,
    │                       #   Modificacion*, Configuracion*, …
    ├── services/           # api.ts (módulos), apiConfig.ts (paleta/imagenes), apiUsuarios.ts
    ├── styles/             # CSS por componente y página (variables.css, Ayuda.css, …)
    └── utils/              # formatoInv.ts (formatos numéricos) y fechasInv.ts (fechas)
```

## Librerías utilizadas (dependencias)

| Librería | Versión | En qué la usamos |
|---|---|---|
| `react` | ^19.2.4 | Construcción de la interfaz (componentes, estado, hooks) |
| `react-dom` | ^19.2.4 | Renderizado de React en el DOM de la ventana de Electron |
| `@azure/msal-browser` | ^2.39.0 | Autenticación con Microsoft Entra ID: `loginPopup`, `acquireTokenSilent` y caché de tokens (ver `src/auth/msal.ts`) |
| `recharts` | ^3.8.1 | Gráficos de tortura y barras en Productividad y Estadisticas de Proyectos |
| `react-joyride` | ^3.0.1 | Dependencia declarada; actualmente el Centro de Ayuda usa su propio motor de recorridos (`SimpleTour` con `data-tour`) |

## Dependencias de desarrollo

| Librería | Versión | En qué la usamos |
|---|---|---|
| `typescript` | ~6.0.2 | Tipado estático del código (compilación con `tsc -b`) |
| `vite` | ^8.0.4 | Empaquetador y servidor de desarrollo del frontend |
| `@vitejs/plugin-react` | ^6.0.1 | Plugin de React para Vite (JSX, Fast Refresh) |
| `electron` | ^41.2.0 | Runtime de escritorio que empaqueta la SPA como aplicación nativa |
| `electron-builder` | ^26.18.0 | Generación del instalador NSIS de Windows (`release/`) |
| `cross-env` | ^10.1.0 | Definir `NODE_ENV` de forma multiplataforma en los scripts |
| `eslint` + `typescript-eslint` + plugins React | ^9 / ^8 | Análisis estático y reglas de hooks de React |
| `@types/react`, `@types/react-dom`, `@types/node` | — | Tipos de TypeScript para React y Node |
| `tslib` | ^2.9.1 | Utilidades de runtime requeridas por la compilación de TS |

## Autenticación

- **Microsoft:** `src/auth/msal.ts` configura el cliente MSAL
  con `redirectUri: window.location.origin` → `http://localhost:5173`. El
  login abre un popup (`loginPopup`), el `id_token` se valida en el backend
  (`POST /api/auth/microsoft`) y este devuelve un JWT propio de 8 horas.
  La caché MSAL se serializa al backend (`/api/auth/msal-cache`) para
  restaurar la sesión en cualquier equipo y renovar en silencio
  (`acquireTokenSilent` 30 s antes de vencer).
- **Local:** usuario y contraseña contra `POST /api/auth/login` (JWT de 8 h).
- **Invitado:** consulta sin credenciales y sin token.
- **Persistencia:** `src/auth/sesion.ts` guarda la sesión en `localStorage`
  (`uifi_sesion`) y `AuthContext.tsx` expone los estados de la sesión y los
  permisos `puedeActualizar` / `puedeConfigurar` (ADMIN o SUPERADMIN).
- Los roles en la interfaz (menús, botones, tours) **solo reflejan** lo que
  el backend ya autoriza; la regla vive en
  `backend/auth/infrastructure/api/guards.py`.

## Centro de Ayuda

`src/components/Ayuda.tsx` lista **21 recorridos guiados** filtrados por rol
(6 para INVITADO, 14 para ADMIN/SUPERADMIN, 1 exclusivo para SUPERADMIN) e
inicia recorridos interactivos con el motor propio `SimpleTour` (spotlight,
tooltips y esperas con `waitForElement` / `waitForAction`) sobre elementos
marcados con atributos `data-tour`. Desde ahí también se abre el manual de
usuario en PDF (`public/manuales/` en desarrollo, `resources/manuales/` en
producción).

## Capa Electron

| Archivo | Responsabilidad |
|---|---|
| `electron/main.cjs` | Crea la ventana, gestiona IPC (carpetas, manual), y en producción sirve `dist/` por HTTP en `127.0.0.1:5173` con la SPA y las imágenes de primer nivel sobrescritas desde el directorio de datos |
| `electron/backendManager.js` | Busca `backend/backend.exe`, lo inyecta con `INGENIUS_DATOS_DIR` y espera a que responda `http://localhost:8001/health` (30 s); si falla, muestra diálogo de error y cierra |
| `electron/preload.cjs` | Expone el puente `window.electron` de forma segura |

## Build e instalador

El paso a paso completo (compilar el backend, copiar `backend.exe`, limpiar
artefactos y generar el instalador) está en **[../BUILD.md](../BUILD.md)**.

```bash
npm run dist    # → crea ui/release/Ingenius Setup 2.0.0.exe
```
