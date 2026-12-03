# BUILD: compilación de la aplicación e instalador de INGENIUS

Guía paso a paso, con los comandos exactos, para generar el ejecutable del
backend, compilar el frontend y producir el instalador de Windows. Se asume
**Windows** (PowerShell), Python 3.12, Node.js 22+ y acceso a MySQL.

> Los comandos se ejecutan desde `PROYECTO_INVESTIGACION/` salvo que se
> indique lo contrario. Las rutas usan el separador de PowerShell (`;`).

---

> **¿Solo quieres usar la aplicación, no empaquetarla?**
> Usa Docker en su lugar: `docker compose up -d` desde la raíz del
> repositorio levanta MySQL, backend, frontend y Workbench sin compilar
> nada (ver [docker-compose.yml](../docker-compose.yml) y el
> [README de la raíz](../README.md)). Esta guía es para generar el
> **instalador de Windows** que se distribuye a los equipos de la Facultad.
> Los dos caminos son independientes: Docker no produce el `.exe` ni el
> instalador.

---

## 0. Requisitos previos

```powershell
# Verificaciones
python --version        # 3.12.x
node --version          # 20+
npm --version
```

Y tener el archivo **`.env` en la raíz del repositorio** (`Python-UIFI\.env`)
con las credenciales completas (BD, JWT, Entra ID, Brevo). Plantilla:
[`.env.template`](../.env.template). Este archivo se **incrusta** en el
backend compilado; no hace falta copiarlo a las máquinas destino.

## 1. Instalar dependencias

```powershell
# Backend
cd PROYECTO_INVESTIGACION
pip install -r requirements.txt
pip install pyinstaller          # solo si no está instalado

# Frontend
cd ui
npm install
npm install tslib --save-dev     # solo la primera vez (o si falta)
cd ..
```

## 2. Compilar el backend (PyInstaller)

```powershell
# Desde PROYECTO_INVESTIGACION
python -m PyInstaller --clean backend.spec
```

- El spec (`backend.spec`) empaqueta en modo **onefile**: incluye
  `..\.env` (secretos), `ui/public` como `datos/imagenes` y los archivos
  subidos de proyectos, más los `hiddenimports` de `uvicorn` y
  `mysql.connector`.
- **Salida:** `dist\backend.exe`

Alternativa sin spec (recomendada):

```powershell
python -m PyInstaller --onefile --name "backend" `
  --hidden-import=uvicorn --hidden-import=mysql.connector `
  --add-data "..\.env;." `
  --add-data "ui\public;datos/imagenes" `
  --add-data "backend\shared\infrastructure\api\uploads\proyectos;datos/uploads/proyectos" `
  backend\main.py
```

## 3. Copiar el binario al directorio de Electron

```powershell
Copy-Item dist\backend.exe ui\electron\backend\backend.exe -Force
```

`ui/electron/backend/backend.exe` es lo que `electron-builder` empaqueta
como `extraResources` y lo que `backendManager.js` arranca en la máquina
destino.

## 4. Actualizar el manual de usuario (si cambió)

El botón «Ver manual» de la app abre `resources/manuales/ManualDeUsuarioIngenius.pdf`
en producción, que se copia desde `ui/public/manuales/`:

```powershell
Copy-Item ..\Manuales\ManualDeUsuarioIngenius.pdf ui\public\manuales\ManualDeUsuarioIngenius.pdf -Force
```

## 5. Compilar el frontend

```powershell
cd ui
npm run build      # tsc -b && vite build
```

**Criterio de aceptación:** el proceso termina con **`EXIT: 0`**. Los avisos
de *chunks mayores a 500 kB* son solo advertencias de Vite y no invalidan el
build. La salida queda en `ui\dist\`.

## 6. Limpiar artefactos anteriores (recomendado)

```powershell
# Desde ui/
Remove-Item -Recurse -Force dist, release -ErrorAction SilentlyContinue
```

Evita arrastrar binarios, manuales o imágenes viejos al paquete final.

## 7. Generar el instalador

```powershell
# Desde ui/
npm run dist       # = npm run build && electron-builder
```

**Salidas:**

| Archivo | Contenido |
|---|---|
| `ui\release\Ingenius Setup 2.0.0.exe` | Instalador NSIS (elige carpeta, crea accesos directos) |
| `ui\release\win-unpacked\Ingenius.exe` | Versión portable sin instalar |

`electron-builder` empaqueta `dist/`, los archivos de `electron/` y los
`extraResources`: `icon.ico`, `electron/backend/backend.exe` → `backend/` y
`public/manuales/` → `manuales/`.

## 8. Prueba local antes de distribuir

1. Cerrar cualquier instancia abierta de la app y de backend:
   ```powershell
   taskkill /f /im backend.exe
   taskkill /f /im Ingenius.exe
   ```
2. Instalar `Ingenius Setup 2.0.0.exe` (o correr `win-unpacked\Ingenius.exe`).
3. Verificar: la ventana carga en `http://localhost:5173`, el backend responde
   en `http://localhost:8001/health`, el login con Microsoft muestra el popup
   y «Ver manual» abre el PDF reciente (peso ≈ 24 MB).

## 9. Instalación en la máquina destino

```powershell
# 1. Cerrar la aplicación si está abierta (versiones anteriores)
taskkill /f /im Ingenius.exe
# 2. Terminar el backend huérfano (clave: si no se hace, la app vieja sigue
#    sirviendo en el puerto 8001 y aparecerán errores de recursos antiguos)
taskkill /f /im backend.exe
# 3. Ejecutar el instalador nuevo; si no sobrescribe, desinstalar primero
#    "Ingenius" desde Panel de control y reinstalar
```

## 10. Flujo resumido cuando algo cambia

| Qué cambió | Pasos a repetir |
|---|---|
| Solo frontend (React/TS/CSS) | 5 → 6 → 7 → 8 |
| Solo backend (Python) | 2 → 3 → 6 → 7 → 8 |
| Credenciales / `.env` (BD, Entra, Brevo) | Editar `Python-UIFI\.env` → 2 → 3 → 6 → 7 → 8 |
| Manual de usuario o imágenes | 4 → 5 → 6 → 7 → 8 |
| Nada (solo reinstalar en una PC nueva) | 9 |

## Problemas conocidos

| Síntoma | Causa y solución |
|---|---|
| Errores de recursos tipo `_MEI...\ui\public\...` o datos viejos | Hay un `backend.exe` anterior corriendo en el puerto 8001 → `taskkill /f /im backend.exe` y reinstalar (paso 9) |
| `AADSTS500111` al entrar con Microsoft | La Redirect URI de Entra ID no coincide: debe ser exactamente `http://localhost:5173` |
| `tslib: Cannot find module` al compilar | `npm install tslib --save-dev` (paso 1) |
| El manual que abre la app es el antiguo | Reemplazar el PDF en `ui/public/manuales/` y repetir 4 → 7 con `dist` y `release` limpios (paso 6) |
| El build del frontend termina con errores de tipos | Corregirlos y volver a ejecutar `npm run build`; no generar el instalador con `EXIT` distinto de 0 |
| Cambiaron las credenciales de BD y la app no conecta | El `.env` va incrustado en `backend.exe`: hay que recompilar el backend (paso 2) y regenerar el instalador; no basta reinstalar |
