# Build final para la aplicación Electron + FastAPI

Esta guía asume que el código del backend (FastAPI) y del frontend (Electron + React/Vite) ya está listo.

## 1. Instalar dependencias necesarias

### En la raíz del proyecto (backend)

```powershell
pip install pyinstaller
```

- Resultado: instala PyInstaller en tu entorno Python. Esto se usa para generar el ejecutable `backend.exe` desde `api.py`.

### En `ui/` (frontend)

```powershell
cd ui
npm install --save-dev electron-builder
npm install --save-dev cross-env
```

- Resultado: instala `electron-builder` para crear el instalador de Windows y `cross-env` para definir variables de entorno en los scripts.

## 2. Empaquetar FastAPI con PyInstaller

Desde la raíz del proyecto:

```powershell
pyinstaller --onefile --name "backend" --hidden-import=uvicorn --hidden-import=mysql.connector api.py
```

o alternativamente:

```powershell
python -m PyInstaller --onefile --name "backend" --hidden-import=uvicorn --hidden-import=mysql.connector api.py
```

- Resultado: PyInstaller genera un ejecutable independiente en `dist/backend.exe`.
- Verifica que exista el archivo `dist/backend.exe` al terminar.

## 3. Copiar el backend al directorio de Electron

Crear la carpeta y copiar el ejecutable:

```powershell
mkdir ui\electron\backend
copy dist\backend.exe ui\electron\backend\
```

- Resultado: `backend.exe` queda dentro de `ui/electron/backend/`, que es el lugar donde la app Electron lo busca en producción.

## 4. Construir el frontend y empaquetar la app Electron

Desde `ui/`:

```powershell
cd ui
npm install
npm run dist
```

- `npm install`: instala todas las dependencias necesarias para el frontend y Electron.
- `npm run dist`: ejecuta la build de Vite y luego llama a `electron-builder` para crear el instalador de Windows.
- Resultado: se genera la salida del instalador en `ui/release/`.

## 5. Validar el instalador generado

- Busca dentro de `ui/release/` el instalador `.exe` o el paquete NSIS.
- Instala la aplicación en una máquina de prueba o en otra carpeta.
- Verifica que la app se abra correctamente y que el backend se inicie.
- Comprueba que las funciones principales, como la exportación a Excel y el selector de carpetas, funcionen.

## 6. Consejos adicionales

- Si hay problemas con el icono, asegúrate de que el archivo correcto está en `ui/electron/build/iconoAPP.ico` y que `ui/package.json` usa esa ruta.
- Si el backend no inicia, revisa `ui/electron/backendManager.js` para confirmar que el ejecutable se busca en `ui/electron/backend/backend.exe`.
- Si el instalador no aparece, revisa la salida de `npm run dist` para ver errores en `electron-builder`.


## 7. Ayuda en l creación de los build
- Matar procesos 
```powershell
taskkill /f /im backend.exe 
taskkill /f /im "Unidad de Investigación.exe" 
taskkill /f /im python.exe 
taskkill /f /im node.exe
```

- Entrar a la carpeta de la UI
```powershell
cd C:\Users\ `ruta`\GitHub\Python-UIFI\proyecto_investigacion\ui
```

- Limpiar todo 
PowerShell:
```powershell
Remove-Item -Path release -Recurse -Force -ErrorAction SilentlyContinue 
Remove-Item -Path dist -Recurse -Force -ErrorAction SilentlyContinue 
```

Cmd:
```
rd /s /q release 
rd /s /q dist 
```

- Rehacer build 
```powershell
npm run build 
npm run dist
```