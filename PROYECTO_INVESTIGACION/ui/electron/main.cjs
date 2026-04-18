const { app, BrowserWindow, ipcMain, dialog, shell } = require('electron');
const path = require('path');

let mainWindow = null;

const createWindow = () => {
  mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.cjs')
    },
  });

  // Detectar el entorno
  const isDev = process.env.NODE_ENV === 'development';
  
  if (isDev) {
    mainWindow.loadURL('http://localhost:5173');
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'));
  }

  // Prevenir que los enlaces externos se abran dentro de Electron
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    // Abrir enlaces externos en el navegador predeterminado
    shell.openExternal(url);
    // Retornar { action: 'deny' } para evitar que Electron abra la ventana
    return { action: 'deny' };
  });

  // También manejar clics en enlaces que no usan target="_blank"
  mainWindow.webContents.on('will-navigate', (event, url) => {
    // Permitir navegación dentro de la misma aplicación solo para rutas locales
    if (url.startsWith('http://localhost:5173') || 
        url.startsWith('file://') ||
        url.includes('localhost')) {
      return;
    }
    
    // Para cualquier otro enlace (externo), abrir en navegador
    event.preventDefault();
    shell.openExternal(url);
  });
};

// Manejador para el diálogo de selección de carpeta
ipcMain.handle('dialog:select-folder', async () => {
  const result = await dialog.showOpenDialog(mainWindow, {
    properties: ['openDirectory'],
    title: 'Seleccionar carpeta de destino'
  });
  return result;
});

app.whenReady().then(() => {
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});