const { app, BrowserWindow, ipcMain, dialog, shell } = require('electron');
const path = require('path');
const http = require('http');
const fs = require('fs');
const BackendManager = require('./backendManager');

app.name = 'Ingenius';

let mainWindow = null;
let backendManager = null;
let servidorFrontend = null;

// Puerto local del frontend. DEBE coincidir con el "Redirect URI" registrado
// en Entra ID (http://localhost:5173): MSAL usa window.location.origin como
// redirectUri y, si la app se carga con file:// (desde disco), Entra rechaza
// el login con AADSTS500111 ("invalid scheme").
const PUERTO_FRONTEND = 5173;

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.map': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.webp': 'image/webp',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf',
  '.txt': 'text/plain; charset=utf-8'
};

/**
 * Servidor HTTP mínimo que sirve dist/ en producción (SPA: cualquier ruta
 * sin archivo propio responde index.html). Además, para los archivos de
 * primer nivel que coincidan con las imágenes administrables (fondo.png,
 * Lupa.png, ...), sirve la copia reemplazada por el Admin en el directorio
 * de datos persistente si existe; si no, la original incluida en dist/.
 * Escucha en 127.0.0.1 y ::1 (localhost) para no exponer nada en la red.
 */
function iniciarServidorFrontend(dirDatos) {
  const distDir = path.join(__dirname, '../dist');
  const imagenesDir = dirDatos ? path.join(dirDatos, 'imagenes') : null;

  const manejar = (req, res) => {
    try {
      if (req.method !== 'GET' && req.method !== 'HEAD') {
        res.writeHead(405, { 'Content-Type': 'text/plain' });
        res.end('Method Not Allowed');
        return;
      }

      const pathname = decodeURIComponent(new URL(req.url, 'http://localhost').pathname);
      const relativa = pathname.replace(/^[/\\]+/, '');
      let archivo = path.join(distDir, relativa);

      // Ninguna petición puede salirse de dist/.
      if (archivo !== distDir && !archivo.startsWith(distDir + path.sep)) {
        res.writeHead(403, { 'Content-Type': 'text/plain' });
        res.end('403');
        return;
      }

      // Imagen administrable reemplazada por el Admin (solo en la raíz).
      const nombre = path.basename(relativa);
      if (imagenesDir && relativa === nombre && nombre && !nombre.includes('..')) {
        const sobrescrita = path.join(imagenesDir, nombre);
        if (fs.existsSync(sobrescrita) && fs.statSync(sobrescrita).isFile()) {
          archivo = sobrescrita;
        }
      }

      let existe = fs.existsSync(archivo) && fs.statSync(archivo).isFile();
      if (!existe) {
        // SPA fallback: rutas del front sin archivo propio.
        archivo = path.join(distDir, 'index.html');
        existe = fs.existsSync(archivo);
      }
      if (!existe) {
        res.writeHead(404, { 'Content-Type': 'text/plain' });
        res.end('404: frontend no compilado (ejecuta "npm run build" en ui/)');
        return;
      }

      const tipo = MIME[path.extname(archivo).toLowerCase()] || 'application/octet-stream';
      res.writeHead(200, {
        'Content-Type': tipo,
        // Sin caché: los cambios de Configuración deben verse al instante.
        'Cache-Control': 'no-store'
      });
      if (req.method === 'HEAD') {
        res.end();
        return;
      }
      fs.createReadStream(archivo)
        .on('error', (error) => {
          console.error('Error leyendo', archivo, error);
          res.destroy();
        })
        .pipe(res);
    } catch (error) {
      console.error('Error sirviendo el frontend:', error);
      res.writeHead(500, { 'Content-Type': 'text/plain' });
      res.end('500');
    }
  };

  return new Promise((resolve, reject) => {
    const servidores = [];
    let listos = 0;
    let fallos = 0;
    let resuelto = false;

    for (const host of ['127.0.0.1', '::1']) {
      const servidor = http.createServer(manejar);
      servidores.push(servidor);
      servidor.once('error', (error) => {
        fallos += 1;
        if (!resuelto && listos === 0 && fallos === 2) {
          reject(error);
        } else {
          console.warn(`No se pudo escuchar en ${host}:${PUERTO_FRONTEND}:`, error.message);
        }
      });
      servidor.listen(PUERTO_FRONTEND, host, () => {
        listos += 1;
        if (!resuelto) {
          resuelto = true;
          console.log(`Frontend disponible en http://localhost:${PUERTO_FRONTEND}`);
          resolve({ cerrar: () => servidores.forEach((s) => s.close()) });
        }
      });
    }
  });
}

const createWindow = async () => {
  const esDesarrollo = process.env.NODE_ENV === 'development';
  // Directorio de datos persistente del backend (solo producción; en
  // desarrollo el backend usa las carpetas del repositorio).
  const dirDatos = esDesarrollo ? null : path.join(app.getPath('userData'), 'datos');

  // Iniciar backend
  backendManager = new BackendManager();
  
  try {
    await backendManager.start(dirDatos);
    console.log('Backend iniciado correctamente');
  } catch (error) {
    console.error('Error iniciando backend:', error);
    // Mostrar diálogo de error al usuario
    dialog.showErrorBox(
      'Error al iniciar el servidor',
      `No se pudo iniciar el servidor backend. La aplicación se cerrará.\n\n${error.message}`
    );
    app.quit();
    return;
  }

  const iconPath = app.isPackaged
    ? path.join(process.resourcesPath, 'app.asar', 'public', 'IconoApp.png')
    : path.join(__dirname, '../public/IconoApp.png');

  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    title: 'Ingenius',
    icon: iconPath,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.cjs')
    }
  });

  // Cargar la aplicación
  if (esDesarrollo) {
    // Desarrollo: Vite ya sirve el front en ese mismo puerto.
    mainWindow.loadURL(`http://localhost:${PUERTO_FRONTEND}`);
  } else {
    // Producción: servidor local propio. Da el MISMO origen
    // http://localhost:5173 que en desarrollo (es el Redirect URI registrado
    // en Entra ID; con file:// salía AADSTS500111 "invalid scheme") y sirve
    // también las imágenes que el Admin reemplazó en Configuración.
    const indexPath = path.join(__dirname, '../dist/index.html');
    console.log('Cargando frontend desde:', indexPath);
    if (!fs.existsSync(indexPath)) {
      console.error('No se encuentra index.html en:', indexPath);
      dialog.showErrorBox(
        'Frontend no encontrado',
        `No se encontró el frontend compilado:\n${indexPath}\n\nEjecuta "npm run build" en la carpeta ui.`
      );
      app.quit();
      return;
    }
    try {
      servidorFrontend = await iniciarServidorFrontend(dirDatos);
    } catch (error) {
      console.error('Error iniciando el servidor frontend:', error);
      dialog.showErrorBox(
        'Puerto local ocupado',
        `No se pudo abrir http://localhost:${PUERTO_FRONTEND}.\n\n` +
          'Cierra la otra aplicación que usa ese puerto (por ejemplo, el servidor de desarrollo de Vite) ' +
          `y vuelve a abrir la app.\n\n${error.message}`
      );
      app.quit();
      return;
    }
    mainWindow.loadURL(`http://localhost:${PUERTO_FRONTEND}`);
  }

  // Manejar enlaces externos y ventanas emergentes (popups).
  // MSAL (login con Microsoft) crea su popup con window.open("about:blank")
  // y luego lo navega a login.microsoftonline.com: esa ventana debe CREARSE
  // aquí para que la página de Microsoft se cargue en ella. Si "about:blank"
  // pasaba a shell.openExternal(), Windows intentaba abrir el vínculo "about"
  // con una aplicación del sistema y mostraba "Obtener una aplicación para
  // abrir este vínculo 'about'".
  mainWindow.webContents.setWindowOpenHandler(({ url, features }) => {
    if (!url || url.startsWith('about:')) {
      const medida = (clave) => {
        const coincidencia = new RegExp(`(?:^|,)\\s*${clave}\\s*=\\s*(\\d+)`).exec(features || '');
        return coincidencia ? parseInt(coincidencia[1], 10) : undefined;
      };
      return {
        action: 'allow',
        overrideBrowserWindowOptions: {
          width: medida('width') || 520,
          height: medida('height') || 700,
          ...(medida('left') !== undefined ? { x: medida('left') } : {}),
          ...(medida('top') !== undefined ? { y: medida('top') } : {}),
          autoHideMenuBar: true,
          webPreferences: { nodeIntegration: false, contextIsolation: true }
        }
      };
    }
    shell.openExternal(url);
    return { action: 'deny' };
  });
};

ipcMain.handle('dialog:select-folder', async () => {
  const result = await dialog.showOpenDialog({
    properties: ['openDirectory']
  });
  return result;
});

ipcMain.on('abrir-manual', () => {
  const isDev = process.env.NODE_ENV === 'development';
  // En desarrollo apunta a public, en producción apunta a la raíz de la app empaquetada
  const rutaManual = isDev
    ? path.join(__dirname, '../public/manuales/ManualDeUsuarioIngenius.pdf')
    : path.join(process.resourcesPath, 'manuales', 'ManualDeUsuarioIngenius.pdf'); 

  console.log('Intentando abrir manual externo en:', rutaManual);

  shell.openPath(rutaManual).catch((err) => {
    console.error('Error al abrir el PDF:', err);
  });
});

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (servidorFrontend) {
    servidorFrontend.cerrar();
    servidorFrontend = null;
  }
  if (backendManager) {
    backendManager.stop();
  }
  if (process.platform !== 'darwin') app.quit();
});

// Manejar cierre de la aplicación
app.on('before-quit', () => {
  if (servidorFrontend) {
    servidorFrontend.cerrar();
    servidorFrontend = null;
  }
  if (backendManager) {
    backendManager.stop();
  }
});